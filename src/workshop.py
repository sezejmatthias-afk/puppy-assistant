from contextlib import closing
"""Office outputs are new, in-memory files. Never launch applications or overwrite the source."""
from pathlib import Path
from office import must,safe_zip
from core import Notice
from defusedxml.ElementTree import fromstring
from xml.sax.saxutils import escape
import re,zipfile,io,base64,math,statistics,csv,collections,difflib,json,itertools,hashlib,unicodedata
import office,core
def safe(v):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',v).strip(' .')[:85] or '新文件'
def archive(items):
    o=io.BytesIO()
    with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for i,(name,data) in enumerate(items,1):
            must(o.tell()<70*2**20 and i<=120,'请拆成更小的批次。')
            z.writestr(f'{i:02d}-'+safe(Path(name).stem)+Path(name).suffix,data)
    return o.getvalue()
def edit(raw,ext,a):
    import xml.etree.ElementTree as ET
    old=a.get('old','');new=a.get('new','');page=int(a.get('page') or 0);style=bool(a.get('style')) and ext=='.docx'
    must(ext in ('.docx','.pptx') and (style or old or a.get('template')),'请填写要替换的原文或启用 Word 排版。')
    must(max(len(old),len(new))<=3000 and not re.search('[\x00-\x08\x0b\x0c\x0e-\x1f]',new),'替换内容有误。')
    o=io.BytesIO();changes=[];n=0
    with safe_zip(io.BytesIO(raw)) as src,zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED) as z:
        slides=[]
        if ext=='.pptx':
            p='ppt/presentation.xml';rels=office.relations(src,p)
            slides=[office.target(x,rels) for x in fromstring(src.read(p)).iterfind('.//{*}sldId')]
            must(not page or 1<=page<=len(slides),'请检查要修改的页码。')
        template=[x.split('\t',1) for x in new.splitlines() if '\t' in x] if a.get('template') else []
        if a.get('template'):must(template and len(template)<=60 and all(x and len(x)<120 for x,y in template),'请每行填写一对“占位文字、替换值”，用制表符分隔。')
        for k in src.namelist():
            must(not k.startswith(('/','\\')) and '..' not in Path(k).parts and ':' not in k and 'embeddings/' not in k and '/activeX/' not in k,'请使用普通办公文件。')
            b=src.read(k)
            if k.endswith('.rels'):
                for rel in fromstring(b):
                    if rel.get('TargetMode')=='External':
                        must(rel.get('Type','').endswith('/hyperlink') and rel.get('Target','').startswith(('https:','http:','mailto:')),'请先移除外部关联对象。')
            if (ext=='.docx' and k=='word/document.xml') or (k in slides and (not page or page==slides.index(k)+1)):
                x=b.decode('utf8');prefix='w' if ext=='.docx' else 'a'
                xml=fromstring(b);pg=slides.index(k)+1 if k in slides else 0
                def para(m):
                    nonlocal n
                    n+=1;v=m[0];p=prefix
                    pat=r'<'+p+r':t(?:\s[^>]*)?>(.*?)</'+p+r':t>'
                    import html
                    vals=[html.unescape(t) for t in re.findall(pat,v,flags=re.S)]
                    if not vals:return v
                    before=''.join(vals);pairs=template or ([(old,new)] if old else [])
                    for source,repl in pairs:
                        matches=list(re.finditer(re.escape(source),''.join(vals)))
                        for hit in reversed(matches):
                            start,end=hit.span();pos=0
                            for i,val in enumerate(vals):
                                final=pos+len(val)
                                if start<final and end>pos:
                                    vals[i]=val[:max(0,start-pos)]+(repl if pos<=start<final else '')+val[max(0,end-pos):]
                                pos=final
                    after=''.join(vals)
                    if before!=after:
                        changes.append((f'第 {pg} 页' if pg else f'第 {n} 段')+'\n− '+before[:300]+'\n+ '+after[:300])
                        it=iter(vals)
                        def rep(t):
                            op=t[0].split('>',1)[0]
                            if p=='w' and 'xml:space=' not in op:op+=' xml:space="preserve"'
                            return op+'>'+escape(next(it))+'</'+p+':t>'
                        v=re.sub(pat,rep,v,flags=re.S)
                    if style:
                        heading=n==1 or bool(re.search(r'<w:pStyle [^>]*w:val="(?:Heading\d|[1-3]|Title)"',v,re.I))
                        def props(y,key,extra,remove):
                            y=re.sub('<w:'+key+r'Pr\s*/>',f'<w:{key}Pr></w:{key}Pr>',y,1)
                            mm=re.search('<w:'+key+r'Pr\b[^>]*>.*?</w:'+key+'Pr>',y,re.S)
                            if mm:
                                block=re.sub('<w:(?:'+remove+r')\b[^>]*/>','',mm[0])
                                return y[:mm.start()]+block.replace('</w:'+key+'Pr>',extra+'</w:'+key+'Pr>')+y[mm.end():]
                            return y[:y.index('>')+1]+'<w:'+key+'Pr>'+extra+'</w:'+key+'Pr>'+y[y.index('>')+1:]
                        v=props(v,'p','<w:spacing w:after="120" w:line="360" w:lineRule="auto"/>','spacing')
                        options='<w:rFonts w:ascii="Calibri" w:eastAsia="'+('黑体' if heading else '宋体')+'"/><w:sz w:val="'+('30' if heading else '24')+'"/>'
                        v=re.sub(r'<w:r(?: [^>]*)?>.*?</w:r>',lambda t:props(t[0],'r',options,'rFonts|sz'),v,flags=re.S)
                    return v
                b=re.sub(r'<'+prefix+r':p(?:\s[^>]*)?(?<!/)>.*?</'+prefix+r':p>',para,x,flags=re.S).encode()
                fromstring(b)
            z.writestr(k,b)
    must(changes or style,'未找到要替换的文字，请核对原文、页码或占位符。')
    return o.getvalue(),(f'已排版 {n} 段。' if style else '')+f'修改 {len(changes)} 段。\n'+'\n'.join(changes[:60])
def getrows(raw,ext):
    if ext=='.xlsx':
        import openpyxl
        with safe_zip(io.BytesIO(raw)):pass
        bk=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True,keep_links=False)
        try:
            for s in bk.worksheets:
                if s.sheet_state!='visible':continue
                must((s.max_row or 1)<=20001 and (s.max_column or 1)<=128,'请先将工作表缩到两万条、128 列以内。')
                yield s.title,s.iter_rows(values_only=True)
        finally:bk.close()
    else:
        must(ext in ('.csv','.tsv'),'请选 XLSX、CSV 或 TSV。')
        yield '数据',csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t' if ext=='.tsv' else ',')
def add(s,r):
    s.append([str(v)[:32767] if isinstance(v,str) else v for v in r])
    for col in range(1,len(r)+1):
        c=s.cell(s._current_row,col)
        if isinstance(c.value,str):c.data_type='s'
def sheets(raw,ext,a):
    from openpyxl import Workbook
    from openpyxl.chart import BarChart,LineChart,ScatterChart,Series,Reference
    from openpyxl.styles import Font,PatternFill
    from openpyxl.utils import get_column_letter
    b=Workbook();s=b.active;s.title='分类汇总';d=b.create_sheet('整理明细');an=b.create_sheet('异常与缺失')
    group=a.get('group','').strip();val=a.get('value','').strip();seen=set();dup=0;rows=[];head=[];sums={};cases=[];sheets=0
    for name,rs in getrows(raw,ext):
        rs=iter(rs);titles=[str(v or '').strip() for v in next(rs,())]
        if not titles:continue
        sheets+=1;must(len(titles)<=128,'列数超过 128。')
        if group or val:must(val and titles.count(val)==1 and (not group or titles.count(group)==1),name+' 中需要唯一的指定列名。')
        for title in titles:
            if title and title not in head:head.append(title)
        must(len(head)<=128 and len(set(x for x in titles if x))==sum(bool(x) for x in titles),'请先整理重复列名或多余列。')
        for num,row in enumerate(rs,2):
            must(num<=20001 and len(rows)<20000 and (len(rows)+1)*len(head)<=120000,'本批限 2 万条、12 万单元格。')
            values={k:(x.strip() if isinstance(x,str) else x) for k,x in zip(titles,row) if k}
            must(not any(v not in ('',None) and (i>=len(titles) or not titles[i]) for i,v in enumerate(row)),'发现无列名的数据，请补齐表头。')
            if all(v in (None,'') for v in values.values()):continue
            key=(name,tuple(sorted(values.items())))
            if key in seen and a.get('dedup'):dup+=1;continue
            seen.add(key);rows.append((name,num,values))
            for col in [val] if val else titles:
                if not col:continue
                x=values.get(col)
                if x in (None,''):cases.append([name,num,col,'空白']);continue
                try:
                    if isinstance(x,bool):raise ValueError()
                    f=float(x);assert math.isfinite(f)
                except Exception:
                    if val:cases.append([name,num,col,'非数值'])
                    continue
                ident=str(values.get(group) or '（未分类）') if group else name
                sums.setdefault((ident,col),[]).append((f,name,num))
    must(rows and sums,'未找到已保存的数值，请检查公式结果与表头。')
    add(s,['分组' if group else '工作表','统计列','合计','条数','平均值','最小值','最大值'])
    summary=[]
    for (k,col),nums in sums.items():
        vs=[v[0] for v in nums];total=math.fsum(vs);add(s,[k,col,total,len(vs),statistics.mean(vs),min(vs),max(vs)])
        summary.append(f'{k} · {col}　合计 {total:g}　{len(vs)} 条')
        if len(vs)>=4:
            lo,_,hi=statistics.quantiles(vs,n=4,method='inclusive');iq=hi-lo
            cases.extend([name,num,col,'四分位距异常候选 '+str(x)] for x,name,num in nums if x<lo-1.5*iq or x>hi+1.5*iq)
    add(d,['源表','源行']+head)
    for name,num,item in rows:add(d,[name,num]+[item.get(h) for h in head])
    add(an,['源表','源行','列','待核事项'])
    for r in cases:add(an,r)
    for w in b.worksheets:
        w.freeze_panes='C2';w.auto_filter.ref=w.dimensions
        for i,cell in enumerate(w[1],1):
            cell.font=Font(b=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='007967');w.column_dimensions[get_column_letter(i)].width=19
    t=a.get('chart');nr=min(101,s.max_row)
    if t in ('bar','line','scatter'):
        chart={'bar':BarChart,'line':LineChart,'scatter':ScatterChart}[t]();chart.title='合计 · 前 100 组';chart.legend=None
        data=Reference(s,min_col=3,min_row=2,max_row=nr)
        if t=='scatter':
            chart.series.append(Series(data,Reference(s,min_col=4,min_row=2,max_row=nr)));chart.x_axis.title='条数';chart.y_axis.title='合计'
        else:
            if t=='bar':chart.type='col'
            chart.add_data(data);chart.set_categories(Reference(s,min_col=1,min_row=2,max_row=nr))
        s.add_chart(chart,'I2')
    out=io.BytesIO();b.save(out)
    return out.getvalue(),f'共 {sheets} 张可见表 · {len(rows)} 行 · 去重 {dup} 条 · 待核 {len(cases)} 处\n'+'\n'.join(summary[:80])

def table(raw,a):
    import pypdfium2 as pdf
    out=[];preview=[]
    with pdf.PdfDocument(raw) as doc:
        for i in pages(a.get('range',''),len(doc)):
            with closing(doc[i]) as p,closing(p.get_textpage()) as t:
                rows={}
                must(t.count_chars()<35000,'单页字符过多。')
                for j in range(t.count_chars()):
                    ch=t.get_text_range(j,1)
                    if not ch.strip():continue
                    l,b,r,u=t.get_charbox(j)
                    rows.setdefault(round((u+b)/8),[]).append((l,r,ch))
                for y,spans in sorted(rows.items(),reverse=True):
                    cells=[];end=-100
                    for l,r,ch in sorted(spans):
                        if l>end+7:cells.append('')
                        cells[-1]+=ch;end=r
                    if len(cells)>1:out.append(str(i+1)+'\t'+'\t'.join(cells))
    must(out,'未找到按间距分开的文字列，扫描表格可用看图提取。')
    text='页码\t按列间距识别，导出后请核对合并单元格\n'+'\n'.join(out)
    return base64.b64decode(office.export('xlsx',text)),text[:2000]
def pages(v,n):
    if not v:must(n<=120,'请指定页码，每次至多 120 页。');return list(range(n))
    out=[]
    for seg in v.replace('，',',').split(','):
        parts=seg.strip().split('-');must(len(parts) in (1,2) and all(x.isdecimal() for x in parts),'页码请用 1,3-5。')
        lo,hi=int(parts[0]),int(parts[-1]);must(0<lo<=hi<=n and hi-lo<120,'页码超出文件范围。')
        out.extend(range(lo-1,hi));must(len(out)<=120,'一次最多选择 120 页。')
    return out
def pdfs(items,a,op):
    from pypdf import PdfReader,PdfWriter
    out=PdfWriter();individual=[];n=0
    for name,raw in items:
        must(name.lower().endswith('.pdf'),'请选 PDF。')
        src=PdfReader(io.BytesIO(raw));must(not src.is_encrypted,'请用已解密的文件。')
        for i in pages(a.get('range'),len(src.pages)):
            n+=1;must(n<=120,'每批最多处理 120 页。')
            page=out.add_page(src.pages[i],excluded_keys=('/AA','/Annots','/OpenAction','/A'))
            if op=='rotate':page.rotate(90)
            if op=='compress':
                from pypdf.generic import IndirectObject
                page.compress_content_streams(level=6)
            if op=='split':
                buf=io.BytesIO();single=PdfWriter();single.add_page(page);single.write(buf)
                individual.append((Path(name).stem+f'-{i+1}.pdf',buf.getvalue()))
    o=io.BytesIO();out.write(o);raw=archive(individual) if individual else o.getvalue()
    return raw,f'共 {n} 页 · 生成 {len(raw)/1024:.1f} KiB，按页面输出，去除批注、表单和交互链接。'
def collect(items,a):
    sections=[];total=0
    for name,raw in items:
        ext=Path(name).suffix.lower();title='';parts=[]
        for i,(p,x) in enumerate(office.readparts(raw,ext)):
            must(i<3000 and total+len(x)<65000,'本批文字超过 65000 字或单份超过 3000 段，请分批处理。')
            total+=len(x);parts.append(p+' '+x.strip())
        sections.append(name+'\n'+'\n'.join(parts))
    return '\n\n'.join(sections)
def process(items,a):
    op=a['op'];name,raw=items[0];ext=Path(name).suffix.lower()
    if op=='formula':
        must(ext=='.xlsx' and len(items)==1,'请只选择一份 XLSX。')
        import openpyxl
        from openpyxl.utils.cell import range_boundaries,quote_sheetname
        with safe_zip(io.BytesIO(raw)):pass
        addr=a['addr'].strip();title,sep,ref=addr.rpartition('!')
        func=a['func'];ref=ref.upper()
        must(re.fullmatch(r'[A-Z]{1,3}[1-9][0-9]{0,6}:[A-Z]{1,3}[1-9][0-9]{0,6}',ref) and func in ('COUNT','SUM','MIN','MAX','AVERAGE'),'请输入起止地址，例如 C2:C30。')
        book=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True,keep_links=False)
        try:
            sheet=next((s for s in book.worksheets if s.sheet_state=='visible' and (not title or s.title==title)),None)
            must(sheet is not None,'没有匹配的可见工作表。')
            x,y,u,v=range_boundaries(ref)
            must(x<=u<=min(sheet.max_column or 128,16384) and y<=v<=min(sheet.max_row or 20001,1048576) and (u-x+1)*(v-y+1)<=120000,'范围超出当前数据区、顺序有误或超过 12 万格。')
            vals=[c for line in sheet.iter_rows(min_row=y,max_row=v,min_col=x,max_col=u,values_only=True) for c in line if type(c) in (int,float) and math.isfinite(c)]
            must(vals,'选区中没有已保存的数字。')
            ans={'COUNT':len,'SUM':math.fsum,'MIN':min,'MAX':max,'AVERAGE':statistics.mean}[func](vals)
            return dict(text='='+func+'('+quote_sheetname(sheet.title)+'!'+ref+')\n按保存值核对，含隐藏行列，数值 '+str(len(vals))+' 个，预计结果 '+format(ans,'.12g')+'。')
        finally:book.close()
    if op in ('merge','extract','rotate','compress','split'):
        b,msg=pdfs(items,a,op);suffix='zip' if op=='split' else 'pdf'
    elif op=='organize':
        def names():
            for i,(name,x) in enumerate(items,1):
                ext=Path(name).suffix.lower()
                must(ext in {'.docx','.pptx','.xlsx','.md','.pdf','.txt','.csv','.tsv'},'请选办公文件。')
                body=next((t.strip() for p,t in office.readparts(x,ext) if t.strip()),Path(name).stem)
                cat=next((k for k in ('会议','合同','报销','实验','发票','项目','报告','通知','计划','采购','总结') if k in body+name),'其他')
                yield safe(a.get('prefix','批次')+'-'+cat+'-'+body[:32])+ext,x
        mapped=list(names());b=archive(mapped);suffix='zip';msg='\n'.join(f'{x[0]} → {i:02d}-{y[0]}' for i,(x,y) in enumerate(zip(items,mapped),1))
    elif op=='collect':return dict(text=collect(items,a))
    else:
        results=[];messages=[]
        for name,raw in items:
            ext=Path(name).suffix.lower()
            if op=='edit':value,msg=edit(raw,ext,a);suffix=ext[1:]
            elif op=='table':value,msg=table(raw,a);suffix='xlsx'
            elif op=='excel':value,msg=sheets(raw,ext,a);suffix='xlsx'
            elif op=='text':
                value=collect([(name,raw)],a);msg=value[:280];suffix='txt';value=('\ufeff'+value).encode('utf8')
            else:raise Notice('请选择工具。')
            results.append((Path(name).stem+'-副本.'+suffix,value));messages.append(name+'\n'+msg)
        msg='\n\n'.join(messages)
        if len(results)>1:b=archive(results);suffix='zip'
        else:b=results[0][1]
    must(len(b)<48*2**20,'输出超过 48 MiB，请拆成两批。')
    return dict(text=msg[:22000],data=base64.b64encode(b).decode(),ext=suffix)
def readitems(body,meta):
    items=[];off=0
    for f in meta['items']:
        n=f['size'];name=f['name']
        must(type(n) is int and 0<n<=20*2**20 and 0<len(name)<=200 and not re.search(r'[/\\:\x00-\x1f]',name),'单个文件限 20 MiB。')
        items.append((name,body[off:off+n]));off+=n
    must(off==len(body) and 0<len(items)<=12,'请选择 1–12 个文件。')
    return items

