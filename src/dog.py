"""One Windows entry point. MCP runs with stdio, interactive use launches a private local window."""
import sys,os,ctypes
from pathlib import Path
def pipes():
    if sys.stdin is not None and sys.stdout is not None:return
    import msvcrt
    for fd,name,mode in ((-10,'stdin','rb'),(-11,'stdout','wb')):
        get=ctypes.windll.kernel32.GetStdHandle;get.restype=ctypes.c_void_p
        h=get(fd)
        if not h or h==ctypes.c_void_p(-1).value:raise SystemExit(2)
        code=msvcrt.open_osfhandle(h,os.O_BINARY|(os.O_RDONLY if fd==-10 else os.O_WRONLY))
        setattr(sys,name,open(code,mode[0],encoding='utf8',errors='replace'))
def main():
    argv=sys.argv[1:]
    if argv==['--worker'] or len(argv)==2 and argv[0]=='--mcp':
        pipes()
        import bridge
        if argv==['--worker']:bridge.worker()
        elif argv[1] in bridge.CLIENTS:bridge.main(argv[1])
        else:raise SystemExit(2)
    elif argv==['--check']:
        pipes()
        import json,files,services,core,asr,office,localapp,library,focus,bridge,base64,tkinter
        root=Path(__file__).parent
        def read(n,**kw):return files.read((root/'Samples'/n).read_bytes(),Path(n).suffix.lower(),**kw)
        assert '六月' in read('Brief.pdf')[1] and read('Clip.mp4',audio=True)[3][:4]==b'RIFF'
        assert 'C3=300' in read('Numbers.xlsx')[1] and read('Note.wav')[3][:4]==b'RIFF'
        assert focus.highlights((root/'Samples'/'Clip.mp4').read_bytes())[2][:2]==b'\xff\xd8'
        assert read('Chart.png')[2][:2]==b'\xff\xd8'
        for ext in ('pptx','docx','xlsx'):
            assert '会议' in office.process(base64.b64decode(office.export(ext,'顶部\n周五会议')) ,'.'+ext,'lookup','会议')['text']
        for item in ('ui.html','ui.css','ui.js','mark.svg'):
            assert (root/item).is_file()
        import sherpa_onnx,win32gui,win32api,win32pdh,win32clipboard,pypdf,workshop,longjob,journal
        assert sherpa_onnx.OfflineSpeakerDiarizationConfig
        from io import BytesIO
        from openpyxl import load_workbook
        data,s=workshop.sheets((root/'Samples'/'Numbers.xlsx').read_bytes(),'.xlsx',dict(chart='bar'))
        assert '540' in s and load_workbook(BytesIO(data)).active._charts
        assert '540' in workshop.process([('a.xlsx',(root/'Samples'/'Numbers.xlsx').read_bytes())],dict(op='formula',addr='C2:C3',func='SUM'))['text']
        assert '六月' in workshop.collect([('a.pdf',(root/'Samples'/'Brief.pdf').read_bytes())],{})
        assert workshop.pdfs([('a.pdf',(root/'Samples'/'Brief.pdf').read_bytes())],{},'rotate')[0][:4]==b'%PDF'
        assert longjob.denoise((root/'Samples'/'Note.wav').read_bytes())[:4]==b'RIFF'
        assert journal.dec(journal.enc({'hello':'中文'}))['hello']=='中文'
        import engine5,hub5
        assert engine5.test_binary() and len(hub5.TASKS)==14
        print('OK FILES OFFICE UI '+str(len(bridge.TOOLS)))
    elif len(argv)==2 and argv[0]=="--open":
        import localapp
        localapp.main(Path(argv[1]))
    elif argv:
        raise SystemExit(2)
    else:
        try:
            import localapp
            localapp.main()
        except Exception:
            ctypes.windll.user32.MessageBoxW(None,'启动失败。请确认可以打开浏览器，并检查电脑的本地回环连接。','小狗助手',16)
            raise SystemExit(1)
if __name__=='__main__':
    try:main()
    except Exception:
        if sys.argv[1:]==['--check'] and sys.stdout is not None:
            import traceback
            traceback.print_exc(file=sys.stdout)
        raise SystemExit(3)
