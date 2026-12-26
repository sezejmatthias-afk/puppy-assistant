"""Local, bounded evidence selection. Never call the network or write the selected file."""
import io, time, zipfile
from collections import deque
from PIL import Image, ImageChops, ImageDraw, ImageStat
from core import Notice
import files

def locate(raw,ext,query):
    words=query.casefold().split()
    if not words or len(words)>6 or len(query)>60:raise Notice('请用一至六个短关键词定位内容。')
    def fits(s):return all(w in s.casefold() for w in words)
    if ext=='.pdf':
        import pypdfium2 as pdf
        with pdf.PdfDocument(raw) as doc:
            bound=min(12,len(doc))
            for i in range(bound):
                p=doc[i]
                tx=p.get_textpage()
                try:text=tx.get_text_bounded().strip().replace('\r','')
                finally:
                    tx.close()
                    p.close()
                if not fits(text):continue
                start=0
                if len(text)>3990:
                    pos=text.casefold().find(words[0])
                    start=max(0,min(len(text)-3990,pos-1400))
                frag=text[start:start+3990]
                if not fits(frag):raise Notice('命中内容相距较远，请缩小问题范围。')
                return f'PDF 第 {i+1} / {len(doc)} 页 · 首个匹配页 · 已检索至第 {i+1} 页'+(' · 节选' if len(text)>3990 else ''),frag,None,None
        raise Notice(f'前 {bound} 页没有找到匹配文字。扫描件可指定页按图读取。')
    if ext!='.xlsx':raise Notice('自动定位仅接受有文字的 PDF 和 XLSX。')
    import openpyxl
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if sum(v.file_size for v in z.infolist())>90*1024**2:raise Notice('工作簿解压后过大。')
    wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True,keep_links=False)
    try:
        for i,ws in enumerate([s for s in wb.worksheets if s.sheet_state=='visible'][:3],1):
            first=[];before=deque(maxlen=2)
            for r,values in enumerate(ws.iter_rows(min_row=1,max_row=200,min_col=1,max_col=12,values_only=True),1):
                txt='   '.join(f'{chr(65+c)}{r}={v}' for c,v in enumerate(values) if v is not None)
                if not txt:continue
                if fits(' '.join(str(v) for v in values if v is not None)):
                    result='\n'.join(dict.fromkeys([*first,*before,txt]))
                    if len(result)>4000:raise Notice('匹配行过长，请缩小表格范围。')
                    return f'{ws.title} · A 至 L 列 · 第 {r} 行首次匹配（附表头及上文）',result,None,None
                if len(first)<2:first.append(txt)
                before.append(txt)
        raise Notice('前三张可见表的前 200 行 A 至 L 列未找到匹配项，请换用表内原词。')
    finally:wb.close()

def distance(a,b):
    return sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3

def montage(picks,coverage):
    n=len(picks)
    w,h=(1240,730) if n==1 else (750,446)
    cols=1 if n==1 else 2
    sheet=Image.new('RGB',(cols*w,((n+cols-1)//cols)*h),'#fffefa')
    dr=ImageDraw.Draw(sheet);times=[]
    for i,(score,sec,thumb,view) in enumerate(picks):
        x,y=(i%cols)*w,(i//cols)*h
        view.thumbnail((w-8,h-38))
        sheet.paste(view,(x+(w-view.width)//2,y+33+(h-35-view.height)//2))
        tag=f'{i+1}   {sec:.2f} s'
        dr.rectangle((x+1,y+1,x+w-2,y+32),fill='#08574e')
        dr.text((x+12,y+5),tag,fill='white',font_size=20)
        times.append(f'{sec:.2f} 秒')
    return f'视频画面 · {coverage} · {n} 幅（{"、".join(times)}）', '',files.jpeg(sheet),None

def highlights(raw,start=0,seconds=120):
    if seconds not in (30,120):raise Notice("请选择 30 秒或 120 秒。")
    import av
    if (isinstance(raw,bytes) and len(raw)>256*1024**2) or not 0<=start<=86400:raise Notice('视频过大或起点无效。')
    with av.open(io.BytesIO(raw) if isinstance(raw,bytes) else raw,options={'protocol_whitelist':'pipe','threads':'2'}) as cont:
        if not set(cont.format.name.split(','))&{'mov','mp4','matroska','webm'}:raise Notice('请使用 MP4、MOV 或 WebM 视频。')
        if not cont.streams.video:raise Notice('文件中没有视频画面。')
        tr=cont.streams.video[0];tr.thread_count=2
        if tr.width*tr.height>12000000:raise Notice('视频分辨率过大。')
        zero=tr.start_time or 0
        if start:cont.seek(zero+int(start/tr.time_base),stream=tr,backward=True)
        since=time.monotonic();samples=[];interval=start;last=None;reason='到片尾';last_t=start
        for k,frame in enumerate(cont.decode(tr)):
            if k>=4800 or time.monotonic()-since>20:reason='到解码上限';break
            if frame.pts is None:continue
            t=float(frame.pts*frame.time_base-zero*tr.time_base)
            if t>=start+seconds:reason=f'到 {seconds} 秒上限';break
            if t+0.0001<interval:continue
            last_t=t;interval=int(t+.0001)+1
            if frame.width*frame.height>12000000:raise Notice('画面过大。')
            thumb=frame.reformat(width=96,height=54,format='rgb24').to_image()
            change=distance(thumb,last) if last is not None else 1e6
            if samples and (change<4 or min(distance(thumb,p[2]) for p in samples)<4):continue
            pic=frame.to_image();pic.thumbnail((1300,820))
            samples.append((change,t,thumb,pic));last=thumb
            samples=sorted(samples,key=lambda a:a[0],reverse=True)[:4]
        if not samples:raise Notice('未读到画面，无法讲解。')
        return montage(sorted(samples,key=lambda a:a[1]),f'从 {start} 秒采样至 {last_t:.2f} 秒，{reason}')
