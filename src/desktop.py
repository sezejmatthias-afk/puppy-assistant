"""Opt-in Windows session controls. No hooks, background clipboard monitor, login items or file watchers."""
import threading,time,sys,ctypes,os,subprocess,winreg,re,secrets,json,base64
from pathlib import Path
import core,voice,journal
from office import must
from core import Notice
def power():
    class State(ctypes.Structure):
        _fields_=[('ac',ctypes.c_byte),('flag',ctypes.c_byte),('percent',ctypes.c_ubyte),('reserved',ctypes.c_byte),('b',ctypes.c_long),('c',ctypes.c_long)]
    s=State()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(s)):return '未知'
    return ('电池' if s.ac==0 else '电源' if s.ac==1 else '未知')+(f' · {s.percent}%' if s.percent<=100 else '')
def gpu():
    import win32pdh as p
    q=p.OpenQuery()
    try:
        h=p.AddEnglishCounter(q,r'\GPU Engine(*)\Utilization Percentage')
        p.CollectQueryData(q);time.sleep(.35);p.CollectQueryData(q)
        d=p.GetFormattedCounterArray(h,p.PDH_FMT_DOUBLE);agg={}
        for key,value in d.items():
            k=key.split('luid_')[-1].split('#')[0]
            if isinstance(value,tuple):value=value[-1]
            agg[k]=agg.get(k,0)+max(0,value)
        if agg:return int(min(100,max(agg.values())))
    except Exception:pass
    finally:p.CloseQuery(q)
def health(a,s):
    if a.get('mode') in ('office','eco','power'):
        core.policy=a['mode']
    profile='eco' if power().startswith('电池') else core.policy
    core.effective=profile
    free=core.resource();usage=core.load();busy=usage>={'eco':55,'office':70,'power':78}[profile] or free<6
    o=dict(cpu=usage,ram=round(free,1),power=power(),mode=profile,choice=core.policy,wait=busy,desktop=bool(getattr(s,'nativeOn',False)))
    if a.get('brief'):return o
    try:o['gpu']=gpu()
    except Exception:o['gpu']=None
    try:o['models']=[(d['name'],round(d.get('size_vram',0)/2**30,2)) for d in core.api('/api/ps',timeout=2).get('models',[])]
    except Exception:o['models']=None
    if a.get('pid'):
        import contextlib
        with journal.db() as c:
            p=journal.scope(c,a)
            if a.get('clean') is True:
                c.execute('DELETE FROM progress WHERE p=?',(p,));c.execute('DELETE FROM index40 WHERE p=?',(p,))
            o['sizes']=[c.execute('SELECT coalesce(sum(length(data)),0) FROM '+k+' WHERE p=?',(p,)).fetchone()[0] for k in ['index40','progress','chats']]
        extra=0
        if (core.ROOT/'media-cache-v1.sqlite3').is_file():
            with contextlib.closing(voice.cache_db()) as c:
                extra=c.execute('SELECT coalesce(sum(length(payload)),0) FROM media WHERE owner=?',(voice.owner(a),)).fetchone()[0]
        o['sizes'].append(extra)
    return o
def release(a):
    must(a.get('confirm') is True,'请先确认。')
    released=[]
    if not core.owned:return dict(text='当前没有需要卸载的模型。内置引擎会在本次推理后退出。')
    with core.gate():
        for d in core.api('/api/ps').get('models',[]):
            name=d['name']
            if name.lower() not in core.owned:continue
            core.check_model(name,False)
            core.api('/api/generate',{'model':name,'keep_alive':0},timeout=25)
            released.append(name);core.owned.discard(name.lower())
    return dict(text='已请求卸载 '+', '.join(released) if released else '本次助手没有可卸载的在用模型。')
def verb(enable):
    must(getattr(sys,'frozen',False),'右键菜单请在正式程序中设置。')
    root=winreg.HKEY_CURRENT_USER;key=r'Software\Classes\*\shell\PuppyDesk4';cmd=key+r'\command'
    v='"'+str(Path(sys.executable).resolve())+'" --open "%1"'
    try:
        with winreg.OpenKey(root,cmd) as k:prev=winreg.QueryValueEx(k,'')[0]
        must(v==prev,'右键菜单属于其他程序位置，已保留原设置。')
    except FileNotFoundError:
        if not enable:return
        try:
            with winreg.OpenKey(root,key):raise Notice('已有同名菜单，请保留原项。')
        except FileNotFoundError:pass
    if enable:
        with winreg.CreateKey(root,key) as k:winreg.SetValueEx(k,'',0,winreg.REG_SZ,'用小狗助手打开')
        with winreg.CreateKey(root,cmd) as k:winreg.SetValueEx(k,'',0,winreg.REG_SZ,v)
    else:
        winreg.DeleteKey(root,cmd);winreg.DeleteKey(root,key)
def native(s,key,ready):
    import win32gui as g,win32api as api,win32con as w,win32clipboard as clip
    def pop(kind):
        import localapp
        hwnd=g.GetForegroundWindow();value=''
        if kind in ('select','voice'):
            for i in range(35):
                if not any(api.GetAsyncKeyState(k)&32768 for k in (16,17,18,ord(key),ord('Q'),ord('V'))):break
                time.sleep(.025)
            else:return
        if kind=='select' and hwnd==g.GetForegroundWindow():
            seq=ctypes.windll.user32.GetClipboardSequenceNumber()
            for k,flags in [(17,0),(67,0),(67,2),(17,2)]:api.keybd_event(k,0,flags,0)
            for i in range(25):
                time.sleep(.02)
                if seq!=ctypes.windll.user32.GetClipboardSequenceNumber():
                    if hwnd!=g.GetForegroundWindow():return
                    try:
                        clip.OpenClipboard()
                        try:value=clip.GetClipboardData(w.CF_UNICODETEXT)[:3600]
                        finally:clip.CloseClipboard()
                    except Exception:pass
                    break
        ticket=secrets.token_hex(12)
        s.popups={ticket:(time.monotonic()+80,kind,value,hwnd)}
        localapp.launch(s.link+'~'+ticket,small=True)
    def menu(hwnd,msg,wp,lp):
        if lp==w.WM_LBUTTONUP:pop('chat')
        elif lp==w.WM_RBUTTONUP:
            m=g.CreatePopupMenu()
            for ident,line in [(1,'打开小狗助手'),(2,'关闭托盘和快捷键')]:g.AppendMenu(m,w.MF_STRING,ident,line)
            x,y=g.GetCursorPos();g.SetForegroundWindow(hwnd)
            chosen=g.TrackPopupMenu(m,w.TPM_RETURNCMD|w.TPM_RIGHTBUTTON,x,y,0,hwnd,None)
            g.DestroyMenu(m)
            if chosen==1:pop('chat')
            if chosen==2:g.PostMessage(hwnd,w.WM_CLOSE,0,0)
        return 0
    def hot(hwnd,msg,wp,lp):
        if wp in (1,2,3):pop(['','chat','select','voice'][wp])
        return 0
    def stop(hwnd,msg,wp,lp):g.PostQuitMessage(0);return 0
    h=None;ids=[];nid=None
    try:
        wc=g.WNDCLASS();wc.hInstance=api.GetModuleHandle(None);wc.lpszClassName='DogDesk'+secrets.token_hex(5)
        wc.lpfnWndProc={w.WM_USER+11:menu,w.WM_HOTKEY:hot,w.WM_CLOSE:stop}
        g.RegisterClass(wc)
        h=g.CreateWindow(wc.lpszClassName,'PuppyDesk4',0,0,0,0,0,0,0,wc.hInstance,None)
        for i,ch in enumerate([key,'Q','V'],1):
            g.RegisterHotKey(h,i,0x4003,ord(ch));ids.append(i)
        icon=g.LoadImage(0,str(Path(__file__).with_name('dog.ico')),w.IMAGE_ICON,16,16,w.LR_LOADFROMFILE)
        nid=(h,1,g.NIF_ICON|g.NIF_MESSAGE|g.NIF_TIP,w.WM_USER+11,icon,'小狗助手 · 右键退出')
        g.Shell_NotifyIcon(g.NIM_ADD,nid)
        s.nativeOn=True;s.hwnd=h;ready.set();g.PumpMessages()
    except Exception:s.err='快捷键冲突或托盘不可用，已取消注册。'
    finally:
        if nid:
            try:g.Shell_NotifyIcon(g.NIM_DELETE,(h,1))
            except Exception:pass
        for i in ids:
            try:g.UnregisterHotKey(h,i)
            except Exception:pass
        if h:g.DestroyWindow(h)
        s.nativeOn=False;ready.set()
def run(s,a):
    op=a['op']
    if op=='popup':
        rec=getattr(s,'popups',{}).pop(a.get('ticket'),None)
        must(rec and rec[0]>time.monotonic(),'快捷窗口已过期。')
        if rec[1]=='voice':
            import win32gui as g
            h=rec[3];s.returnTo=(h,g.GetWindowText(h),time.monotonic()+180,a['ticket'])
            return dict(kind=rec[1],target=s.returnTo[1][:80])
        return dict(kind=rec[1],value=rec[2])
    must(a.get('confirm') is True,'请先确认该操作。')
    if op=='insert':
        import win32gui as g,win32api as api,win32clipboard as cp
        h,title,deadline,ticket=getattr(s,'returnTo',(0,'',0,''));s.returnTo=(0,'',0,'')
        value=a['text']
        must(h and ticket==a['ticket'] and title and time.monotonic()<deadline and g.GetWindowText(h)==title and 0<len(value)<=5000,'原窗口已改变，请手动粘贴。')
        g.SetForegroundWindow(h);time.sleep(.12);must(g.GetForegroundWindow()==h,'无法切回原窗口。')
        cp.OpenClipboard()
        try:cp.EmptyClipboard();cp.SetClipboardText(value,13)
        finally:cp.CloseClipboard()
        must(g.GetForegroundWindow()==h and g.GetWindowText(h)==title,'窗口已变化。')
        for k,f in [(17,0),(86,0),(86,2),(17,2)]:api.keybd_event(k,0,f,0)
    elif op=='native':
        if a.get('enable') is True:
            key=a['key'];must(re.fullmatch('[A-PR-UW-Z]',key) and not getattr(s,'nativeOn',False),'请先关闭现有快捷键，主键请避开 Q、V。')
            ready=threading.Event()
            threading.Thread(target=native,args=(s,key,ready),daemon=True).start();ready.wait(3)
            must(getattr(s,'nativeOn',False),getattr(s,'err','启动超时。'))
        elif getattr(s,'nativeOn',False):ctypes.windll.user32.PostMessageW(s.hwnd,16,0,0)
    elif op=='verb':verb(a.get('enable') is True)
    elif op=='snip':os.startfile('ms-screenclip:')
    elif op=='open':
        import material
        p=getattr(s,'initial',None);s.initial=None;must(p,'文件选择已过期。')
        return dict(name=p.name,data=base64.b64encode(material.readlocal(p,20*2**20)).decode())
    else:raise Notice('未知的桌面操作。')
    return dict(ok=True)

