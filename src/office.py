from contextlib import closing
"""Read only the selected bytes. No Office automation. No external links are resolved."""
import zipfile,io,re,math,unicodedata,statistics,itertools,csv,hashlib,base64,difflib
from xml.sax.saxutils import escape
from pathlib import Path
from defusedxml.ElementTree import fromstring
from core import Notice
MIB=2**20
def must(b,msg):
    if not b:raise Notice(msg)
def safe_zip(p):
    z=zipfile.ZipFile(p);ls=z.infolist()
    must(len(ls)<=4500 and sum(x.file_size for x in ls)<90*MIB and all(x.file_size<32*MIB and not x.flag_bits&1 and not x.filename.lower().endswith(('vbaproject.bin','.exe')) for x in ls),'文件过大、加密或含宏，已跳过。')
    return z
def strings(node):
    return ''.join((n.text or '')for n in node.iter() if n.tag.endswith('}t')).strip()
def relations(z,file):
    import posixpath
    d,b=posixpath.split(file)
    root=fromstring(z.read(posixpath.join(d,'_rels',b+'.rels')))
    return {e.get('Id'):posixpath.normpath(posixpath.join(d,e.get('Target',''))).lstrip('/')for e in root if e.get('TargetMode')!='External'}
def target(e,rels):
    return rels.get(next((v for k,v in e.attrib.items() if k.endswith('}id')),''),'')
def office_rows(p):
    with safe_zip(p) as z:
        names=set(z.namelist())
        if 'word/document.xml' in names:
            for i,para in enumerate(fromstring(z.read('word/document.xml')).iterfind('.//{*}p'),1):
                txt=strings(para)
                if txt:yield f'段落 {i}',txt
        elif 'ppt/presentation.xml' in names:
            src='ppt/presentation.xml';rels=relations(z,src)
            for i,e in enumerate(fromstring(z.read(src)).iterfind('.//{*}sldId'),1):
                path=target(e,rels)
                if path.startswith('ppt/slides/'):
                    a=fromstring(z.read(path));text='\n'.join(filter(None,(strings(r)for r in a.iterfind('.//{*}p'))))
                    if text:yield f'幻灯片 {i}',text
        elif 'xl/workbook.xml' in names:
            src='xl/workbook.xml';rels=relations(z,src)
            shared=[strings(e)for e in fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in names else []
            for sheet in fromstring(z.read(src)).iterfind('.//{*}sheet'):
                if sheet.get('state','visible')!='visible':continue
                path=target(sheet,rels)
                if not path.startswith('xl/worksheets/'):continue
                for row in fromstring(z.read(path)).iterfind('.//{*}row'):
                    if row.get('hidden') in ('1','true'):continue
                    cells=[]
                    for c in row.findall('{*}c'):
                        v=c.findtext('{*}v','')
                        if c.get('t')=='s' and v.isdecimal():v=shared[int(v)]
                        elif c.get('t')=='inlineStr':v=strings(c)
                        if v:cells.append((c.get('r',''),v))
                    if cells:yield sheet.get('name','')+' · '+cells[0][0]+'–'+cells[-1][0],'\t'.join(k+'='+v for k,v in cells)
        else:raise ValueError('旧版或二进制 WPS 文件请另存为 DOCX、PPTX 或 XLSX。')


def rows(raw,ext):
    if ext=='.xlsx':
        import openpyxl
        with safe_zip(io.BytesIO(raw)):pass
        wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True,keep_links=False)
        try:
            sheet=next((s for s in wb.worksheets if s.sheet_state=='visible'),None)
            must(sheet is not None,'找不到可见表。')
            yield from sheet.iter_rows(max_row=min(sheet.max_row or 2001,2001),max_col=min(sheet.max_column or 32,32),values_only=True)
        finally:wb.close()
    else:
        must(ext in ('.csv','.tsv'),'请选择 XLSX、CSV 或 TSV。')
        for line in itertools.islice(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter=',' if ext=='.csv' else '\t'),2001):yield line[:32]
def stats(raw,ext):
    data=list(rows(raw,ext));must(len(data)>1,'首行为列名，后面需有数据。')
    out=['列名\t数值个数\t合计\t均值\t中位数\t最小值\t最大值\t空白\t非数值']
    for i,name in enumerate(data[0]):
        vals=[];empty=other=0
        for r in data[1:]:
            v=r[i] if i<len(r) else None
            if v is None or str(v).strip()=='':empty+=1;continue
            try:
                if isinstance(v,bool):raise ValueError
                x=float(v)
                if not math.isfinite(x):raise ValueError
                vals.append(x)
            except (ValueError,TypeError):other+=1
        if vals:out.append('\t'.join([str(name or '列'+str(i+1)),str(len(vals)),*[format(f(vals),'.12g') for f in (math.fsum,statistics.mean,statistics.median,min,max)],str(empty),str(other)]))
    must(len(out)>1,'未找到数值列。公式按保存值读取。')
    return '\n'.join(out)
def readparts(raw,ext):
    if ext in ('.docx','.pptx','.xlsx'):yield from office_rows(io.BytesIO(raw))
    elif ext=='.pdf':
        import pypdfium2 as pdf
        with pdf.PdfDocument(raw) as book:
            for i in range(min(len(book),60)):
                with closing(book[i]) as p,closing(p.get_textpage()) as t:yield '第 '+str(i+1)+' 页',t.get_text_bounded()[:30000]
    elif ext in ('.txt','.md','.csv','.tsv'):
        for i,line in enumerate(raw.decode('utf-8-sig').splitlines(),1):yield '行 '+str(i),line
    else:raise Notice('请选择支持的办公文档。')
def process(raw,ext,op,needle):
    must(0<len(raw)<=20*MIB and len(needle)<=60,'单份文件限 20 MiB，关键词限 60 字。')
    key=hashlib.sha256(raw).hexdigest()[:16]
    if op=='stats':return dict(text=stats(raw,ext),key=key)
    parts=[];total=0
    for i,(p,x) in enumerate(readparts(raw,ext)):
        if i>=3000 or total>=60000:parts.append('【达到读取范围上限】');break
        if not x.strip():continue
        if op=='diff':v=x.strip()
        else:
            j=x.casefold().find(needle.casefold())
            if j<0:continue
            v='〔'+p+'〕 '+x[max(0,j-140):j+440].strip()
        parts.append(v[:3500]);total+=len(parts[-1])
    return dict(text='\n'.join(parts)[:60000],key=key)
def compare(a,b):
    must(bool(a and b),'请选两份有正文的文件。扫描件可按图读。')
    dif=difflib.unified_diff(a[:60000].splitlines()[:2000],b[:60000].splitlines()[:2000],fromfile='第一份',tofile='第二份',lineterm='',n=1)
    return '\n'.join(itertools.islice(dif,200))[:24000] or '所读范围内的文字相同。'
def chunks(s,n):
    buf='';size=0
    for ch in s:
        weight=2 if unicodedata.east_asian_width(ch)in 'FWA' else 1
        if size+weight>n:yield buf;size=0;buf=''
        buf+=ch;size+=weight
    if buf:yield buf


def export(fmt,text):
    text=re.sub('[\x00-\x08\x0b\x0c\x0e-\x1f]','',text).strip()
    must(0<len(text)<=40000 and len(text.splitlines())<=3000,'请保留 1 到 40000 字、3000 行以内。')
    data=io.BytesIO()
    if fmt=='docx':
        from zipfile import ZipFile,ZIP_DEFLATED
        with ZipFile(Path(__file__).with_name('Letter.docx')) as src,ZipFile(data,'w',ZIP_DEFLATED) as z:
            for k in src.namelist():
                v=src.read(k)
                if k=='word/document.xml':
                    d=v.decode()
                    pars=re.findall(r'<w:p>.*?</w:p>',d,re.S)
                    body=[]
                    for i,line in enumerate(text.splitlines()):
                        j=0 if i==0 and len(line)<80 else 1 if line.startswith('#') or re.match(r'^[一二三四五六七八九十]+、',line) else 2
                        body.append(pars[j].replace(['DOGTITLE','DOGHEAD','DOGBODY'][j],escape(line.lstrip('#').lstrip())))
                    v=d.replace(''.join(pars),''.join(body)).encode()
                z.writestr(k,v)
    elif fmt=='xlsx':
        from openpyxl import Workbook
        from openpyxl.styles import Font,PatternFill,Alignment
        from openpyxl.utils import get_column_letter
        b=Workbook();s=b.active;s.title='内容核对';s.freeze_panes='A2'
        for row,line in enumerate(text.splitlines(),1):
            values=line.split('\t');must(len(values)<=100,'列过多，请拆分。')
            for i,v in enumerate(values,1):
                must(len(v)<=32767,'单元格内容过长，请拆分。')
                c=s.cell(row,i,v);c.data_type='s';c.alignment=Alignment(vertical='center',wrap_text=True)
                if row==1:c.font=Font(name='微软雅黑',bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='185D51')
                k=get_column_letter(i);s.column_dimensions[k].width=min(55,max(s.column_dimensions[k].width,2*len(v)+3))
        s.auto_filter.ref=s.dimensions;b.save(data)

    elif fmt=='pptx':
        parts=re.split(r'(?m)^\s*---\s*$',text);pages=[]
        for part in parts:
            lines=[z.strip().lstrip('#').strip()for z in part.strip().splitlines() if z.strip()]
            if not lines:continue
            head=list(chunks(lines[0],46));body=head[1:]+list(itertools.chain.from_iterable(chunks(z,62) for z in lines[1:]))
            for a in range(0,max(1,len(body)),6):pages.append((head[0],body[a:a+6]))
        must(0<len(pages)<=40,'请将内容控制在 40 页内。')
        with zipfile.ZipFile(Path(__file__).with_name('Slides.pptx')) as src,zipfile.ZipFile(data,'w',zipfile.ZIP_DEFLATED) as z:
            for k in src.namelist():
                v=src.read(k)
                if k=='ppt/slides/slide1.xml':
                    for i,(title,body) in enumerate(pages,1):
                        vals={'DOGTITLE':title,'01 / 01':f'{i:02d} / {len(pages):02d}'}
                        for j in range(6):
                            vals['DOGROW'+str(j)]=body[j] if j<len(body) else ''
                            vals[f'{j+1:02d}']=f'{j+1:02d}' if j<len(body) else ''
                        out=re.sub(r'<a:t>([^<]*)</a:t>',lambda m:'<a:t>'+escape(vals.get(m[1],m[1]))+'</a:t>',v.decode())
                        z.writestr(f'ppt/slides/slide{i}.xml',out)
                    continue
                if k=='ppt/slides/_rels/slide1.xml.rels':
                    for i in range(1,len(pages)+1):z.writestr(f'ppt/slides/_rels/slide{i}.xml.rels',v)
                    continue
                if k=='ppt/presentation.xml':
                    v=re.sub(r'<p:sldIdLst>.*?</p:sldIdLst>','<p:sldIdLst>'+''.join(f'<p:sldId id="{260+i}" r:id="rDog{i}"/>' for i in range(1,len(pages)+1))+'</p:sldIdLst>',v.decode(),flags=re.S).encode()
                if k=='ppt/_rels/presentation.xml.rels':
                    v=re.sub(r'<Relationship [^>]*Target="slides/slide1.xml"[^>]*/>',''.join(f'<Relationship Id="rDog{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>' for i in range(1,len(pages)+1)),v.decode()).encode()
                if k=='[Content_Types].xml':
                    v=v.decode().replace('</Types>',''.join(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>' for i in range(2,len(pages)+1))+'</Types>').encode()
                z.writestr(k,v)
    else:raise Notice('请选择可导出的格式。')
    return base64.b64encode(data.getvalue()).decode()
