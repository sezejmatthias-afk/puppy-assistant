"""Encrypted project history. No attachment handles, prompts to execute, or provider keys are restored."""
import json,time,secrets,re,hashlib,datetime,math,threading,os
import core,library
from core import Notice
from office import must
from contextlib import contextmanager
def enc(obj):return library.seal(json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':')))
def dec(b):return json.loads(library.unseal(b))
def now():return int(time.time()*1000)
def month():return datetime.date.today().strftime('%Y-%m')
@contextmanager
def db():
    with library.db() as c:
        for sql in [
          'CREATE TABLE IF NOT EXISTS chats(p TEXT,id TEXT,rev INT,t INT,data BLOB,PRIMARY KEY(p,id))',
          'CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY,data BLOB)',
          'CREATE TABLE IF NOT EXISTS costs(m TEXT,id TEXT,t INT,data BLOB)',
          'CREATE TABLE IF NOT EXISTS versions(p TEXT,id TEXT,name TEXT,t INT,digest TEXT,data BLOB,PRIMARY KEY(p,id))',
          'CREATE TABLE IF NOT EXISTS index40(p TEXT,id TEXT,k TEXT,data BLOB,PRIMARY KEY(p,id,k))',
          'CREATE TABLE IF NOT EXISTS progress(p TEXT,k TEXT,t INT,data BLOB,PRIMARY KEY(p,k))']:
            c.execute(sql)
        yield c
def scope(c,a):
    p=a.get('pid') or ''
    if p:library.verify(c,p,a['rev'])
    return p
def drop(c,p):
    for tab in ('chats','versions','index40','progress'):
        if c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(tab,)).fetchone():c.execute('DELETE FROM '+tab+' WHERE p=?',(p,))
def get(k,default=None):
    with db() as c:
        r=c.execute('SELECT data FROM settings WHERE k=?',(k,)).fetchone()
        return dec(r[0]) if r else default
def put(k,v):
    with db() as c:c.execute('INSERT OR REPLACE INTO settings VALUES(?,?)',(k,enc(v)))
def _txt(x,n):
    must(isinstance(x,str) and len(x)<=n,'记录过长或格式有误，请导出后分段。')
    return x
def chat(obj):
    must(type(obj) is dict and re.fullmatch('[a-f0-9]{32}',obj['id']),'会话编号异常。')
    row={k:_txt(obj.get(k,''),n) for k,n in dict(name=100,draft=16000,summary=1200,group=24,id=32).items()}
    row.update({k:obj.get(k) is True for k in ['pinned','archived','star','think']})
    row['ctx']=16384 if obj.get('ctx')==16384 else 8192
    ts=obj.get('turns',[])
    must(isinstance(ts,list) and len(ts)<=600,'单次对话最多 600 轮，请另开一条。')
    row['turns']=[]
    for t in ts:
        part={k:_txt(t.get(k) or '',n) for k,n in dict(q=2000,answer=400000,file=500,info=600,source=24000,srt=300000).items()}
        part.update(ok=t.get('ok') is True)
        row['turns'].append(part)
    for k in ['cut','originalCut']:row[k]=max(0,min(len(ts),int(obj.get(k,0))))
    return row
def store(c,p,o,rev,ver=0):
    r=chat(o);ident=r['id'];d=enc(r);stamp=now()
    old=c.execute('SELECT t FROM chats WHERE p=? AND id=?',(p,ident)).fetchone()
    must((old[0] if old else 0)==ver,'对话已在另一个窗口更改。请先导出当前内容，重新打开。')
    cnt,size=c.execute('SELECT count(*),coalesce(sum(length(data)),0) FROM chats WHERE p=? AND id<>?',(p,ident)).fetchone()
    must(cnt<200 and size+len(d)<=16*2**20 and len(d)<=3*2**20,'当前分区上限为 200 条对话、16 MiB，每条限 3 MiB。可先导出并清理旧对话。')
    stamp=max(stamp,ver+1)
    c.execute('INSERT OR REPLACE INTO chats VALUES (?,?,?,?,?)',(p,ident,rev,stamp,d))
    return stamp
def listing(c,p):
    return [dict(dec(r['data']),stamp=r['t'],revision=r['rev']) for r in c.execute('SELECT * FROM chats WHERE p=? ORDER BY t DESC',(p,))]
def handle(a):
    op=a['op']
    with db() as c:
        if op=='restore':
            must(a.get('confirmed') is True,'请确认导入为新项目。')
            z=a['payload'];title=_txt(a['title'].strip(),30)
            must(title and title!='临时对话' and z['format']=='dog4' and len(z['docs'])<=150 and len(z['threads'])<=200,'请确认备份格式和项目名。')
            p=secrets.token_hex(12)
            must(not c.execute('SELECT 1 FROM projects WHERE title=?',(title,)).fetchone(),'请换一个新项目名。')
            c.execute('INSERT INTO projects VALUES(?,?,?,1)',(p,title,b''))
            for name,sha,date,body in z['docs']:
                must(0<len(name)<=160 and not re.search(r'[/\\\x00-\x1f]',name) and re.fullmatch('[0-9a-f]{64}',sha) and isinstance(body,list) and 0<len(body)<=3000,'备份内资料标签错误。')
                must(sum(len(_txt(x,140))+len(_txt(y,800)) for x,y in body)<600000,'资料段落过长。')
                c.execute('INSERT INTO docs VALUES(?,?,?,?,?,?)',(secrets.token_hex(12),p,name,datetime.date.fromisoformat(date).isoformat(),sha,enc(body)))
            for obj in z['threads']:store(c,p,dict(obj,id=secrets.token_hex(16)),0)
            return dict(pid=p,memory=_txt(z.get('memory',''),600))
        if op in ('save','remove'):c.execute('BEGIN IMMEDIATE')
        p=scope(c,a)
        if op=='list':return dict(rows=listing(c,p))
        if op=='save':return dict(stamp=store(c,p,a['item'],a.get('rev') or 0,a.get('stamp') or 0))
        must(a.get('confirmed') is True,'需要确认。')
        if op=='remove':
            must(c.execute('DELETE FROM chats WHERE p=? AND id=? AND t=?',(p,a['id'],a['stamp'])).rowcount,'记录已变化，请刷新。')
            return {'ok':True}
        if op=='backup':
            c.execute('BEGIN');scope(c,a)
            title=library.lookup(c,p) if p else None
            return dict(format='dog4',threads=listing(c,p),memory=library.unseal(title['note']) if title else '',
               docs=[[r['name'],r['digest'],r['stamp'],dec(r['body'])] for r in c.execute('SELECT * FROM docs WHERE pid=?',(p,))])
        raise Notice('不支持的会话操作。')
def price(a):
    x={k:float(a.get(k) or 0) for k in ('input','output','budget')}
    must(all(math.isfinite(v) and 0<=v<1e8 for v in x.values()),'请填写有效单价和预算。')
    return x
def billing(a):
    ident=a.get('id','');cfg=get('prices',{})
    if a.get('op')=='favs':
        must(len(a['ids'])<=128 and all(re.fullmatch('[a-f0-9]{24}',k) for k in a['ids']),'请检查服务列表。')
        put('favorites',a['ids'])
    if a.get('op')=='set':
        must(re.fullmatch('[a-f0-9]{24}',ident),'请先保存服务。')
        cfg[ident]=dict(price(a),model=_txt(a['model'],180));put('prices',cfg)
    totals={}
    with db() as c:
        for key,dat in c.execute('SELECT id,data FROM costs WHERE m=?',(month(),)):
            x=dec(dat);t=totals.setdefault(key,dict(cost=0,input=0,output=0,unknown=0,count=0))
            for k in t:t[k]+=x.get(k,0)
    return dict(favorites=get('favorites',[]),prices=cfg,totals=totals,month=month())
def estimate(d,msg,pic):
    r=billing({});t=r['totals'].get(d['id'],{});x=r['prices'].get(d['id'],{})
    n=sum(len(re.findall(r'[\u3400-\u9fff]|[A-Za-z0-9_]{1,4}|[^\s\w]',v)) for k,v in msg)
    priced=x.get('model')==d['model'] and any(x.get(k) for k in ('input','output'))
    cost=(n*x['input']+1024*x['output'])/1e6 if priced else 0
    spent=t.get('cost',0);budget=x.get('budget') or 0
    warn='接近或达到月预算。' if budget and spent+cost>=budget else ''
    note=(f'约 {cost:.5f} 元，按文字输入与假设输出 1024 Token 算。' if priced else '此型号未设单价。')
    return warn+note+f'本月已估算 {spent:.4f} 元。图片、缓存与其他计费以服务商为准。'
def record(d,obj):
    u=obj.get('usage') or {}
    a,b=[u.get(k) for k in (('prompt_tokens','completion_tokens') if d['protocol']=='chat' else ('input_tokens','output_tokens'))]
    known=all(type(x) is int and 0<=x<10**10 for x in (a,b))
    if not known:a=b=0
    x=get('prices',{}).get(d['id'],{})
    priced=x.get('model')==d['model'] and (x.get('input') or x.get('output'))
    cost=(a*x['input']+b*x['output'])/1e6 if priced else 0
    with db() as c:
        c.execute('DELETE FROM costs WHERE m<?',(month(),))
        c.execute('INSERT INTO costs VALUES(?,?,?,?)',(month(),d['id'],now(),enc(dict(input=a,output=b,cost=cost,count=1,unknown=int(not(known and priced))))))
    return f' · 约 {cost:.5f} 元' if known and priced else ' · 未估价'

