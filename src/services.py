"""Desktop service profiles, Windows user encryption and one-use request previews."""
import json,re,ssl,sqlite3,ipaddress,socket,base64,sys,time,http.client as http,urllib.parse as url,secrets,contextlib
import core, library,material
from core import Notice

def endpoint(raw):
    v=str(raw).strip().rstrip('/')
    try:
        if not v.isascii() or len(v)>1024 or not re.fullmatch(r'https?://[A-Za-z0-9.\-:\[\]]+(?:/[\w.~/\-]*)?',v):raise ValueError()
        p=url.urlsplit(v)
        host=p.hostname or ''
        if not host or p.port==0 or any(c in ['.','..'] for c in p.path.split('/')) or '//' in p.path:raise ValueError()
        local=host in ('127.0.0.1','localhost','::1')
        if not local and (p.scheme!='https' or '.' not in host or host.endswith('.local')):raise ValueError()
        if p.path.endswith(('/chat/completions','/messages','/models','/responses','/audio/speech','/audio/transcriptions','/embeddings')):raise Notice('请填服务的基础地址，末尾的具体功能路径由程序添加。')
        return p,local
    except ValueError:raise Notice('远程地址请填 HTTPS 基础地址。本机可用 http://127.0.0.1:端口/v1。密钥填在单独的框里。')
@contextlib.contextmanager
def db():
    core.ROOT.mkdir(parents=True,exist_ok=True)
    with contextlib.closing(sqlite3.connect(core.ROOT/'model-services.sqlite3',timeout=4)) as c,c:
        c.execute('PRAGMA secure_delete=ON')
        c.execute('CREATE TABLE IF NOT EXISTS configs(id TEXT PRIMARY KEY,profile BLOB)')
        yield c
def public(d):
    import hub5
    f=d.get('files')
    return {**{k:d[k] for k in ('id','name','base','model','protocol','version')},'hasKey':bool(d.get('key')),'local':bool(f) or endpoint(d['base'])[1],'file':bool(f),'caps':hub5.caps(d),'size':sum(i['size'] for i in f or []),'voice':d.get('voice',''),'vision':d.get('vision',False)}
def get(c,ident,ver):
    row=c.execute('SELECT profile FROM configs WHERE id=?',(ident,)).fetchone()
    if not row:raise Notice('服务已移除，请重新选择。')
    d=json.loads(library.unseal(row[0]))
    if d['id']!=ident or d['version']!=ver:raise Notice('服务已更新，请重新选择并核对地址。')
    return d
def field(v,m):
    return isinstance(v,str) and len(v)<=m and all(i.isprintable() and ord(i)!=127 for i in v)
def profiles(a):
    if not isinstance(a,dict):raise Notice('参数格式错误。')
    op=a.get('op');ident=a.get('id','')
    with db() as c:
        if op=='list':return {'rows':[public(json.loads(library.unseal(r[0]))) for r in c.execute('SELECT profile FROM configs ORDER BY rowid')]}
        c.execute('BEGIN IMMEDIATE')
        d=get(c,ident,a.get('version')) if ident else {}
        if d.get('files') and op!='drop':raise Notice('文件模型仅可在模型中心管理。')
        if op=='save':
            name=a.get('name','').strip();base=a.get('base','').strip().rstrip('/');proto=a.get('protocol');model=a.get('model','').strip()
            key=a.get('key','').strip()
            p,loc=endpoint(base)
            if not name or not field(name,42) or not field(model,180) or any(ch.isspace() for ch in model) or proto not in ('chat','responses','messages','asr','speech','embed'):raise Notice('请填写服务名称，核对协议和模型 ID。')
            if d and not key and not a.get('clearKey'):
                if d['key'] and (d['base']!=base or d['protocol']!=proto):raise Notice('地址或协议已变，请重新输入对应的密钥。')
                key=d['key']
            if (not loc and not key) or (key and not re.fullmatch(r'[\x21-\x7e]{1,4096}',key)):raise Notice('请在密钥框填入该服务的有效密钥。')
            if not ident and c.execute('SELECT COUNT(*) FROM configs').fetchone()[0]>=128:raise Notice('服务上限为 128 个，请先移除旧服务。')
            voice=a.get('voice','').strip()
            if not field(voice,80):raise Notice('请核对音色。')
            if d and a.get('vision',False)==d.get('vision',False) and d.get('voice','')==voice and all(d[k]==val for k,val in zip(('name','base','key','model','protocol'),(name,base,key,model,proto))):return public(d)
            payload=dict(vision=a.get('vision') is True and proto in ('chat','messages','responses'),voice=voice,id=ident or secrets.token_hex(12),version=secrets.token_hex(12),name=name,model=model,key=key,protocol=proto,base=base)
            c.execute('INSERT OR REPLACE INTO configs VALUES(?,?)',(payload['id'],library.seal(json.dumps(payload,ensure_ascii=False))))
            return public(payload)
        if not d:raise Notice('请先保存服务。')
        if op=='drop' and a.get('confirmed') is True:
            c.execute('DELETE FROM configs WHERE id=?',(ident,));return dict(ok=True)
        if op not in ('listModels','test') or a.get('confirmed') is not True:raise Notice('请先确认服务地址。')
    obj=exchange(d,'/models')
    rows=obj.get('data',obj.get('models'))
    if not isinstance(rows,list):raise Notice('接口已回应，未返回标准型号目录。请核对协议或手动填写模型 ID。')
    models=[]
    for item in rows[:2000]:
        val=item.get('id') if isinstance(item,dict) else item
        if val and field(val,180) and val!=d['key'] and not any(ch.isspace() for ch in val) and val not in models:models.append(val)
    return dict(models=models,count=len(models))

def exchange(d,path,body=None,mime='application/json',audio=False):
    p,loc=endpoint(d['base'])
    host=p.hostname;port=p.port or (443 if p.scheme=='https' else 80)
    proto=d['protocol'];key=d['key']
    if proto=='messages' and not p.path.endswith('/v1'):path='/v1'+path
    headers={'Accept':'audio/wav' if audio else 'application/json','Content-Type':mime,'Connection':'close'}
    if proto=='messages':
        headers['anthropic-version']='2023-06-01'
        if key:headers['x-api-key']=key
    elif key:headers['Authorization']='Bearer '+key
    conn=None
    try:
        candidates=socket.getaddrinfo(host,port,type=socket.SOCK_STREAM)
        for x in candidates:
            ip=ipaddress.ip_address(x[4][0])
            if loc and not ip.is_loopback or not loc and (not ip.is_global or ip.is_multicast or ip.is_reserved):raise Notice('地址解析到非预期的网络范围。请核对服务地址和代理。')
        if not candidates:raise Notice('服务地址尚未解析。')
        def dial(*args,**kw):
            for family,typ,proto,canon,addr in candidates:
                sock=socket.socket(family,typ,proto)
                try:sock.settimeout(12);sock.connect(addr);sock.settimeout(180 if body else 18);return sock
                except OSError:sock.close()
            raise OSError('connect')
        conn=(http.HTTPSConnection if p.scheme=='https' else http.HTTPConnection)(host,port,timeout=180 if body else 18)
        conn._create_connection=dial
        conn.request('POST' if body else 'GET',p.path+path,body if isinstance(body,bytes) else json.dumps(body,ensure_ascii=False).encode() if body else None,headers)
        res=conn.getresponse()
        if not 200<=res.status<300:
            reason={401:'请检查密钥和地址。',403:'请检查账号权限。',404:'请核对基础地址、协议或型号。目录不可用时可手填 ID。',429:'请核对额度和频率限制。'}.get(res.status,'请核对服务地址、模型能力和服务端状态。')
            raise Notice('服务返回 HTTP '+str(res.status)+'。'+reason)
        if audio:
            data=res.read(20*2**20+1)
            if len(data)>20*2**20:raise Notice('语音回复超过 20 MiB，请缩短文字。')
            return data
        raw=res.read(5*2**20+1)
        if len(raw)>5*2**20:raise ValueError()
        result=json.loads(raw)
        if not isinstance(result,dict) or result.get('error'):raise ValueError()
        return result
    except Notice:raise
    except Exception:raise Notice('未取得有效响应。请核对服务地址、网络和协议。已提交的请求请先核对用量。')
    finally:
        if conn:conn.close()

def pack(d,msgs,pic):
    proto=d['protocol'];m=[dict(role=r,content=t) for r,t in msgs]
    if pic:
        url64='data:image/jpeg;base64,'+pic;last=m[-1];q=last['content']
        if proto=='chat':last['content']=[dict(type='text',text=q),dict(type='image_url',image_url={'url':url64})]
        if proto=='messages':last['content']=[dict(type='text',text=q),dict(type='image',source=dict(type='base64',media_type='image/jpeg',data=pic))]
        if proto=='responses':last['content']=[dict(type='input_text',text=q),dict(type='input_image',image_url=url64)]
    if proto=='chat':return '/chat/completions',dict(model=d['model'],messages=m,stream=False)
    if proto=='responses':return '/responses',dict(model=d['model'],input=m,store=False,stream=False)
    return '/messages',dict(model=d['model'],messages=m,max_tokens=2048,stream=False)
def parse(d,obj):
    try:
        if d['protocol']=='chat':
            c=obj['choices'][0];answer=c['message']['content'];cut=c.get('finish_reason')=='length'
        elif d['protocol']=='responses':
            answer='\n'.join(x['text'] for item in obj['output'] if item.get('type')=='message' for x in item.get('content',[]) if x.get('type')=='output_text')
            cut=obj.get('status')=='incomplete'
        else:
            answer='\n'.join(x['text'] for x in obj['content'] if x.get('type')=='text');cut=obj.get('stop_reason')=='max_tokens'
        if not isinstance(answer,str) or not answer.strip() or len(answer)>150000:raise ValueError()
        if d['key'] and len(d['key'])>6:answer=answer.replace(d['key'],'[密钥已隐藏]')
        usage=obj.get('usage') or {}
        counts=[usage.get(k) for k in (('prompt_tokens','completion_tokens') if d['protocol']=='chat' else ('input_tokens','output_tokens'))]
        tag=' · 输入 / 输出 '+str(counts[0])+' / '+str(counts[1])+' Token' if all(type(n)==int for n in counts) else ''
        return answer.strip(),tag+(' · 输出达到上限' if cut else '')
    except Exception:raise Notice('已收到服务回应，未读到完整正文。请核对协议和服务端用量。')
