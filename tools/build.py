"""Build the Windows x64 client using the checked runtime and explicit sample files."""
from pathlib import Path
import subprocess
import sys

from setup_runtime import ROOT, ENGINE, MANIFEST, check

if sys.platform != 'win32' or sys.version_info[:2] != (3, 12):
    raise SystemExit('Build with Windows x64 Python 3.12.')
if not check():
    raise SystemExit('Run python tools/setup_runtime.py first.')
src = ROOT / 'src'
o = ROOT / 'build'
o.mkdir(exist_ok=True)
cmd=[sys.executable,'-B','-m','PyInstaller','--name','小狗助手','--onefile','--noconfirm','--windowed','--disable-windowed-traceback','--log-level','WARN','--noupx','--workpath',str(o/'work'),'--specpath',str(o),'--distpath',str(ROOT / 'dist'),'--icon',str(src/'dog.ico')]
cmd += ['--hidden-import', 'win32job', '--hidden-import', 'PIL.ImageTk']
for name in MANIFEST['files']:
    cmd += ['--add-data', str(ENGINE / name) + ';engine']
for name in ('Brief.pdf', 'Chart.png', 'Clip.mp4', 'Example.docx', 'Example.pptx', 'Note.wav', 'Numbers.xlsx'):
    cmd += ['--add-data', str(src / 'Samples' / name) + ';Samples']
for name in ('ui.css', 'ui.js', 'ui.html', 'mark.svg', 'dog.ico', 'Letter.docx', 'Slides.pptx'):
    cmd += ['--add-data', str(src / name) + ';.']
cmd += ['--add-data', str(ROOT / 'LICENSE') + ';.']
for x in ('scipy','onnxruntime','PySide2','PyQt6','numexpr','torchvision','tkinter.test','numpy.testing','soundfile','sounddevice','pandas','matplotlib','sklearn','IPython','pytest','notebook','jupyter','torch','cv2','pydantic','lxml','numba','sphinx','pymupdf','PIL.ImageQt','PIL.ImageShow','setuptools','pyarrow','imageio','cryptography','PIL.ImageGrab','PyQt5','PySide6'):
    cmd+=['--exclude-module',x]
cmd+=['--collect-all','av','--collect-all','sherpa_onnx','--hidden-import','pypdf','--hidden-import','openpyxl.chart','--hidden-import','win32pdh','--collect-all','pypdfium2_raw','--hidden-import','defusedxml.ElementTree','--hidden-import','openpyxl','--hidden-import','PIL.JpegImagePlugin','--hidden-import','PIL.WebPImagePlugin',str(src/'dog.py')]
subprocess.run(cmd, cwd=src, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS, check=True)
print(ROOT / 'dist' / '小狗助手.exe')
