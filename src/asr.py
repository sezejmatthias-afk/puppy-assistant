"""Transcribe input through selected services. Model lifecycle belongs to Ollama."""
import contextlib,base64,io,wave,re
import core
from office import must
from core import Notice
NAME='frozenlab/qwen3-asr:0.6b'
def qwen(d):
    return d['model'].lower() in {NAME, 'frozenlab/qwen3-asr:1.7b', 'frozenlab/qwen3-asr:latest','frozenlab/qwen3-asr'}
def qwen_text(value):
    must(isinstance(value,str),'千问未返回转写文本。')
    text=value.split('<asr_text>',1)[-1].replace('<|im_end|>','').strip()
    must(0<len(text)<=24000 and not re.fullmatch(r'language\s+[a-z]+',text,re.I),'未识别出清晰人声。')
    return text
def check_audio(wav):
    try:
        with wave.open(io.BytesIO(wav)) as file:
            size=file.getnframes()
            must(file.getnchannels()==1 and file.getframerate()==16000 and file.getsampwidth()==2 and 0<size<=16000*31 and len(file.readframes(size))==2*size,'千问转写需要 16 kHz 单声道录音。请重新选择文件。')
    except (EOFError,wave.Error):raise Notice('录音数据不完整，请重新选择原文件。')
def qwen_chat(d,wav):
    check_audio(wav)
    response=core.api('/api/chat',dict(model=d['model'],stream=False,messages=[dict(role='user',content='',images=[base64.b64encode(wav).decode('ascii')])]),timeout=180)
    must(response.get('done') and response.get('model','').lower()==d['model'].lower(),'千问转写未完成，请检查 Ollama 中的语音型号。')
    return qwen_text(response.get('message',{}).get('content'))
def default():
    import hub5
    d=hub5.native('asr')
    must(d,'请打开 Ollama，选择 frozenlab/qwen3-asr:0.6b。准备好后回到模型中心刷新模型，或在“按任务分配”选择转写服务。')
    return d
def require():return default()
def fingerprint():
    d=default()
    return ['ollama-asr-5',d['model'],d['version']]
def ready():
    try:
        import hub5
        return bool(hub5.resolve('asr'))
    except Exception:return False
def endpoint(d):
    return dict(d,protocol='asr',base='http://127.0.0.1:11434/v1',key='')
@contextlib.contextmanager
def using(d,task):
    import hub5
    hub5.validate_ollama(d,task)
    tag=d['model'].lower();running=core.names('/api/ps')
    for name in running:
        if name==tag:continue
        must(name in core.owned,'Ollama 中有其他窗口正在使用的模型。请等它空闲后重试。')
        core.check_model(name,False)
        core.api('/api/generate',dict(model=name,keep_alive=0),timeout=25);core.owned.discard(name)
    now=core.names('/api/ps')
    must(all(n==tag for n in now),'上个模型还在退出，请稍后重试。')
    must(core.load()< (58 if core.current()=='eco' else 75) and core.resource()>=(6 if tag in now else (max(9,7+d['size']/2**30) if task!='embed' else max(8,6+d['size']/2**30))),'模型较大或电脑正在忙，请稍后继续语音任务。')
    try:yield endpoint(d)
    finally:
        if tag not in now:
            core.owned.add(tag)
            if task!='embed':
                try:
                    core.api('/api/generate',dict(model=d['model'],keep_alive=0),timeout=28)
                    core.owned.discard(tag)
                except Notice:pass
def transcribe(wav,d=None):
    import hub5
    d=d or default()
    with using(d,'asr') as cfg:
        if qwen(d):return qwen_chat(d,wav)
        try:obj=hub5.upload(cfg,wav)
        except Notice:raise Notice('Ollama 转写失败。请检查音轨、模型的音频能力及 Ollama 版本。')
    t=obj.get('text','')
    must(isinstance(t,str) and 0<len(t.strip())<=24000,'未识别出清晰人声。')
    return t.strip()
def speak(d,text):
    import services
    with using(d,'speech') as cfg:
        return services.exchange(cfg,'/audio/speech',dict(model=d['model'],input=text,response_format='wav'),audio=True)

