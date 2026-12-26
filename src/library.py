"""本机逐次选择和审核。所有检索均限制项目。内容快照与确认过的记忆使用当前用户的 DPAPI。"""
import ctypes as c,sqlite3,secrets,hashlib,datetime,io,json,re
from contextlib import contextmanager,closing
import core
from core import Notice
class Blob(c.Structure):
    _fields_=[('n',c.c_uint32),('p',c.c_void_p)]
def protect(data,unlock=False):
    if not data:return b''
    raw=c.create_string_buffer(data);b=Blob(len(data),c.addressof(raw));res=Blob()
    fn=c.windll.crypt32.CryptUnprotectData if unlock else c.windll.crypt32.CryptProtectData
    if not fn(c.byref(b),None,None,None,None,1,c.byref(res)):
        raise Notice('无法使用当前 Windows 账户保护或读取内容，原记录未改写。')
    try:return c.string_at(res.p,res.n)
    finally:c.windll.kernel32.LocalFree(c.c_void_p(res.p))
def seal(s):return protect(s.encode('utf8'))
def unseal(b):return protect(b,True).decode('utf8')
@contextmanager
def db():
    core.ROOT.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(core.ROOT/'projects.sqlite3',timeout=4)) as con:
        with con:
            con.row_factory=sqlite3.Row
            con.execute('PRAGMA foreign_keys=ON')
            con.execute('PRAGMA secure_delete=ON')
            con.execute('CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY,title TEXT UNIQUE,note BLOB NOT NULL,rev INTEGER NOT NULL)')
            con.execute('CREATE TABLE IF NOT EXISTS docs(id TEXT PRIMARY KEY,pid TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,name TEXT,stamp TEXT,digest TEXT,body BLOB NOT NULL,UNIQUE(pid,digest),UNIQUE(pid,name))')
            yield con

def lookup(con,pid):
    r=con.execute('SELECT * FROM projects WHERE id=?',(pid,)).fetchone()
    if not r:raise Notice('项目已不存在，请重新选择。')
    return r
def verify(con,pid,rev):
    current=lookup(con,pid)
    if current['rev']!=rev:raise Notice('项目内容已变更，请重新进入项目并检查所用资料。')
    return current
def snapshot(raw,name):
    if len(raw)>20*2**20:raise Notice('单份入库文件上限 20 MiB。')
    ext=name.lower().split('.')[-1]
    if ext=='pdf':
        import pypdfium2 as pdf
        pages=[]
        with pdf.PdfDocument(raw) as doc:
            if len(doc)>120:raise Notice('单次最多导入 120 页，请按章拆分。')
            size=0
            for i in range(len(doc)):
                pg=doc[i];txt=pg.get_textpage().get_text_bounded().strip().replace('\r','')
                pages.append(txt);pg.close();size+=len(txt)
                if size>300000:raise Notice('可提取文字超过 30 万字符，请拆分文件。')
    elif ext in ('md','txt'):
        try:pages=[raw.decode('utf-8-sig').strip()]
        except UnicodeError:raise Notice('请先将纯文本另存为 UTF-8 编码。')
    else:raise Notice('知识库支持文字 PDF、UTF-8 TXT 或 Markdown。')
    if sum(map(len,pages))>300000:raise Notice('可提取文字超过 30 万字符，请拆分文件。')
    if not any(pages):raise Notice('没有可检索文字。扫描页请用 小狗助手 按图提取。')
    chunks=[]
    for i,text in enumerate(pages,1):
        for j in range(0,len(text),650):
            part=text[j:j+700]
            if part.strip():chunks.append([('第 '+str(i)+' 页 · ' if ext=='pdf' else '')+'段 '+str(j//650+1),part])
            if j+700>=len(text):break
    return chunks,sum(not p for p in pages)

def put(pid,rev,name,raw):
    if not isinstance(name,str) or not name.strip() or len(name)>160 or re.search(r'[/\\\x00-\x1f]',name):raise Notice('请先简化文件名。')
    digest=hashlib.sha256(raw).hexdigest()
    with db() as con:
        verify(con,pid,rev)
        if con.execute('SELECT 1 FROM docs WHERE pid=? AND (name=? OR digest=?)',(pid,name,digest)).fetchone():
            raise Notice('项目中已有同名或相同内容的资料。新版本请另存新名称，核对后再移除旧快照。')
    blocks,skip=snapshot(raw,name)
    with db() as con:
        con.execute('BEGIN IMMEDIATE')
        verify(con,pid,rev)
        if con.execute('SELECT count(*) FROM docs WHERE pid=?',(pid,)).fetchone()[0]>=40:raise Notice('每个项目最多 40 份资料。')
        if con.execute('SELECT 1 FROM docs WHERE pid=? AND (name=? OR digest=?)',(pid,name,digest)).fetchone():
            raise Notice('项目中已有同名或相同内容的资料。新版本请另存新名称，核对后再移除旧快照。')
        con.execute('INSERT INTO docs VALUES(?,?,?,?,?,?)',(secrets.token_hex(12),pid,name,datetime.date.today().isoformat(),digest,seal(json.dumps(blocks,ensure_ascii=False))))
        con.execute('UPDATE projects SET rev=rev+1 WHERE id=?',(pid,))
    return {'message':f'已保存 {len(blocks)} 段文字，跳过 {skip} 个无文字页。'}
def actions(a):
    action=a['action'];pid=a.get('pid','')
    with db() as con:
        if action=='projects':return {'projects':[dict(r) for r in con.execute('SELECT id,title FROM projects ORDER BY rowid DESC')]}
        if action=='create':
            title=a['title'].strip()
            if not 1<=len(title)<=30 or title=='临时对话':raise Notice('请取 1 至 30 字的项目名。')
            pid=secrets.token_hex(12)
            try:con.execute("INSERT INTO projects VALUES(?,?,?,1)",(pid,title,b''))
            except sqlite3.IntegrityError:raise Notice('项目名已用，请换一个。')
            return {'pid':pid}
        if action in ('remember','forget','remove','drop'):con.execute('BEGIN IMMEDIATE')
        cur=lookup(con,pid)
        if action=='open':
            docs=con.execute('SELECT id,name,stamp,substr(digest,1,10) AS digest FROM docs WHERE pid=? ORDER BY rowid DESC',(pid,))
            return {'pid':pid,'title':cur['title'],'rev':cur['rev'],'text':unseal(cur['note']),'docs':[dict(r) for r in docs]}
        verify(con,pid,a.get('rev'))
        if action=='search':
            keys=a['q'].casefold().strip().split()
            if not keys or len(a['q'])>80:raise Notice('请输入 1 至 80 个字符的关键词。')
            found=[]
            for r in con.execute('SELECT * FROM docs WHERE pid=? ORDER BY rowid DESC',(pid,)):
                for i,(place,text) in enumerate(json.loads(unseal(r['body']))):
                    lower=text.casefold()
                    if all(x in lower for x in keys):
                        found.append({'doc':r['id'],'i':i,'info':place,'name':r['name'],'date':r['stamp'],'text':text})
                        if len(found)>=12:return {'hits':found}
            return {'hits':found}
        if a.get('approved') is not True:raise Notice('需要本人确认。')
        if action=='remember':
            s=a['text'].strip()
            if not 1<=len(s)<=600:raise Notice('记忆长度为 1 至 600 字。')
            con.execute('UPDATE projects SET note=? WHERE id=?',(seal(s),pid))
        elif action=='forget':con.execute('UPDATE projects SET note=? WHERE id=?',(b'',pid))
        elif action=='remove':
            row=con.execute('SELECT name FROM docs WHERE id=? AND pid=?',(a['doc'],pid)).fetchone()
            if row and con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='versions'").fetchone():
                con.execute('DELETE FROM versions WHERE p=? AND name=?',(pid,row[0]))
                con.execute('DELETE FROM index40 WHERE p=? AND id=?',(pid,a['doc']))
            if con.execute('DELETE FROM docs WHERE id=? AND pid=?',(a['doc'],pid)).rowcount!=1:raise Notice('没有该记录。')
        elif action=='drop':
            import journal
            journal.drop(con,pid)
            con.execute('DELETE FROM projects WHERE id=?',(pid,))
            return {'ok':True}
        else:raise Notice('操作不在允许范围内。')
        con.execute('UPDATE projects SET rev=rev+1 WHERE id=?',(pid,))
        return {'ok':True}
def context(a):
    pid=a.get('pid','');ref=a.get('ref')
    if not pid:
        if ref:raise Notice('引用资料前先选项目。')
        return '',None
    with db() as con:
        project=verify(con,pid,a.get('rev'))
        note=unseal(project['note'])
        if not ref:return note,None
        row=con.execute('SELECT * FROM docs WHERE pid=? AND id=?',(pid,ref['doc'])).fetchone()
        if not row:raise Notice('该资料不属于当前项目或已移除。')
        blocks=json.loads(unseal(row['body']))
        i=ref['i']
        if type(i)!=int or not 0<=i<len(blocks):raise Notice('请重新选择原文段。')
        place,txt=blocks[i]
        return note,f"资料快照 {row['name']} {place}（入库日 {row['stamp']}，请勿推断为最新版本）\n{txt}"
