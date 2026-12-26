import base64,json,re,time,threading
import hub5,core,library,journal,knowledge,workshop,desktop,longjob,files,office,voice,services
from office import must
from core import Notice
from urllib.parse import unquote
def tool(h,n):
    s=h.server;path=h.path
    if path in ('/history4','/resource4','/billing4','/desk4','/kb4'):
        must(0<n<=(62*2**20 if path=='/history4' else 50000),'数据大小有误。')
        a=json.loads(h.readbody(n))
        if path=='/history4':
            if a['op'] in ('restore','backup','list') and core.resource()<1.25:raise Notice('请等待电脑释放资源后再读取历史或备份。')
            return journal.handle(a)
        if path=='/resource4':return desktop.health(a,s)
        if path=='/billing4':return journal.billing(a)
        if path=='/desk4':return desktop.run(s,a)
        return knowledge.extraOps(a)
    must(s.busy.acquire(False),'还有一项工作在进行，请稍后再试。')
    try:
        if path=='/work4':
            k=int(h.headers['X-Bytes']);must(0<k<64000 and 0<n-k<=40*2**20,'请选择合计 40 MiB 内的文件。')
            a=json.loads(h.readbody(k))
            with core.gate():
                must(core.resource()>2.3 and core.load()<80,'当前负载较高，请稍等。')
                return workshop.process(workshop.readitems(h.readbody(n-k),a),a)
        if path=='/put4':
            must(0<n<=20*2**20 and h.headers.get('X-Approve')=='yes','仅接收确认过的文件。')
            must(core.resource()>2.3 and core.load()<80,'当前负载较高，请稍等。')
            return knowledge.update(h.headers['X-Project'],int(h.headers['X-Revision']),unquote(h.headers['X-Name']),h.readbody(n),h.headers['X-Action'])
        if path=='/long4' and h.headers.get('X-Block'):
            must(0<n<=longjob.BLOCK,'分片过大。')
            return longjob.process(s,dict(op='block',id=h.headers['X-Block'],offset=h.headers['X-At']),h.readbody(n))
        must(0<n<=(1500000 if path=='/listen4' else 40000),'操作参数过长。')
        a=json.loads(h.readbody(n))
        hub5.scope(a)
        if path=='/free4':return desktop.release(a)
        if path=='/long4':return longjob.process(s,a)
        if path=='/search4':
            with core.gate():return dict(hits=knowledge.find(a,a['q']))
        if path=='/ask4':
            if a.get('pid'):
                with library.db() as c:journal.scope(c,a)
            with core.session(ctx=8192,task=a['route'] if a.get('route') in ('translate','audio','agent') else 'office'):
                val,tag=core.run(a['q'],material=a['text'])
            must('达到长度上限' not in tag,'模型输出截断，请缩小任务。')
            if a.get('pid'):
                with library.db() as c:journal.scope(c,a)
            return dict(text=val,tag=tag)
        if path=='/listen4':
            wav=base64.b64decode(a['wav'],validate=True);must(wav.startswith(b'RIFF') and len(wav)<=1000000,'仅接收短录音。')
            return dict(text=core.run('',wav=wav)[0])
        if path=='/tts4':
            if a.get('auto'):
                speech=hub5.speak(a)
                if speech:return speech
                if a.get('reply'):return {'system':True}
            import http.client
            must(a.get('confirm') is True and 0<len(a['text'])<=3000 and re.fullmatch(r'[\w./-]*qwen3[-_.]tts[\w./-]*',a['model'],re.I),'请填写本地 Qwen3-TTS 服务的模型名。')
            port=int(a['port']);must(1024<=port<=65535 and port!=s.server_port,'请核对本地服务端口。')
            must(core.resource()>=10 and core.load()<65,'可用资源较少，请先用系统朗读。')
            with core.gate():
                c=http.client.HTTPConnection('127.0.0.1',port,timeout=90)
                try:
                    body=dict(model=a['model'],input=a['text'],voice=a['voice'][:64],response_format='wav')
                    c.request('POST','/v1/audio/speech',json.dumps(body).encode(),{'Content-Type':'application/json'})
                    r=c.getresponse();audio=r.read(20*2**20+1)
                    must(r.status==200 and audio[:4]==b'RIFF' and len(audio)<=20*2**20,'语音服务未返回 WAV。')
                    return dict(data=base64.b64encode(audio).decode())
                finally:c.close()
        raise Notice('未找到工具。')
    finally:s.busy.release()

