"""One-shot selection, preview and approval. No listener, no transcript, no stored passwords."""
import sys, os, io, ctypes, contextlib, stat, threading, queue, time
from pathlib import Path
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
import tkinter as tk
from tkinter import messagebox as mb, filedialog as fd, simpledialog as sd, ttk
from tkinter.scrolledtext import ScrolledText
import core,library
from core import Notice
TEAL='#006c61'; BG='#fffefa'; INK='#163b35'
def label(box,s,big=False):
    w=tk.Label(box,text=s,anchor='w',justify='left',bg=BG,fg=TEAL if big else INK,wraplength=557,font=('Microsoft YaHei UI',14 if big else 10,'bold' if big else 'normal'))
    w.pack(fill='x',pady=(5,6))
    return w
def button(box,s,fn,primary=False):
    w=tk.Button(box,text=s,command=fn,bg=TEAL if primary else '#e6f3ee',fg='#ffffff' if primary else INK,relief='flat',pady=7,padx=12,cursor='hand2',font=('Microsoft YaHei UI',10))
    w.pack(side='left',padx=(0,8),pady=(6,0))
    return w
def row(box):
    w=tk.Frame(box,bg=BG);w.pack(fill='x',pady=4)
    return w
def panel(w,title):
    w.title(title);w.configure(bg=BG)
    box=tk.Frame(w,bg=BG,padx=22,pady=16);box.pack(fill='both',expand=True)
    return box
def show(w):
    w.update_idletasks()
    x=max(0,(w.winfo_screenwidth()-w.winfo_reqwidth())//2)
    y=max(0,(w.winfo_screenheight()-w.winfo_reqheight())//2-10)
    w.geometry(f'+{x}+{y}');w.deiconify();w.lift()
    w.attributes('-topmost',True);w.after(400,lambda:w.attributes('-topmost',False))
def dialog(root,title,draw):
    top=tk.Toplevel(root);top.withdraw()
    box=panel(top,title);result=[]
    def done(value=None):
        result.append(value);top.destroy()
    draw(box,done,top)
    top.bind('<Escape>',lambda _:done())
    top.protocol('WM_DELETE_WINDOW',done)
    show(top);top.grab_set();root.wait_window(top)
    if not result or result[0] is None:raise Notice('已取消。')
    return result[0]
def choose(root,title,opts,help='请选择一项。',sample=None):
    if not opts:raise Notice('没有匹配结果。需要资料时先在 小狗助手 中建立项目并导入文字。')
    def draw(b,done,top):
        label(b,title,True);label(b,help)
        values=[txt for _,txt in opts]
        select=tk.Listbox(b,height=min(8,max(3,len(opts))),width=64,exportselection=False,relief='solid',borderwidth=1,font=('Microsoft YaHei UI',10))
        select.pack(fill='x',pady=5)
        for v in values:select.insert('end',v)
        if sample:
            detail=label(b,'点选后查看内容。')
            def change(_):
                if select.curselection():detail.config(text=sample(opts[select.curselection()[0]][0])[:190])
            select.bind('<<ListboxSelect>>',change)
        def go():
            if select.curselection():done(opts[select.curselection()[0]][0])
        r=row(b);button(r,'取消',done);button(r,'使用选中项',go,True)
    return dialog(root,title,draw)
def review(root,title,value,action,description,editable=False):
    def draw(b,done,top):
        label(b,title,True);label(b,description)
        field=ScrolledText(b,width=64,height=11,wrap='word',font=('Microsoft YaHei UI',10),relief='solid',bd=1,padx=9,pady=7)
        field.pack(fill='both',expand=True,pady=6)
        field.insert('1.0',value)
        if not editable:field.configure(state='disabled')
        r=row(b);button(r,'取消',done);button(r,action,lambda:done(field.get('1.0','end-1c').strip() if editable else value),True)
    return dialog(root,title,draw)
def ask(root,title,text):
    def draw(b,done,top):
        label(b,title,True);label(b,text)
        r=row(b);button(r,'取消',done);button(r,'是，继续',lambda:done(True),True)
    if dialog(root,title,draw) is not True:raise Notice('已取消，本次未获批准。')
def limited():
    if core.resource()<6 or core.load()>=80:raise Notice('电脑当前较忙，请在空闲时再处理。')
def readlocal(p,maximum):
    p=Path(p)
    if not p.is_absolute() or len(p.drive)!=2 or ':' in str(p)[2:]:raise Notice('请选择个人电脑上已保存的普通文件。')
    for part in [p,*p.parents]:
        if part.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:raise Notice('请先将文件保存在本地普通目录，不读取链接和云占位文件。')
    if ctypes.windll.kernel32.GetDriveTypeW(p.anchor)!=3 or not p.is_file():raise Notice('请先将文件放在本机固定磁盘。')
    if not 0<p.stat().st_size<=maximum:raise Notice('文件为空或超过大小限制，请先截取需要的部分。')
    with p.open('rb') as f:raw=f.read(maximum+1)
    if not 0<len(raw)<=maximum:raise Notice('文件大小发生了变化。')
    return raw
def cut(raw,ext,a):
    import files
    import focus
    mode=a.get('mode')
    if 'find' in a:return focus.locate(raw,ext,a['find'])
    if mode=='highlights':
        if ext not in files.VIDEO:raise Notice('只接受本人选择的视频。')
        return focus.highlights(raw,a.get('second',0))
    if mode=='audio':
        if ext not in files.AUDIO|files.VIDEO:raise Notice('请选择录音或带音轨的视频。')
    elif mode=='frame':
        if ext not in files.VIDEO:raise Notice('请选择视频。')
    elif ext not in files.IMG|{'.pdf','.txt','.xlsx'}:raise Notice('请选择 PDF、XLSX、TXT 或图片。')
    return files.read(raw,ext,n=a.get('page',1),row=a.get('row',1),sec=a.get('second',0),as_pic=a.get('picture',False),audio=mode=='audio')
def pick(root,types,title):
    fn=fd.askopenfilename(parent=root,title=title,filetypes=[('可选择的文件',types)])
    if not fn:raise Notice('已取消选择，未读取文件。')
    return Path(fn)
def extract(root,a,client=''):
    import files
    types=files.VIDEO|files.AUDIO if a.get('mode')=='audio' else files.VIDEO if a.get('mode') in ('frame','highlights') else {'.pdf','.xlsx'} if 'find' in a else files.IMG|{'.pdf','.xlsx','.txt'}
    if not client and a.get('manual_ext'):types={a['manual_ext']}
    p=pick(root,' '.join('*'+e for e in sorted(types)),(client+' · ' if client else '')+'仅打开本人选择的一个文件')
    ext=p.suffix.lower()
    if ext not in types:raise Notice('请选择与本次操作对应的文件类型。')
    with core.gate():
        limited()
        raw=readlocal(p,files.limit(ext))
        if len(raw)>256*1024**2:raise Notice('请使用较短的片段。')
        info,text,img,wav=cut(raw,ext,a)
        del raw
    if not (text.strip() or img or wav):raise Notice('未读到内容，请检查文件。')
    title=info+'（'+p.name+'）'
    if a.get('mode')=='highlights':
        overview(root,info,img)
    if wav:
        out,model=waiting(root,lambda:agent_call('',wav=wav))
        return title,info+' · '+model+'\n'+out,None
    if img and not client:return title,'',img
    job=a.get('task','').strip()
    note='（仅取开头 4000 字）' if len(text)>4000 else ''
    text=text[:4000]
    if img or job:
        q=job or '按图抄录文字、数据和单位。不确定处注明。'
        if a.get('mode')=='highlights':
            q='按图中实际存在的编号和秒数逐幅讲解，保留图例和单位，只说画面可见事实。没有音频，不能捏造原话或补全未展示的时间段。'+job
        out,model=waiting(root,lambda:agent_call(q,material=text,image=img))
        return title,info+note+' · '+model+'\n'+out,None
    return title,info+note+'\n'+text,None
def agent_call(q,**kw):
    with core.session(agent=True,task='agent'):return core.run(q,**kw)
def waiting(root,fn):
    q=queue.Queue()
    def go():
        try:q.put((True,fn()))
        except Exception as e:q.put((False,e))
    w=tk.Toplevel(root);b=panel(w,'小狗助手 · Agent')
    label(b,'正在按任务设置处理',True);label(b,'首次加载模型或连续转写多段时请稍等。请保留窗口。')
    w.protocol('WM_DELETE_WINDOW',lambda:None)
    show(w);w.grab_set()
    threading.Thread(target=go,daemon=True).start()
    def check():
        if q.empty():w.after(160,check)
        else:w.destroy()
    w.after(160,check);root.wait_window(w)
    ok,r=q.get_nowait()
    if not ok:raise r
    return r
def act(verb,s=None,**kw):
    a={'action':verb,**kw}
    if s:a.update(pid=s['pid'],rev=s['rev'])
    return library.actions(a)
def project(root,caption):
    items=act('projects')['projects']
    if not items:raise Notice('先点“新建项目”，取名后再选择项目。')
    pid=choose(root,caption,[(d['id'],d['title']) for d in items],'仅本次操作使用。选择与当前任务相符的项目，其他项目不会参与。')
    return act('open',pid=pid)
def ref_result(s,h):
    return library.context(dict(pid=s['pid'],rev=s['rev'],ref={'doc':h['doc'],'i':h['i']}))[1]
def find(root,s,key):
    limited()
    hits=act('search',s,q=key)['hits']
    if not hits:raise Notice('当前项目没有匹配段落。先核对资料清单，再试原文里的短词。')
    hit=choose(root,'选择一段原文',[(h,h['name']+'  ·  '+h['info']+'  ·  '+h['date']) for h in hits],
        '当前项目　'+s['title']+'　　只选本次需要的一段。',lambda h:h['text'])
    return hit,ref_result(s,hit)
def check_current(s):
    return library.context(dict(pid=s['pid'],rev=s['rev']))[0]
def save_note(root,s,new,append=False,client=''):
    if append:
        if not new.strip() or new.strip() in s['text'].splitlines():raise Notice('内容为空或已存在，没有重复追加。')
        new=(s['text']+'\n'+new.strip()).strip()
    if len(new)>600 and append:raise Notice('追加后超过 600 字，请本人在 小狗助手 整理。')
    val=review(root,('追加约定' if append else '编辑约定')+'  ·  '+s['title'],new,'确认保存',
        ('千问已归纳。下方是追加后的完整记忆，确认后才会保存。' if append and client=='千问 4B' else '来源　'+client+'。下方为追加后的完整记忆，仅向客户端返回保存状态。' if append else '只保存该项目，限 600 字。保存将更新此项目原记忆。不要写入口令或密钥。'),not append)
    if not 1<=len(val)<=600:raise Notice('约定限 1 到 600 字。')
    ask(root,'确认项目','确认保存到「'+s['title']+'」？')
    act('remember',s,text=val,approved=True)
def authorize(root,client,title,value):
    return review(root,client+'  ·  核对后再发送',value,'仅本次返回给 '+client,
        '下方文字将进入客户端，可能交给联网模型。保密资料请取消。来源仅在本机提示　'+title[:170])
def overview(root,info,img):
    from PIL import Image, ImageTk
    def draw(b,done,top):
        label(b,'自动挑选的关键画面',True);label(b,info)
        pic=Image.open(io.BytesIO(img));pic.thumbnail((544,340))
        photo=ImageTk.PhotoImage(pic,master=top)
        lab=tk.Label(b,image=photo);lab.image=photo;lab.pack()
        label(b,'按画面变化选择，可能漏掉短暂内容。下方按钮将把画面交给指定的视觉模型。')
        r=row(b);button(r,'取消',done);button(r,'讲解画面',lambda:done(True),True)
    dialog(root,'视频讲解',draw)

def consent(root,name,a,client):
    labelmap={'x7_office':'办公文件查找与统计','x7_document':'读文档或图片','x7_media':{'audio':'转写录音或视频原声','frame':'解释指定时刻','highlights':'自动挑选画面并讲解'}.get(a.get('mode')),'x7_project_search':'查找项目原文','x7_memory_read':'查看已确认的约定','x7_memory_propose':'预览一条记忆建议'}
    if name=='x7_office':
        desc='统计所有可见工作表，含隐藏行列，读取公式保存值。' if a['mode']=='summary' else '仅查找关键词　'+a['query']
    elif name=='x7_document':
        desc=('自动查找　'+a['find']+'　·　只取首次匹配的页面或行及必要上文') if 'find' in a else f"第 {a.get('page',1)} 页或表，从第 {a.get('row',1)} 行开始。PDF 按图读取　{'是' if a.get('picture') else '否'}"
    elif name=='x7_media':
        desc=f"从 {a.get('second',0)} 秒开始　·　"+{'audio':'最多转写 30 秒，不识别说话人','frame':'读取这一时刻附近的一幅画面','highlights':'最多查看 120 秒，按变化选取 1 到 4 幅画面，不取声音'}[a['mode']]
    elif name=='x7_project_search':desc='关键词　'+a['query']
    elif name=='x7_memory_propose':desc='建议　'+a['note']
    else:desc='只查看本人选择的一个项目。'
    if a.get('task'):desc+='\n要求　'+a['task']
    def draw(b,done,top):
        label(b,client+'  ·  '+labelmap[name],True)
        if len(desc)<140:label(b,desc)
        else:
            field=ScrolledText(b,width=64,height=6,wrap='word',font=('Microsoft YaHei UI',10))
            field.pack(fill='x');field.insert('1.0',desc);field.configure(state='disabled')
        label(b,'只响应自己发起的任务。选中后先在本机预览。取消不会交出新的材料。')
        r=row(b);button(r,'取消',done);button(r,'选择文件' if name in ('x7_media','x7_document','x7_office') else '选择项目',lambda:done(True),True)
    dialog(root,'本人决定是否继续',draw)

def request(root,name,a,client):
    consent(root,name,a,client)
    if name=='x7_office':
        import office,workshop
        summary=a['mode']=='summary'
        ext={'.xlsx','.csv','.tsv'} if summary else {'.docx','.pptx','.xlsx','.csv','.pdf','.txt','.md','.tsv'}
        f=pick(root,' '.join('*'+e for e in sorted(ext)),client+' · 选择一份资料')
        if f.suffix.lower() not in ext:raise Notice('文件类型不在本次范围。')
        with core.gate():
            limited();raw=readlocal(f,20*2**20)
            text=workshop.sheets(raw,f.suffix.lower(),{})[1] if summary else office.process(raw,f.suffix.lower(),'lookup',a['query'])['text']
        return authorize(root,client,f.name,text[:3600] or '所读范围没有匹配文字。')
    if name in ('x7_document','x7_media'):
        title,value,_=extract(root,a,client)
        return authorize(root,client,title,value)
    s=project(root,client+'  ·  选择一个项目')
    if name=='x7_memory_propose':
        save_note(root,s,a['note'],True,client)
        return '本人已确认追加。未返回项目名称或记忆内容。'
    if name=='x7_project_search':hit,value=find(root,s,a['query'])
    elif name=='x7_memory_read':
        value=s['text']
        if not value:raise Notice('没有可用的已确认约定。')
    else:raise Notice('未开放此操作。')
    reply=authorize(root,client,s['title'],value)
    check_current(s)
    return reply
@contextlib.contextmanager
def interactive():
    import msvcrt
    core.ROOT.mkdir(parents=True,exist_ok=True)
    with (core.ROOT/'review.lock').open('a+b') as f:
        f.seek(0)
        try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:raise Notice('另一项本机确认仍在进行，请先完成。')
        try:yield
        finally:
            f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
def approve(name,a,client):
    with interactive():
        root=tk.Tk();root.withdraw()
        try:
            try:return request(root,name,a,client)
            except Notice as e:
                if not str(e).startswith('已取消'):mb.showinfo('本机提示',str(e),parent=root)
                raise Notice('未交付内容，本人取消或未取得可用材料。请勿自行重试。')
        finally:root.destroy()
def copy(root,s):
    root.clipboard_clear();root.clipboard_append(s);root.update_idletasks()
