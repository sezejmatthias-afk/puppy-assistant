"""只解析用户在窗口中选定的本地文件。处理结果留在内存中。"""
import io, time, wave, zipfile

from PIL import Image, ImageOps
from core import Notice
IMG={'.jpg','.jpeg','.png','.webp','.bmp'}
VIDEO={'.mp4','.mov','.mkv','.m4v','.webm'}
AUDIO={'.mp3','.wav','.m4a','.flac','.aac','.ogg'}
def jpeg(img):
    if img.width*img.height>26000000:raise Notice('图像像素过多，请先裁小。')
    img=ImageOps.exif_transpose(img)
    img.thumbnail((1600,1600))
    if img.mode in ('RGBA','LA','P'):
        a=img.convert('RGBA');img=Image.new('RGB',a.size,'white');img.paste(a,mask=a.getchannel('A'))
    out=io.BytesIO();img.convert('RGB').save(out,format='JPEG',quality=91)
    return out.getvalue()

def page(p,n,picture):
    import pypdfium2 as pdf
    with pdf.PdfDocument(p) as doc:
        if not 1<=n<=len(doc):raise Notice(f'请输入 1 到 {len(doc)} 的 PDF 页序。')
        pg=doc[n-1]
        label=f'PDF 第 {n} / {len(doc)} 页'
        if not picture:
            txt=pg.get_textpage().get_text_bounded().strip().replace('\r','')
            if txt:return label+' · 文字',txt,None,None
        scale=1600/max(pg.get_size())
        bitmap=pg.render(scale=min(3,scale))
        return label+' · 整页图像','',jpeg(bitmap.to_pil()),None

def sheet(p,index,start):
    import openpyxl
    with zipfile.ZipFile(p) as archive:
        if sum(i.file_size for i in archive.infolist())>90*1024**2:raise Notice('工作簿解压后较大，请将目标区域复制到新表。')
    wb=openpyxl.load_workbook(p,read_only=True,data_only=True,keep_links=False)
    try:
        if not 1<=index<=len(wb.worksheets) or not 1<=start<=1048576:raise Notice('请检查工作表序号和起始行，均从 1 开始。')
        ws=wb.worksheets[index-1]
        if ws.sheet_state!='visible':raise Notice('该表为隐藏工作表，请改选可见工作表。')
        end=min(start+19,1048576)
        result=[]
        for row,values in enumerate(ws.iter_rows(min_row=start,max_row=end,min_col=1,max_col=12,values_only=True),start):
            rowtxt='   '.join(f'{chr(i+65)}{row}={v}' for i,v in enumerate(values) if v is not None)
            if rowtxt:result.append(rowtxt)
        if not result:raise Notice('选区没有已保存的单元格值。请核对工作表、行号或公式结果。')
        return f'表 {index} · {ws.title} · A{start}:L{end}','\n'.join(result),None,None
    finally:wb.close()

def clip(p,sec,sound):
    import av
    if not 0<=sec<=86400:raise Notice('时间使用 0 到 86400 的整数秒。')
    with av.open(p,options={'protocol_whitelist':'pipe','threads':'2'}) as cont:
        if not {'mp3','wav','mov','mp4','m4a','matroska','webm','flac','aac','ogg'}.intersection(cont.format.name.split(',')):
            raise Notice('请先导出为普通 MP4、M4A 或 WAV 文件。')
        tracks=cont.streams.audio if sound else cont.streams.video
        if not tracks:raise Notice('文件里没有所选的音轨或画面。')
        track=tracks[0];track.thread_count=2
        if not sound and track.width*track.height>12000000:raise Notice('请先导出较低分辨率的视频片段。')
        zero=track.start_time or 0
        if sec:cont.seek(zero+int(sec/track.time_base),stream=track,backward=True)
        start_clock=time.monotonic();data=bytearray();first=None
        if sound:res=av.AudioResampler(format='s16',layout='mono',rate=16000)
        for fr in cont.decode(track):
            if time.monotonic()-start_clock>30:raise Notice('定位超过 30 秒，请先截取需要的片段。')
            if fr.pts is None:continue
            t=float(fr.pts*fr.time_base-zero*track.time_base)
            if not sound:
                if t+0.0001>=sec:return f'视频画面 · {t:.2f} 秒','',jpeg(fr.to_image()),None
            else:
                if t+fr.samples/fr.sample_rate<=sec:continue
                if first is None:first=max(t,sec)
                for chunk in res.resample(fr):
                    skip=max(0,round((sec-t)*16000))
                    data.extend(bytes(chunk.planes[0])[skip*2:chunk.samples*2])
                if len(data)>=960000 or t>=sec+30:break
        if sound and data:
            for chunk in res.resample(None):data.extend(bytes(chunk.planes[0])[:chunk.samples*2])
            data=data[:960000];out=io.BytesIO()
            with wave.open(out,'wb') as w:
                w.setnchannels(1);w.setframerate(16000);w.setsampwidth(2);w.writeframes(data)
            return f'原声 · 约 {first:.1f} 秒起 · {len(data)/32000:.1f} 秒','',None,out.getvalue()
        raise Notice('选定时间后未找到可读内容，请检查秒数。')

def read(data,ext,n=1,row=1,sec=0,as_pic=False,audio=False):
    if len(data)>limit(ext):raise Notice('文件过大，请截取需要的部分。')
    p=io.BytesIO(data)
    if ext in IMG:
        with Image.open(p) as im:return '图片','',jpeg(im),None
    if ext=='.pdf':return page(data,n,as_pic)
    if ext=='.xlsx':return sheet(p,n,row)
    if ext in VIDEO|AUDIO:return clip(p,sec,ext in AUDIO or audio)
    if ext=='.txt':return '纯文字',data.decode('utf-8-sig'),None,None
    raise Notice('支持 PDF、XLSX、UTF-8 TXT、普通图像与音视频。')

def limit(ext):
    return (256 if ext in AUDIO|VIDEO else 80 if ext=='.pdf' else 20)*1024**2
