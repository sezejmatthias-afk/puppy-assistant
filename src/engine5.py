"""Single request, private CPU worker. Call only while holding core.gate()."""
import os,sys,ctypes,subprocess,socket,secrets,json,http.client,threading,time,hashlib,stat,re
from pathlib import Path
import core
from core import Notice
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parent/'engine'
EXE=ROOT/'llama-server.exe'
def pick():
    import tkinter as tk
    from tkinter import filedialog
    win=tk.Tk();win.withdraw();win.attributes('-topmost',True)
    try:
        file=filedialog.askopenfilename(parent=win,title='选择本机 GGUF 文件',filetypes=[('GGUF 模型','*.gguf')])
        if not file:raise Notice('已取消选择。')
        return inspect(file)['path']
    finally:win.destroy()
def inspect(path):
    try:
        raw=str(path).strip().strip('"')
        if not re.match(r'^[A-Za-z]:[\\/]',raw) or ':' in raw[2:] or len(raw)>900:raise ValueError()
        p=Path(raw)
        if p.suffix.lower()!='.gguf' or re.search(r'-\d{5}-of-\d{5}\.gguf$',p.name,re.I):raise ValueError()
        if ctypes.windll.kernel32.GetDriveTypeW(p.anchor) not in (2,3):raise ValueError()
        for q in [*reversed(p.parents),p]:
            if q.lstat().st_file_attributes & (0x400|0x1000|0x40000|0x400000):raise ValueError()
        s=p.stat()
        if not stat.S_ISREG(s.st_mode) or not 128<=s.st_size<=96*2**30:raise ValueError()
        with p.open('rb') as f:
            head=f.read(65536)
            if head[:4]!=b'GGUF' or int.from_bytes(head[4:8],'little') not in (2,3):raise ValueError()
            f.seek(max(0,s.st_size-65536));tag=hashlib.sha256(head+f.read(65536)).hexdigest()
        return dict(path=str(p),size=s.st_size,stamp=s.st_mtime_ns,tag=tag)
    except (ValueError,OSError):raise Notice('请选择本机已完整保存的单文件 GGUF。请检查路径、分卷和文件格式。')
def check(d):
    files=d['files']
    if not files or any(inspect(f['path'])!=f for f in files):raise Notice('模型文件已变动。请在模型中心核对后重新登记。')
    return files
def budget(d,ctx):
    need=sum(f['size'] for f in d['files'])/2**30+7.5+(1.5 if ctx==16384 else 0)+(1 if len(d['files'])>1 else 0)
    if core.resource()<need:raise Notice(f'当前可用内存较少，加载此模型建议至少留出 {need:.1f} GiB。可改选较小模型或稍后重试。')
    if core.load()>={'office':70,'eco':55,'power':78}[core.current()]:raise Notice('处理器正忙，已暂停加载。')
def command(d,port,ctx,threads,alias):
    files=d['files']
    args=[str(EXE),'-m',files[0]['path'],'--offline','--host','127.0.0.1','--port',str(port),'--alias',alias,'--no-webui','--no-ui-mcp-proxy','--no-warmup','--threads-http','2','-ngl','0','-t',str(threads),'-tb',str(threads),'--poll','0','-np','1','-c',str(ctx),'-b','128','-ub','128','--no-cache-prompt','--no-context-shift']
    if len(files)>1:args+=['--mmproj',files[1]['path']]
    else:args+=['--no-mmproj']
    if d['protocol']=='embed':
        args[args.index('-b')+1]=str(ctx);args[args.index('-ub')+1]=str(ctx)
        args+=['--embedding','--pooling','mean']
    return args
def child_env(key):
    env={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','SYSTEMDRIVE','TEMP','TMP','NUMBER_OF_PROCESSORS','PROCESSOR_ARCHITECTURE','LOCALAPPDATA','USERPROFILE','APPDATA','COMSPEC'}}
    env.update(PATH=str(ROOT)+';'+str(Path(sys.executable).parent if not hasattr(sys,'_MEIPASS') else sys._MEIPASS)+';'+env['SYSTEMROOT']+r'\System32',LLAMA_API_KEY=key,OMP_NUM_THREADS='1',HF_HUB_OFFLINE='1')
    return env
def job_for(p):
    import win32job as w,win32api,win32con
    job=w.CreateJobObject(None,'')
    info=w.QueryInformationJobObject(job,w.JobObjectExtendedLimitInformation)
    info['BasicLimitInformation']['LimitFlags']|=w.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    w.SetInformationJobObject(job,w.JobObjectExtendedLimitInformation,info)
    h=win32api.OpenProcess(win32con.PROCESS_SET_QUOTA|win32con.PROCESS_TERMINATE,False,p.pid)
    try:w.AssignProcessToJobObject(job,h)
    finally:h.Close()
    return job
def ready(p,port,key,alias):
    end=time.monotonic()+115
    while time.monotonic()<end and p.poll() is None:
        c=http.client.HTTPConnection('127.0.0.1',port,timeout=0.65)
        try:
            c.request('GET','/v1/models',headers={'Authorization':'Bearer '+key})
            r=c.getresponse();raw=r.read(1024*1024)
            if r.status==200 and any(x.get('id')==alias for x in json.loads(raw)['data']) and p.poll() is None:return
        except (OSError,ValueError,KeyError,http.client.HTTPException):pass
        finally:c.close()
        time.sleep(.12)
    raise Notice('内置引擎未能载入文件。请核对模型架构、量化格式、视觉投影文件或可用内存。')
@contextmanager
def opened(d,ctx=8192):
    check(d)
    if core.owned:
        for tag in core.names('/api/ps'):
            if tag in core.owned:
                core.check_model(tag,False)
                core.api('/api/generate',dict(model=tag,keep_alive=0),timeout=28)
                core.owned.discard(tag)
    budget(d,ctx)
    with socket.socket() as lease:
        lease.bind(('127.0.0.1',0));port=lease.getsockname()[1]
    key=secrets.token_urlsafe(40);alias='dog-'+secrets.token_hex(14)
    threads={'office':4,'eco':2,'power':6}[core.current()]
    stopped=threading.Event();low=threading.Event()
    def watch():
        deadline=time.monotonic()+360
        while not stopped.wait(.8):
            if p.poll() is not None:return
            if core.resource()<5.5 or time.monotonic()>deadline:
                low.set();p.terminate();return
    p=job=guard=None
    try:
        p=subprocess.Popen(command(d,port,ctx,threads,alias),cwd=ROOT,env=child_env(key),stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL,close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        job=job_for(p)
        guard=threading.Thread(target=watch,daemon=True);guard.start()
        ready(p,port,key,alias)
        yield dict(d,model=alias,base=f'http://127.0.0.1:{port}/v1',key=key)
    except Exception as exc:
        if low.is_set():raise Notice('内存余量过低或运行超时，已结束本次内置推理。')
        if isinstance(exc,Notice):raise
        raise Notice('内置引擎启动失败，请检查运行权限、内存和文件位置。') from exc
    finally:
        stopped.set()
        if guard:guard.join(timeout=1)
        if p is not None and p.poll() is None:
            try:p.terminate();p.wait(timeout=4)
            except (OSError,subprocess.TimeoutExpired):pass
        if job:job.Close()
def test_binary():
    result=subprocess.run([EXE,'--version'],cwd=ROOT,env=child_env(''),capture_output=True,timeout=12,creationflags=subprocess.CREATE_NO_WINDOW)
    return result.returncode==0 and b'13171' in result.stdout+result.stderr

