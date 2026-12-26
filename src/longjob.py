"""Seekable encrypted spool. The browser authorizes a File only for the current run."""
import tempfile,shutil,hashlib,io,secrets,math,time,re,json,base64,wave,struct,array,os
from pathlib import Path
import hub5,av,core,asr,journal,voice,files,focus,library
from office import must
from core import Notice
BLOCK=2*2**20
class Spool:
    def __init__(self,a):
        self.size=a['size'];self.pid=a.get('pid') or '';self.rev=a.get('rev');self.ext=a['ext']
        must(self.ext in files.AUDIO|files.VIDEO and 0<self.size<=4*2**30,'请选择 4 GiB 以内的常见音视频文件。')
        core.ROOT.mkdir(parents=True,exist_ok=True)
        must(shutil.disk_usage(core.ROOT).free>self.size*1.03+6*2**30,'保存临时分片后需有 6 GiB 可用磁盘。')
        self.fp=tempfile.TemporaryFile(dir=core.ROOT);self.idx=[];self.buf=b'';self.bi=-1;self.pos=0
        self.id=secrets.token_hex(16);self.sha=hashlib.sha256();self.uploaded=0;self.touch=time.monotonic()
    def close(self):
        self.fp.close();self.buf=b''
    def add(self,n,block):
        must(n==self.uploaded and n<self.size and len(block)==min(BLOCK,self.size-n),'文件片段顺序有误，请重新选择。')
        enc=library.protect(block);self.idx.append((self.fp.tell(),len(enc)));self.fp.write(enc)
        self.sha.update(block);self.uploaded+=len(block)
    def tell(self):return self.pos
    def seekable(self):return True
    def readable(self):return True
    def seek(self,n,w=0):
        self.pos=[0,self.pos,self.size][w]+n
        if self.pos<0:raise OSError()
        return self.pos
    def read(self,n=-1):
        if n<0:n=self.size-self.pos
        must(n<=16*2**20,'单次读取过大。')
        out=bytearray()
        while n>0 and self.pos<self.size:
            i,k=divmod(self.pos,BLOCK)
            if i!=self.bi:
                off,size=self.idx[i];self.fp.seek(off);self.buf=library.protect(self.fp.read(size),True);self.bi=i
            m=min(n,len(self.buf)-k);must(m>0,'分片读取失败。')
            out.extend(self.buf[k:k+m]);n-=m;self.pos+=m
        return bytes(out)
    def duration(self,mode):
        self.seek(0)
        with av.open(self,options={'protocol_whitelist':'pipe','threads':'1'}) as c:
            must(set(c.format.name.split(','))&{'wav','mp3','mov','mp4','matroska','webm','m4a','flac','ogg','aac'},'请选普通本地音视频。')
            selected=[]
            if mode!='frames':
                must(c.streams.audio,'未找到原声，请选择只看画面。');selected.append(c.streams.audio[0])
            if mode!='audio':
                must(c.streams.video,'请选择音频模式。');selected.append(c.streams.video[0])
            length=min((float(t.duration*t.time_base) if t.duration and t.time_base else (c.duration or 0)/1e6) for t in selected)
            must(0<length<=28800,'需要可定位的时长，单次至多 8 小时。')
            return round(length,3)
def denoise(wav):
    with wave.open(io.BytesIO(wav),'rb') as w:pcm=w.readframes(w.getnframes())
    g=av.filter.Graph()
    src=g.add_abuffer(sample_rate=16000,format='s16',layout='mono',time_base='1/16000')
    src.link_to(f:=g.add('afftdn','nr=10:nf=-35'));f.link_to(k:=g.add('aformat','sample_fmts=s16:sample_rates=16000:channel_layouts=mono'));k.link_to(g.add('abuffersink'));g.configure()
    frame=av.AudioFrame(format='s16',layout='mono',samples=len(pcm)//2);frame.sample_rate=16000;frame.pts=0
    frame.planes[0].update(pcm);g.push(frame);g.push(None);out=bytearray()
    while True:
        try:r=g.pull()
        except (av.error.EOFError,av.error.BlockingIOError):break
        out.extend(bytes(r.planes[0])[:2*r.samples])
    must(out,'降噪失败，请关闭降噪后重试。')
    return to_wav(out[:len(pcm)])
def to_wav(raw):
    dst=io.BytesIO()
    with wave.open(dst,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(raw)
    return dst.getvalue()
def speakerFiles(folder):
    p=voice.local_folder(folder)
    ls=[p/'segmentation.onnx',p/'speaker.onnx'];out=[]
    for f in ls:
        must(f.is_file() and not (f.lstat().st_file_attributes&1024) and 0<f.stat().st_size<128*2**20,'请在选定的本地目录准备 segmentation.onnx 和 speaker.onnx。')
        out.append((str(f),f.stat().st_size,f.stat().st_mtime_ns))
    return out
def diarize(wav,folder,offset):
    import sherpa_onnx as s
    seg,emb=speakerFiles(folder)
    must(core.resource()>=10,'说话人区分需要额外的空闲内存。')
    with core.gate():
        cfg=s.OfflineSpeakerDiarizationConfig(
          segmentation=s.OfflineSpeakerSegmentationModelConfig(pyannote=s.OfflineSpeakerSegmentationPyannoteModelConfig(model=seg[0]),num_threads=1),
          embedding=s.SpeakerEmbeddingExtractorConfig(model=emb[0],num_threads=1),
          clustering=s.FastClusteringConfig(num_clusters=-1,threshold=.5))
        must(cfg.validate(),'请检查说话人模型。')
        sd=s.OfflineSpeakerDiarization(cfg)
        with wave.open(io.BytesIO(wav)) as w:pcm=w.readframes(w.getnframes())
        samples=array.array('f',(x/32768 for x in array.array('h',pcm)))
        segments=sd.process(samples).sort_by_start_time()
    out=[]
    for x in segments[:40]:
        if x.end-x.start<.3:continue
        data=pcm[2*int(x.start*16000):2*int(x.end*16000)]
        try:text=core.run('',wav=to_wav(data))[0]
        except Notice as e:
            if '未识别出清晰人声' not in str(e):raise
            text='（待复听）'
        out.append(f'{offset+x.start:.1f}s · 说话人 {x.speaker+1}　'+text)
    must(len(segments)<=40,'发言交替过密，请关闭说话人区分。')
    return '\n'.join(out) or '（本段未分出说话人）'
def progress(a,job,key,save=None):
    if not job.pid or not a.get('cache'):return
    if save is not None and shutil.disk_usage(core.ROOT).free<7*2**30:return
    with journal.db() as c:
        library.verify(c,job.pid,job.rev)
        now=int(time.time());c.execute('DELETE FROM progress WHERE t<? OR t>?',(now-7*86400,now+5))
        if save is None:
            row=c.execute('SELECT data FROM progress WHERE p=? AND k=?',(job.pid,key)).fetchone()
            if row:return journal.dec(row[0])
        else:
            data=journal.enc(save)
            if len(data)<512*1024:
                c.execute('INSERT OR REPLACE INTO progress VALUES(?,?,?,?)',(job.pid,key,now,data))
                c.execute('DELETE FROM progress WHERE p=? AND rowid NOT IN (SELECT rowid FROM progress WHERE p=? ORDER BY t DESC,rowid DESC LIMIT 1200)',(job.pid,job.pid))
                if c.execute('SELECT coalesce(sum(length(data)),0) FROM progress WHERE p=?',(job.pid,)).fetchone()[0]>64*2**20:
                    c.execute('DELETE FROM progress WHERE p=? AND rowid IN (SELECT rowid FROM progress WHERE p=? ORDER BY t LIMIT 50)',(job.pid,job.pid))
def step(a,job):
    off=int(a['start']);mode=a['mode'];must(mode in ('audio','both','frames') and 0<=off<28800,'请检查片段。')
    audio=mode!='frames';vision=mode!='audio';question=voice.checked_request(a.get('task',''))
    identity=[job.pid,job.rev,job.sha.hexdigest(),off,'dog5.1.0']
    def key(kind,values):return hashlib.sha256(json.dumps([identity,kind,values]).encode()).hexdigest()
    tx='';info='';view=None;hit=[];flags=[]
    if audio:
        folder=a.get('speakers','')
        sig=[hub5.fingerprint('asr'),bool(a.get('denoise')),speakerFiles(folder) if folder else '']
        k=key('asr',sig);x=progress(a,job,k)
        if x:tx=x['tx'];hit.append('转写')
        else:
            job.seek(0)
            with core.gate():info,_,_,wav=files.clip(job,off,True)
            if a.get('denoise'):wav=denoise(wav)
            try:tx=diarize(wav,folder,off) if folder else core.run('',wav=wav)[0]
            except Notice as e:
                if '未识别出清晰人声' not in str(e):raise
                tx='（未识别出清晰人声，请复听）'
            progress(a,job,k,dict(tx=tx))
    narration=''
    if vision:
        k=key('frames',[av.__version__]);x=progress(a,job,k)
        if x:info=x['info'];view=base64.b64decode(x['jpg']);hit.append('选图')
        else:
            job.seek(0)
            with core.gate():info,_,view,_=focus.highlights(job,off,30)
            progress(a,job,k,dict(info=info,jpg=base64.b64encode(view).decode()))
        must('到解码上限' not in info,'视频解码未覆盖本段，请降低视频分辨率或帧率。')
        tag=hub5.fingerprint('vision') or next((d.get('digest') for d in core.api('/api/tags').get('models',[]) if d.get('name','').lower()==core.DEEP.lower()),None)
        k=key('vision',[tag,hashlib.sha256(view).hexdigest(),tx,question])
        result=progress(a,job,k) if tag else None
        if result:narration=result['text'];hit.append('讲解')
        else:
            narration,why=core.run('逐段分析所见，保留秒数、图例、单位。原声和画面分开核对。只写要点，最多200字。'+info+'\n任务：'+question,material=tx[:3500],image=view)
            must('达到长度上限' not in why,'片段输出不全，请缩短要求。')
            if tag:progress(a,job,k,dict(text=narration))
    if job.pid:
        with library.db() as c:library.verify(c,job.pid,job.rev)
    return dict(tx=tx,visual=narration,info=info if vision else '',reuse=hit,sec=off)
def process(s,a,part=None):
    op=a['op'];job=getattr(s,'spool',None)
    if op=='start':
        if a.get('pid'):
            with library.db() as c:library.verify(c,a['pid'],a['rev'])
        must(not job,'已有文件在处理，请先取消前项。')
        s.spool=Spool(a);return dict(id=s.spool.id)
    must(job and job.id==a.get('id'),'文件授权已过期，请重新选择。')
    job.touch=time.monotonic()
    if op=='close':job.close();s.spool=None;return {'ok':True}
    if op=='block':job.add(int(a['offset']),part);return {'ok':True}
    must(job.uploaded==job.size,'尚未收到完整文件。')
    if job.pid:
        with library.db() as c:library.verify(c,job.pid,job.rev)
    if op=='length':return dict(seconds=job.duration(a['mode']))
    if op=='step':
        if a.get('plan'):must(a['plan']==hub5.state_now()['rev'],'任务分配已更新，请重新加入队列。')
        hub5.scope(dict(pid=job.pid,rev=job.rev))
        return step(a,job)
    raise Notice('请选择支持的操作。')

