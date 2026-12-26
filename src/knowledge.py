"""Versioned text snapshots. The current project is always checked before and after a model call."""
import hashlib,re,json,datetime,secrets,time,math,io,base64
import hub5,journal,core,library,office,files
from core import Notice
from office import must
def extra(raw,ext):
    if ext in files.IMG:
        img=files.read(raw,ext)[2]
        txt,info=core.run('逐行识别图中文字，保留坐标、单位和图例。模糊处标为待核。',image=img,task='ocr')
        must('达到长度上限' not in info,'图片文字较多，请分区导入。')
        data=[('图片识别 · 待核',txt)]
    else:data=office.readparts(raw,ext)
    parts=[];length=0
    for pos,txt in data:
        txt=txt.strip()
        if not txt:continue
        length+=len(txt);must(length<=300000,'请按章拆分资料。')
        if parts and len(parts[-1][1])+len(txt)<590 and ext not in ('.pptx',):
            parts[-1][1]+='\n'+pos+' '+txt;continue
        for i in range(0,len(txt),650):parts.append([pos[:130],txt[i:i+650]])
    must(parts,'资料没有可用文字。')
    return parts,0
def update(pid,rev,name,raw,action):
    must(0<len(name)<=160 and not re.search(r'[/\\\x00-\x1f]',name),'请简化文件名。')
    hub5.scope(dict(pid=pid,rev=rev))
    digest=hashlib.sha256(raw).hexdigest();ext='.'+name.lower().split('.')[-1]
    with journal.db() as c:
        library.verify(c,pid,rev)
        row=c.execute('SELECT * FROM docs WHERE pid=? AND name=?',(pid,name)).fetchone()
        same=c.execute('SELECT name FROM docs WHERE pid=? AND digest=?',(pid,digest)).fetchone()
        if same:return dict(message=('内容保持不变' if name==same[0] else '内容重复，已收录为 '+same[0])+'，已跳过。',skip=True,rev=rev)
        if row and action!='replace':return dict(conflict=True,rev=rev,message=name+' 已有版本 '+row['digest'][:10]+'。保留历史并替换当前版本？')
    if ext in files.IMG:parts,skip=extra(raw,ext)
    else:
        with core.gate():
            if core.resource()<2:raise Notice('可用内存较少，请稍后再试。')
            parts,skip=library.snapshot(raw,name) if ext in ('.txt','.md','.pdf') else extra(raw,ext)
    packed=journal.enc(parts)
    with journal.db() as c:
        c.execute('BEGIN IMMEDIATE');library.verify(c,pid,rev)
        n,total=c.execute('SELECT count(*),coalesce(sum(length(body)),0) FROM docs WHERE pid=?',(pid,)).fetchone()
        must((n<150 or row) and total+len(packed)<=32*2**20,'单个项目最多 150 份、32 MiB 文字快照。')
        if row:
            must(c.execute('SELECT coalesce(sum(length(data)),0) FROM versions WHERE p=?',(pid,)).fetchone()[0]+len(row['body'])<=64*2**20,'当前项目历史快照到达 64 MiB，请先归档文件或新建项目。')
            c.execute('INSERT INTO versions VALUES (?,?,?,?,?,?)',(pid,secrets.token_hex(12),name,journal.now(),row['digest'],row['body']))
            c.execute('DELETE FROM docs WHERE pid=? AND id=?',(pid,row['id']))
            c.execute('DELETE FROM index40 WHERE p=? AND id=?',(pid,row['id']))
        c.execute('INSERT INTO docs VALUES(?,?,?,?,?,?)',(secrets.token_hex(12),pid,name,datetime.date.today().isoformat(),digest,packed))
        c.execute('UPDATE projects SET rev=rev+1 WHERE id=?',(pid,))
    return dict(message=f'已保存 {len(parts)} 段，跳过 {skip} 个无文字页。',rev=rev+1)
def tokenise(x):
    s=x.casefold()[:300];keys=set(re.findall(r'[a-z0-9][a-z0-9._-]{0,50}',s))
    for w in re.findall(r'[\u3400-\u9fff]+',s):
        if len(w)==1:keys.add(w)
        for n in (2,3,4):keys.update(w[j:j+n] for j in range(len(w)-n+1))
    keys-=set('如何 怎样 什么 请问 是否 哪些 根据 资料 文件 以前 原文 文档 给出 回答 这个 怎么 多少 需要 引用 哪个 项目 说明 一份 帮我'.split())
    for terms in ['费用 支出 开销 成本 花费','签收 交付 送达','速度 性能 吞吐','录音 原声 音频','截止 到期 期限','购买 采购 购置','会议 纪要 开会','销售 营收 收入']:
        arr=terms.split()
        if keys.intersection(arr):keys.update(arr)
    return sorted(keys,key=lambda k:(-len(k),k))[:80]
def model():
    d=hub5.resolve('embed')
    if d:return d['model'],hub5.embed_key(d)
    raise Notice('在 Ollama 选择 qwen3-embedding:0.6b，或在模型中心指定向量模型。也可选择关键词检索。')
def embed(tag,batch):
    if tag[1].startswith('dog5:'):return hub5.embed(tag,batch)
    raise Notice('向量模型已更新，请刷新项目后重试。')
def vectors(p,rev,row,blocks,tag):
    key='40-v1-'+tag[1]+'-'+row['digest']
    with journal.db() as c:
        library.verify(c,p,rev)
        r=c.execute('SELECT data FROM index40 WHERE p=? AND id=? AND k=?',(p,row['id'],key)).fetchone()
        if r:return journal.dec(r[0])
    out=[]
    for i in range(0,len(blocks),6):
        out.extend([[round(v,6) for v in x] for x in embed(tag,[y for x,y in blocks[i:i+6]])])
    with journal.db() as c:
        library.verify(c,p,rev)
        c.execute('DELETE FROM index40 WHERE p=? AND id=?',(p,row['id']))
        b=journal.enc(out)
        if c.execute('SELECT coalesce(sum(length(data)),0) FROM index40 WHERE p=?',(p,)).fetchone()[0]+len(b)<64*2**20:
            c.execute('INSERT INTO index40 VALUES(?,?,?,?)',(p,row['id'],key,b))
    return out
def find(a,q):
    hub5.scope(a)
    q=q.strip().casefold();must(0<len(q)<=300,'请提供要找的资料内容。')
    pid=a['pid'];rev=a['rev'];keys=tokenise(q);quoted=re.findall(r'[“"]([^“”"]{1,64})[”"]',q)
    how=a.get('retrieval','smart');semantic=how in ('hybrid','semantic')
    hits=[];total=0
    with journal.db() as c:
        library.verify(c,pid,rev)
        ids=[r[0] for r in c.execute('SELECT id FROM docs WHERE pid=? ORDER BY rowid DESC',(pid,))]
    if semantic:
        tag=model();qv=embed(tag,[q])[0]
    for ident in ids:
        with journal.db() as c:
            library.verify(c,pid,rev)
            r=c.execute('SELECT * FROM docs WHERE pid=? AND id=?',(pid,ident)).fetchone()
        blocks=journal.dec(r['body']);total+=len(blocks)
        if semantic:
            must(total<=640,'首次向量化限 640 段，请按课题拆分或改用关键词。')
            vec=vectors(pid,rev,r,blocks,tag)
        for i,(pos,text) in enumerate(blocks):
            low=text.casefold();name=r['name'].casefold()
            if not all(k in low for k in quoted):continue
            exact=all(k in low or k in name for k in q.split())
            if how=='literal' and not exact:continue
            score=sum(len(k)**2*(1+(k in name)) for k in keys if k in low or k in name)+100*len(quoted)+120*exact
            if semantic:
                cosine=sum(x*y for x,y in zip(vec[i],qv,strict=True))
                if how=='semantic':score=0
                if cosine>=.3:score+=180*cosine**2
            if score:
                hits.append(dict(score=score,name=r['name'],date=r['stamp'],info=pos,doc=ident,i=i,text=text,digest=r['digest'][:10]))
                if len(hits)>48:hits=sorted(hits,key=lambda x:-x['score'])[:20]
    with library.db() as c:library.verify(c,pid,rev)
    # diversify by source while preserving phrase matches
    out=[];seen=set()
    while hits and len(out)<12:
        h=max(hits,key=lambda x:x['score']*(.84 if x['doc'] in seen else 1))
        hits.remove(h);seen.add(h['doc']);out.append(h)
    return out
def evidence(a,q):
    hits=find(a,q)[:4];must(hits,'未找到可以引用的项目资料。请使用原文关键词或切换检索方式。')
    return '\n\n'.join(f"[{i}] {x['name']} · {x['info']} · 入库 {x['date']} · {x['digest']}\n{x['text']}" for i,x in enumerate(hits,1))
def extraOps(a):
    with journal.db() as c:
        p=journal.scope(c,a);must(p,'请先选项目。')
        if a['op']=='versions':
            return dict(rows=[dict(name=r['name'],id=r['id'],date=datetime.datetime.fromtimestamp(r['t']/1000).strftime('%Y-%m-%d %H:%M'),digest=r['digest'][:10]) for r in c.execute('SELECT * FROM versions WHERE p=? ORDER BY t DESC',(p,))])
        if a['op']=='previous':
            r=c.execute('SELECT data FROM versions WHERE p=? AND id=?',(p,a['id'])).fetchone()
            must(r,'历史版本不可用。')
            return dict(text='\n'.join(q+' '+x for q,x in journal.dec(r[0])))
        r=c.execute('SELECT * FROM docs WHERE pid=? AND id=?',(p,a['doc'])).fetchone()
        must(r,'请刷新项目资料。')
        return dict(name=r['name'],blocks=journal.dec(r['body']),digest=r['digest'])

