'use strict';
const $=id=>document.getElementById(id)
const paths={
 book:'M3 5Q7 3 12 6Q17 3 21 5V19Q17 17 12 20Q7 17 3 19ZM12 6V20',
 memo:'M5 3H19V21L12 16L5 21ZM9 8H15M9 11H13',
 side:'M3 5Q3 3 5 3H19Q21 3 21 5V19Q21 21 19 21H5Q3 21 3 19ZM10 3V21M6 8H7M6 12H7',
 new:'M13 4H6Q3 4 3 7V18Q3 21 6 21H17Q20 21 20 18V11M10 14L10.6 10.9L18.5 3Q19.5 2 20.5 3L21 3.5Q22 4.5 21 5.5L13 13.5Z',
 search:'M17 10.5A6.5 6.5 0 1 1 4 10.5 6.5 6.5 0 0 1 17 10.5M15.5 15.5 21 21',
 lock:'M5 10H19V21H5ZM8 10V7A4 4 0 0 1 16 7V10M12 14V17',
 cpu:'M5 5H19V19H5ZM9 9H15V15H9ZM9 5V2M15 5V2M9 19V22M15 19V22M5 9H2M5 15H2M19 9H22M19 15H22',
 moon:'M20 15A9 9 0 1 1 9 3 9 9 0 0 0 20 15Z',
 sun:'M17 12A5 5 0 1 1 7 12 5 5 0 0 1 17 12M12 2V4M2 12H4M20 12H22M12 20V22M5 5 6 6M18 18 19 19M5 19 6 18M18 6 19 5',
 shield:'M12 2 20 5V11Q20 18 12 22Q4 18 4 11V5ZM8.5 11.5 11 14 16 9',
 auto:'M10 4Q11 11 18 12Q11 13 10 20Q9 13 2 12Q9 11 10 4M18 2V8M15 5H21M19 16V20M17 18H21',
 deep:'M11.9 5A3 3 0 0 0 6 6.5Q1 9 4.5 13Q2 18 7.5 19Q10 23 12 20Q14 23 16.5 19Q22 18 19.5 13Q23 9 18 6.5A3 3 0 0 0 12 5V20M8 11Q12 11 12 15M12 11Q16 11 16 8M20 13Q16 12 16 15',
 clip:'M20.5 10.5 11 20A5.5 5.5 0 0 1 3.3 12.2L13.5 2A4 4 0 0 1 19.2 7.6L9 17.7A2.2 2.2 0 0 1 6 14.5L15 5.5',
 close:'M6 6 18 18M18 6 6 18',send:'M12 20V4M5 11 12 4 19 11',stop:'M6 6H18V18H6Z',
 file:'M5 3H14L19 8V21H5ZM14 3V8H19M9 12H15M9 16H14',
 image:'M3 4H21V20H3ZM3 16 9 10 15 16 18 13 21 16M16 8A1 1 0 1 1 14 8 1 1 0 0 1 16 8',
 write:'M4 20 9 19 21 7 17 3 5 15ZM14 6 18 10M14 20H21',
 voice:'M3 10V14M7.5 6V18M12 3V21M16.5 8V16M21 10V14',
 copy:'M9 9H21V21H9ZM15 5V3H3V15H5',delete:'M4 6H20M9 6V3H15V6M6 6 7 21H17L18 6M10 10V17M14 10V17'
}
function glyph(name){const e=document.createElementNS('http://www.w3.org/2000/svg','svg'),p=document.createElementNS(e.namespaceURI,'path');e.setAttribute('viewBox','0 0 24 24');p.setAttribute('d',paths[name]);e.append(p);return e}
document.querySelectorAll('[data-i]').forEach(n=>n.prepend(glyph(n.dataset.i)))
let [token,popupTicket]=location.hash.substring(1).split('~')
try{
 if(token)sessionStorage.setItem('x7-key',token)
 else token=sessionStorage.getItem('x7-key')||''
}catch{}
history.replaceState(null,'','/')
const note=x=>$('note').textContent=x
const raw5=(path,body,headers,signal)=>fetch('/'+path,{method:'POST',headers:{'X-Desk':token,...headers},body:body instanceof Blob?body:JSON.stringify(body),signal})
const req=async(path,body={},headers={},signal)=>{
 if(!['send','media','compress','propose','ask4','listen4','tts4','long4','put4','search4','bench'].includes(path)||(path==='long4'&&body?.op!=='step'))return raw5(path,body,headers,signal)
 const code=crypto.randomUUID().replaceAll('-',''),h={'X-Run':code},ctrl=new AbortController()
 let finished=false,tm
 const end=()=>{finished=true;clearTimeout(tm);ctrl.abort();signal?.removeEventListener('abort',end)}
 signal?.addEventListener('abort',end,{once:true})
 async function check(){
  if(finished)return
  try{
   const x=await (await raw5('permit5',{},h,ctrl.signal)).json()
   if(x.ticket&&!finished){
    const confirmed=await preview31(x,ctrl.signal)
    if(!finished)await raw5('permit5',{ticket:x.ticket,confirmed},h,ctrl.signal)
   }
  }catch{}
  if(!finished)tm=setTimeout(check,285)
 }
 tm=setTimeout(check,145)
 try{
  const r=await raw5(path,body,{...headers,...h},signal)
  if(!['media','send'].includes(path)||!r.ok){end();return r}
  const reader=r.body.getReader()
  return new Response(new ReadableStream({
   async pull(c){try{const item=await reader.read();if(item.done){end();c.close()}else c.enqueue(item.value)}catch(e){end();c.error(e)}},
   cancel(){end();return reader.cancel()}
  }),{status:r.status,headers:r.headers})
 }catch(e){end();throw e}
}
async function post(...a){
 const r=await req(...a),v=await r.json();if(!r.ok)throw Error(v.error||'窗口已断开，请双击 小狗助手.exe 重新打开。');return v
}
function err(e){return e.message==='Failed to fetch'?'连接已断开，请重新打开窗口。':e.message}
const pulse=()=>post('pulse').catch(()=>note('当前窗口已断开，请从 小狗助手.exe 重新打开。'))
setInterval(pulse,30000)
let list=[],active,work,upload,last,seq=0,timer,opening=0,reading=false
const button=(label,i,fn,cl='')=>{const b=document.createElement('button');b.title=label;b.className=cl;b.setAttribute('aria-label',label);b.append(glyph(i));if(cl!=='icon')b.append(label);b.onclick=fn;return b}
function element(type,cls='',text=''){const e=document.createElement(type);e.className=cls;e.textContent=text;return e}
function redraw(){
 if(typeof fourReady!=='undefined'&&fourReady)schedule40()
 $('threads').replaceChildren()
 const filter=$('search').value.trim().toLowerCase()
 for(const t of [...list].sort((a,b)=>Number(!!b.pinned)-Number(!!a.pinned))){
  const which=$('filter40').value
  if(which==='star'?!t.star:which==='archive'?!t.archived:t.archived)continue
  if(filter&&![t.name,t.group||"",...t.turns.flatMap(v=>[v.q,v.answer])].some(x=>x.toLowerCase().includes(filter)))continue
  const e=element('div','thread'+(active===t?' current':'')),title=element('button','',t.name)
  title.textContent=(t.pinned?'↑ ':'')+(t.star?'★ ':'')+(t.group?'['+t.group+'] ':'')+t.name;title.onclick=()=>select(t);title.title=t.name
  e.append(title,button('改名','write',()=>{let name=prompt('修改会话名称',t.name)?.trim();if(name){t.name=name.slice(0,36);redraw()}},'icon'));$('threads').append(e)
 }
 if(!$('threads').children.length)$('threads').append(element('div','emptylist','没有匹配的对话'))
 $('chatTitle').textContent=active.name;$('clear').hidden=!active.turns.length&&!active.att
}
function select(t){
 if(work)return note('请先停止或等待当前回答完成。')
 if(active){active.draft=$('q').value;if(active!==t)save40(active)}
 active=t;switchMedia(active.att);$('q').value=t.draft;$('conversation').replaceChildren()
 for(const turn of active.turns)render(turn)
 document.body.classList.toggle('chat',!!t.turns.length);note('');redraw();update();bottom()
 if(innerWidth<=790)document.body.classList.add('fold')
}
function fresh(){
 if(work)return note('请先停止或等待当前回答完成。')
 if(active&&!active.archived&&!active.api&&!active.custom&&!active.deep&&!active.turns.length&&!active.att&&!$('q').value.trim())return $('q').focus()
 if(typeof fourReady!=='undefined'&&fourReady)$('filter40').value='live'
 const t={id:gen40(),stamp:0,name:'新对话',turns:[],deep:false,draft:'',att:null}
 list.unshift(t);$('search').value='';select(t)
}
$('new').onclick=fresh
$('clear').onclick=()=>{if(work||!confirm('移除此对话及已选材料？'))return;list=list.filter(t=>t!==active);active=null;if(list.length)select(list[0]);else fresh()}
$('search').oninput=redraw
$('fold').onclick=$('unfold').onclick=()=>document.body.classList.toggle('fold')
$('theme').onclick=()=>{const dark=document.body.classList.toggle('dark');$('theme').replaceChildren(glyph(dark?'sun':'moon'),dark?'浅色模式':'深色模式')}
async function status(){
 $('ctx').value=active.ctx||8192;$('think').checked=!!active.think;$('benchMsg').textContent=''
 $('dlgTitle').textContent='本机模型';$('fileBox').hidden=true;$('modelBox').hidden=false
 if(!$('modal').open)$('modal').showModal()
 $('modelInfo').textContent='正在检查…'
 try{$('modelInfo').textContent=(await post('status')).text.replace(/  ·  |    /g,'\n')}catch(e){$('modelInfo').textContent=err(e)}
}
$('check').onclick=$('local').onclick=$('again').onclick=status
$('dismiss').onclick=()=>$('modal').close()
$('modal').onclose=()=>{opening++;upload=null;last=null;$('thumb').removeAttribute('src');$('source').value='';$('filename').textContent='';$('picker').value=''}
let project={pid:''},memoryTab=false
function update(){
 if(typeof fourReady!=='undefined'&&fourReady)sync40()
 const a=active.att,q=$('q'),m=!!a?.media
 q.style.height='auto';q.style.height=Math.max(54,Math.min(q.scrollHeight,155))+'px'
 $('send').disabled=!work&&!q.value.trim()&&!a
 $('filebar').hidden=!a
 if(a)$('inspect').replaceChildren(glyph('file'),a.name.slice(0,35)+'  ·  '+a.info)
 $('deep').classList.toggle('on',!!active.deep)
 $('auto').classList.toggle('on',!active.deep)
 $('kbBtn').hidden=!project.pid||!!a
 $('kbBtn').classList.toggle('on',!!active.kb)
 $('mediaBar').hidden=!m
 $('mode').hidden=!a?.video
 $('duration').hidden=!!a?.video
 $('cacheRow').hidden=!project.pid
 $('compact').hidden=!active.turns.length
 $('summaryLine').hidden=!active.summary
 q.disabled=!!work
 for(let key of ['attach','remove','auto','deep','compact','kbBtn','offset','mode','duration','cache','undoCompact'])$(key).disabled=!!work
 $('inspect').disabled=!!work||m
 q.placeholder=m?(a.video?'描述任务，例如“核对讲者原话和画面”':'直接发送可转写，也可写下整理要求'):a?'围绕选取的材料提问':active.kb?'提问时带上项目资料中的关键词':'发消息，或将文件拖到这里'
 $('send').replaceChildren(glyph(work?'stop':'send'));$('send').title=work?'停止接收':'发送'
 $('auto').replaceChildren(glyph('auto'),active.custom||'自动选择')
 $('auto').classList.toggle('external',!!active.api&&!active.api.local)
 $('local').replaceChildren(glyph('cpu'),'模型中心')
 $('local').title='管理本地文件、本机服务、云端 API 和任务分配'
 if(active.api)$('auto').replaceChildren(glyph('auto'),element('span','',active.api.name+' · '+active.api.model))
 $('auto').title=active.api?active.api.base:active.custom||'自动选择或手动指定当前对话模型'
 const id=++seq;clearTimeout(timer)
 if(m&&!work)$('plan').textContent='正在判断任务…'
 if((m||active.deep||(a?.pic&&((active.api&&!active.api.vision)||(active.custom&&!active.customVision)))||!active.api&&!active.custom&&(a||q.value.trim()||active.deep||active.kb))&&!work){
  timer=setTimeout(async()=>{try{
   const r=await post('route',{agent:agent40,q:q.value.trim().slice(0,600),pic:!!a?.pic,kb:!!active.kb&&!a,media:m,video:a?.video,mode:$('mode').value,deep:active.deep})
   if(id!==seq)return
   if(m){
    const label=active.api?.name||active.custom||r.name
    const vision=(active.api?.vision&&active.api.name)||(active.customVision&&active.custom)||r.vision
    $('plan').textContent=r.mode==='audio'?(r.solo?r.voice+' 独立转写':r.voice+' 转写 → '+label+' 整理'):r.mode==='both'?r.voice+' 转写 → '+vision+' 核对画面 · 30 秒内':vision+' 选图讲解 · 120 秒内'
   }else{$('auto').replaceChildren(glyph('auto'),(a?.pic?'看图 · ':'自动 · ' )+r.name.replace('千问 ',''));$('auto').title=r.reason}
  }catch{if(seq===id){if(m)$('plan').textContent='请检查模型分配';else $('auto').title='请检查模型分配'}}},145)
 }
}
$('mode').onchange=update
$('kbBtn').onclick=()=>{active.kb=!active.kb;update();note(active.kb?'本对话正在查当前项目的资料，回答附带原文。':'已关闭检索。另开对话可从空白上下文开始。')}
$('deep').onclick=()=>{active.deep=!active.deep;update();note(active.deep?'本次文字任务使用“深入处理”分配，完成后回到当前选择。':'已返回当前选择。')}
let choiceRev51=0
async function choose(){
 const requestId=++choiceRev51
 if(!$('choice').open)$('choice').showModal()
 const box=$('choices')
 box.replaceChildren(element('h3','','自动选择'));$('choiceNote').textContent='正在读取模型…'
 function row(name,title,desc,vision=false){
  let b=element('button','pickModel'+(!active.api&&(active.custom||'')===name&&!active.deep?' chosen':''))
  b.append(element('b','',title),element('small','',desc))
  b.onclick=()=>{active.api=null;active.custom=name;active.customVision=vision;active.deep=false;$('choice').close();update();note('')}
  box.append(b)
 }
 row('','按任务自动选择','按模型中心的分配执行')
 box.append(element('h3','','手动选择'))
 try{
  const available=await query5('list')
  if(!box.isConnected||!$('choice').open||requestId!==choiceRev51)return
  for(const m of available.rows.filter(m=>m.ollama&&m.caps.includes('text')))row(m.name,m.name,'Ollama · '+m.caps.map(x=>cap5[x]).join('、'),m.caps.includes('vision'))
  for(const d of available.rows.filter(x=>!x.ollama&&x.model&&x.caps.includes('text')).sort((a,b)=>Number(favorites40.includes(b.id))-Number(favorites40.includes(a.id)))){
   let b=element('button','pickModel'+(active.api?.id===d.id?' chosen':''))
   b.append(element('b','',(favorites40.includes(d.id)?'★ ':'')+d.name+' · '+d.model),element('small','',source5(d)+' · '+d.caps.map(k=>cap5[k]).join('、')))
   b.onclick=()=>pin5(d)
   box.append(b)
  }
  $('choiceNote').textContent=box.querySelectorAll('.pickModel').length>1?'手动选择只对当前对话生效。语音转写、朗读和工具可以分别指定。':'请在 Ollama 下载聊天模型，再刷新列表。也可在“模型中心 → 高级设置”接入文件或服务。'
 }catch(e){$('choiceNote').textContent=err(e)}
}
$('auto').onclick=$('refreshList').onclick=choose
$('choiceClose').onclick=()=>$('choice').close()
function dogAsk(title,request=false){
 return new Promise(resolve=>{
  let d=$('askDialog'),field=$('askText')
  field.value='';field.hidden=!request
  $('askTitle').textContent=title;d.returnValue=''
  d.onclose=()=>resolve(d.returnValue==='ok'?(request?field.value:true):null)
  $('askYes').onclick=()=>d.close('ok');$('askNo').onclick=()=>d.close('')
  field.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)d.close('ok')}
  d.showModal();(request?field:$('askNo')).focus()
 })
}
async function compact(){
 if(work)return
 const turns=active.turns.slice(active.cut||0).filter(t=>t.ok)
 if(!turns.length)return note('请先完成一轮新对话，再压缩上下文。')
 const text=[active.summary||'',...turns.map(t=>'我：'+t.q+'\n回答：'+t.answer)].join('\n').trim()
 if(text.length>24000)return note('待归纳内容超过 24,000 字。请新开对话，使用近期回答作为材料。')
 work=new AbortController()
 if(['/compact','**/compact**'].includes($('q').value.trim()))$('q').value=''
 update();note('模型正在整理前文，确认前会继续保留原上下文。')
 try{
  const r=await post('compress',{pid:project.pid,rev:project.rev,text},{},work.signal)
  $('sumText').value=r.summary;$('summaryDialog').showModal();note('')
 }catch(e){note(err(e))}finally{work=null;update()}
}
$('compact').onclick=compact
$('cancelSum').onclick=()=>$('summaryDialog').close()
$('useSum').onclick=()=>{
 const v=$('sumText').value.trim()
 if(!v)return $('sumText').focus()
 if(!active.summary)active.originalCut=active.cut||0
 active.summary=v;active.cut=active.turns.length
 $('summaryDialog').close();note('从下一条消息开始使用摘要。向上滚动仍可查看原消息。');update()
}
$('undoCompact').onclick=()=>{active.summary='';active.cut=active.originalCut||0;update();note('已撤销摘要，后续使用最近的消息。')}
function resetScope(){active.cut=active.turns.length;active.originalCut=active.cut;active.summary='';active.kb=false}
function switchMedia(a){
 if(!a?.media)return
 $('mode').value=a.mode||'auto';$('duration').value=a.duration||'30';$('offset').value=a.start||0;$('cache').checked=!!a.cache
}
for(let id of ['mode','duration','offset','cache'])$(id).onchange=()=>{if(active.att?.media)Object.assign(active.att,{mode:$('mode').value,duration:$('duration').value,start:$('offset').value,cache:$('cache').checked});update()}

$('q').oninput=update
$('q').onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing&&!e.shiftKey){e.preventDefault();if(!$('send').disabled&&!work)send()}}
$('attach').onclick=()=>$('picker').click()
$('picker').onchange=()=>openFile($('picker').files[0])
$('remove').onclick=()=>{active.att=null;resetScope();note('已移除材料，后续请求不携带此前对话。');redraw();update()}
$('inspect').onclick=()=>openFile(null,active.att)
const inputNames=['page','row','sec','picture','sound']
const vals=()=>inputNames.map((x,i)=>i<3?Number($(x).value):$(x).checked)
function preview(){
 $('peek').hidden=false;$('range').textContent=last.info;$('source').value=last.text||'';$('source').hidden=!last.text
 $('thumb').hidden=!last.pic
 if(last.pic)$('thumb').src='data:image/jpeg;base64,'+last.pic
 $('use').disabled=false;$('dmsg').textContent=last.cut?'仅取前 4000 字，材料已截断。':''
}
function openFile(f,old){
 if(f&&!work&&!reading&&!document.querySelector('dialog[open]')&&/\.(docx|pptx|csv|tsv|md)$/i.test(f.name))return attachDoc40(f)
 if(f&&f.size>256*1048576&&/\.(mp3|wav|m4a|ogg|flac|aac|mp4|mov|mkv|webm|m4v)$/i.test(f.name))return openLong40(f)

 if(recording||document.querySelector('dialog[open]')||work||reading||!f&&!old||$('modal').open||$('vault').open)return
 let ext=f?'.'+f.name.split('.').pop().toLowerCase():''
 const pdf=ext==='.pdf',xlsx=ext==='.xlsx',video=['.mp4','.mov','.mkv','.webm','.m4v'].includes(ext),audio=['.mp3','.wav','.m4a','.ogg','.flac','.aac'].includes(ext)
 const cap=audio||video?256:pdf?80:20
 if(f&&f.size>cap*1048576)return note('该类型上限为 '+cap+' MiB，请先截取选段。')
 if(f&&!pdf&&!xlsx&&!video&&!audio&&!['.png','.jpg','.jpeg','.bmp','.webp','.txt'].includes(ext))return note('支持图片、PDF、XLSX、TXT 和常见音视频。')
 if(f&&(video||audio)){
  active.att={name:f.name,media:true,video,ext,raw:f,info:video?'视频':'录音'}
  switchMedia(active.att);resetScope();$('picker').value='';note('');redraw();update();$('q').focus();return
 }
 $('wordRow').hidden=!pdf&&!xlsx;$('word').value=''
 upload=f;last=old||null;opening++
 $('dlgTitle').textContent=old?'当前材料':'选取材料';$('fileBox').hidden=false;$('modelBox').hidden=true
 $('filename').textContent=(f||old).name
 $('nRow').hidden=!pdf&&!xlsx;$('nLabel').textContent=pdf?'第几页':'工作表序号';$('rRow').hidden=!xlsx
 $('sRow').hidden=!video&&!audio;$('pRow').hidden=!pdf;$('aRow').hidden=!video
 $('page').value=$('row').value=1;$('sec').value=0;$('sound').checked=$('picture').checked=false
 $('peek').hidden=true;$('use').disabled=true;$('dmsg').textContent=''
 $('desc').textContent=old?'重新选择文件可以更换范围。':pdf?'按文件页序取一页。扫描件与图表可按图读。':xlsx?'读取 A 至 L 列、连续 20 行，含范围内的隐藏行列。':video?'默认提取一帧。勾选原声可提取最多 30 秒的声音。':audio?'从起始秒截取最多 30 秒。原声交给已分配的语音模型。':'仅在这台电脑上读取。'
 $('load').hidden=!!old;$('load').disabled=false
 $('modal').showModal()
 $('source').readOnly=!!old?.ref
 if(old)preview()
 else if(!xlsx&&!pdf&&!video&&!audio)loadFile()
}
function resetPreview(){$('use').disabled=true;$('peek').hidden=true;last=null;$('dmsg').textContent=''}
for(const k of [...inputNames,'word'])$(k).oninput=resetPreview
async function loadFile(){
 if(reading||!upload)return
 let id=opening,f=upload,[p,r,s,img,aud]=vals()
 if(![p,r,s].every(Number.isInteger)||p<1||r<1||s<0)return $('dmsg').textContent='页和行从 1 开始，起始秒从 0 开始。'
 reading=true;resetPreview();$('load').disabled=true;$('dmsg').textContent='正在本机读取…'
 for(const k of [...inputNames,'word'])$(k).disabled=true
 try{
  let result=await post('read',f,{'X-Type':'.'+f.name.split('.').pop().toLowerCase(),'X-Page':p,'X-Row':r,'X-Second':s,'X-Picture':Number(img),'X-Word':encodeURIComponent($('word').value.trim())})
  if(id===opening){last={...result,name:f.name};preview()}
 }catch(e){if(id===opening)$('dmsg').textContent=err(e)}
 finally{reading=false;$('load').disabled=false;for(const k of [...inputNames,'word'])$(k).disabled=false}
}
$('load').onclick=loadFile
$('use').onclick=()=>{
 if(!last)return
 let text=$('source').value.trim()
 if(!text&&!last.pic&&!last.voice)return $('dmsg').textContent='请保留需使用的文字。'
 if(!last.voice&&$('q').value.trim()==='')$('q').value=last.pic?'概括图中信息，保留数字和单位。':'提取这份材料的要点。'
 active.att={...last,text};resetScope()
 if(last.voice){active.deep=false;active.voiceDraft=$('q').value;$('q').value=''}
 $('modal').close();note('');redraw();update()
}
document.addEventListener('dragover',e=>{e.preventDefault();if(!$('modal').open&&!$('vault').open&&!work)$('drop').hidden=false})
document.addEventListener('dragleave',e=>{if(!e.relatedTarget)$('drop').hidden=true})
document.addEventListener('drop',e=>{e.preventDefault();$('drop').hidden=true;if(e.dataTransfer.files.length===1)openFile(e.dataTransfer.files[0]);else note('每次选一个文件。')})
document.addEventListener('paste',e=>{if(document.querySelector('dialog[open]'))return;if(e.clipboardData.files.length){e.preventDefault();openFile(e.clipboardData.files[0])}})
document.querySelectorAll('[data-action]').forEach(b=>b.onclick=()=>{
 if(b.dataset.action==='write'){$('q').value='润色下面的文字，保留原意和数字。\\n'.replace('\\n','\n');update();$('q').focus()}
 else $('picker').click()
})
async function startup(){
 try{
  const state=await query5('view')
  if(!work&&!active.turns.length&&!active.api&&!active.custom&&state.rev==='initial')note('点“自动选择”可以手动选模型。下载和设置模型请打开 Ollama。')
 }catch(e){if(!work&&!active.turns.length)note(err(e))}
}
function plain40(e,x){
 e.replaceChildren()
 for(const [i,block] of x.split(String.fromCharCode(96).repeat(3)).entries()){
  if(i%2){e.append(element('pre','',block.trim()));continue}
  for(const part of block.split(/(\*\*[^*\n]+\*\*|\x60[^\x60\n]+\x60)/g)){
   if(part.startsWith('**')&&part.endsWith('**'))e.append(element('strong','',part.slice(2,-2)))
   else if(part.startsWith(String.fromCharCode(96))&&part.length>1)e.append(element('code','',part.slice(1,-1)))
   else e.append(document.createTextNode(part))
  }
 }
}
function render(t){
 let box=element('div','turn'),u=element('div','user'),bot=element('div','bot'),ans=element('div','answer'),meta=element('div','meta',t.info||'正在检查本机资源'),text=element('div','reply'),tools=element('div','tools')
 if(t.file){const f=element('div','attachment');f.append(glyph('file'),t.file);u.append(f)}
 u.append(t.q);let logo=element('img');logo.src='/mark.svg';logo.alt='小狗助手'
 ans.append(meta,text,tools);bot.append(logo,ans);box.append(u,bot);$('conversation').append(box)
 function finish(){
  text.classList.remove('loading');meta.textContent=t.info;format(text,t.answer)
  turnTools40(tools,t,text)
  if(!t.ok)return
  if(t.pic){let pic=element('img','frames');pic.src='data:image/jpeg;base64,'+t.pic;pic.alt='所选画面';text.append(pic)}
  if(t.source){let source=element('details');source.append(element('summary','','查看原文和出处'),element('div','original',t.source));text.append(source)}
  addTools(tools,t)
  tools.append(button('复制','copy',async()=>{try{await navigator.clipboard.writeText(t.answer);note('已复制到系统剪贴板。')}catch{note('请选择文字后按 Ctrl+C 复制。')}}),
   button('用作材料','file',()=>{if(work)return;fresh();active.att={info:'上次回答',name:'文字摘录',text:t.answer.slice(0,4000)};update();redraw();$('q').focus();note(t.answer.length>4000?'已取前 4000 字。':'已将文字放入新对话。')}))
 }
 if(t.answer)finish();else{text.classList.add('loading');text.textContent='准备中…'}
 return {text,meta,finish}
}
function bottom(){const f=$('flow');f.scrollTop=f.scrollHeight}
async function send(){
 if(work){work.abort();return}
 if(reading)return note('请先等当前材料读取完成。')
 if(recording)return note('请先点麦克风结束录音。')
 let a=active.att,q=$('q').value.trim()
 if(agent40&&!q.startsWith('/')){
  if(a?.media)return openLong40(a.raw,q)
  if(!a&&/公式|PDF|表格|选页|提取.*页|合并|拆分|旋转|压缩|转写|录音|听写|视频|字幕|填入|排版|改成|替换|分类整理|归类|重命名|制图|统计|清洗|去重|Excel|报告|纪要|摘要|多份|文件|汇总|归纳|整理|转.*txt/i.test(q))return plan40(q)
 }
 if(q.length>1800)return note('任务超过 1800 字，请分段或另存为 UTF-8 文本文件后添加。')
 if(!q&&!a)return
 if(q==='/compact'||q==='**/compact**')return compact()
 if(a?.media&&/全片|整段|完整视频|整场|全程|全部内容|看完|听完/.test(q))return openLong40(a.raw,q)
 if(a?.media&&q.length>600)return note('音视频要求请控制在 600 字以内。')
 if(!q&&!a.media)q=a.voice?'转写所选原声':'提取材料的要点。'
 const h=active.turns.slice(active.cut||0).filter(t=>t.ok).slice(-7).flatMap(t=>[['user',t.q.slice(0,900)],['assistant',t.answer.slice(0,3100)]])
 const turn={q:q||(a.video?$('mode').selectedOptions[0].text:'转写原声'),answer:'',file:a?a.name+' · '+a.info:'',ok:false}
 if(!active.turns.length&&active.name==='新对话')active.name=a?a.name.slice(0,25):q.slice(0,22)
 active.turns.push(turn);document.body.classList.add('chat');redraw();const v=render(turn)
 const deep=active.deep
 work=new AbortController();$('q').value='';note('');update();bottom()
 try{
  const payload={q,agent:agent40,service:active.api&&(!deep||a?.media||a?.pic)?{id:active.api.id,version:active.api.version}:null,custom:deep&&!a?.media&&!a?.pic?'':active.custom||'',ctx:active.ctx||8192,think:!!active.think,deep,pid:project.pid,rev:project.rev}
  let response
  if(a?.media){
   const bytes=new TextEncoder().encode(JSON.stringify({...payload,ext:a.ext,mode:a.video?$('mode').value:'audio',start:$('offset').value,long:$('duration').value==='300',cache:!!project.pid&&$('cache').checked}))
   response=await req('media',new Blob([bytes,a.raw]),{'X-Bytes':bytes.length},work.signal)
  }else response=await req('send',{...payload,text:a?.ref?'':a?.text||'',pic:a?.pic,ref:a?.ref,history:h,summary:active.summary||'',retrieval:$('how').value,library:!!active.kb&&!a},{},work.signal)
  if(!response.ok)throw Error((await response.json()).error||'窗口连接已失效，重新打开即可。')
  const reader=response.body.pipeThrough(new TextDecoderStream()).getReader()
  let buffer=''
  while(true){
   const d=await reader.read()
   if(d.done)break
   buffer+=d.value
   let rows=buffer.split('\n');buffer=rows.pop()
   for(const row of rows.filter(Boolean)){
    const x=JSON.parse(row)
    if(x.error)throw Error(x.error)
    if(x.status)v.meta.textContent=x.status
    if(x.delta){turn.answer+=x.delta;v.text.classList.remove('loading');v.text.textContent=turn.answer}
    if(x.answer){turn.answer=x.answer;turn.info=x.info;turn.pic=x.pic;turn.source=x.source;turn.srt=x.srt;turn.ok=true}
   }
   const f=$('flow');if(f.scrollHeight-f.scrollTop-f.clientHeight<160)bottom()
  }
  if(!turn.ok)throw Error('没有完整回答，请稍后再试。')
  if(a?.media)active.att=null
 }catch(e){
  turn.info=e.message.startsWith('已取消发送')?'已取消':e.name==='AbortError'?'已停止接收，后台可能仍在结束任务。':'本次任务未完成'
  turn.answer=turn.answer|| (e.name==='AbortError'?'已保留输入。':err(e))
  if(!a?.voice)$('q').value=q
 }finally{
  work=null;active.deep=false;v.finish();update();redraw();bottom()
 }
}
$('send').onclick=send
// startup after state binding

const vaultNote=t=>$('vmsg').textContent=t
let changing=false
const guarded=fn=>async()=>{
 if(changing)return
 changing=true
 $('vbody').inert=true;$('projects').disabled=$('addProject').disabled=$('vclose').disabled=true
 try{await fn()}catch(e){vaultNote(err(e))}
 finally{
  changing=false
  $('vbody').inert=false;$('projects').disabled=$('addProject').disabled=$('vclose').disabled=false
 }
}
$('vault').oncancel=e=>{if(changing)e.preventDefault()}
const db=(action,opts={})=>post('library',{action,pid:project.pid,rev:project.rev,...opts})
const confirmed=async()=>!isPrivate?await flush40().then(()=>true):!($('q').value.trim()||list.some(t=>t.turns.length||t.att||t.draft))||await dogAsk('切换项目会清空本窗口的临时对话和草稿。确认继续？')
function clean(){stop5();window.speechSynthesis?.cancel();clearDesk();$('sumText').value='';list=[];active=null;$('q').value='';fresh()}
function refreshHeader(){
 $('project').textContent=project.pid?project.title+(project.text?' · 有记忆':''):isPrivate?'临时对话':'日常对话'
}
async function switchProject(pid,clear=false){
 const next=pid?await db('open',{pid}):{pid:''}
 const re=clear||next.pid!==project.pid||next.rev!==project.rev||isPrivate
 if(re){if(!clear&&next.pid!==project.pid)await flush40(); reset40();isPrivate=false}
 project=next;if(re)await restore40();refreshHeader();update()
 const projects=(await db('projects')).projects
 $('projects').replaceChildren(new Option('日常对话',''),...projects.map(o=>new Option(o.title,o.id)))
 $('projects').value=project.pid
 $('tempInfo').hidden=!!project.pid;$('vbody').hidden=!project.pid
 $('query').value='';$('hits').replaceChildren();$('docs').replaceChildren()
 $('memo').value=project.text||'';$('approve').checked=false;$('remember').disabled=true
 for(const doc of project.docs||[]){
  let item=element('div','docitem'),describe=element('div')
  describe.append(element('b','',doc.name),element('small','',doc.stamp+'  ·  '+doc.digest))
  describe.tabIndex=0;describe.title='查看原文快照';describe.onclick=()=>showSource40(doc.id,0);item.append(describe,button('移除快照','delete',guarded(async()=>{
   await flush40();if(!await dogAsk('仅移除本项目中的资料快照及其历史版本，原文件不变。确认移除 '+doc.name+'？'))return
   await db('remove',{approved:true,doc:doc.id});await switchProject(project.pid,true);vaultNote('已移除所选快照。')
  }),'icon'))
  $('docs').append(item)
 }
 if(project.pid&&!project.docs.length)$('docs').append(element('p','','还没有资料，请先导入本地文件。'))
}
function tab(memory){
 memoryTab=memory;$('vt').textContent=memory?'长期记忆':'项目知识库'
 $('mem').hidden=!memory;$('kb').hidden=memory;$('switchtab').textContent=memory?'转到项目知识库':'转到长期记忆'
 vaultNote('')
}
function openVault(memory){return guarded(async()=>{
 if(work||reading||recording||running40||jobs40.some(j=>!j.ended))return note('请先完成或取消待处理的任务。')
 $('vbody').hidden=true;$('tempInfo').hidden=true;$('projects').replaceChildren()
 $('hits').replaceChildren();$('docs').replaceChildren();$('query').value='';$('memo').value=''
 $('vault').showModal();tab(memory)
 const v=await db('projects')
 if(project.pid&&!v.projects.some(p=>p.id===project.pid)){await switchProject('',true);vaultNote('原项目已移除。');return}
 if(!isPrivate)await switchProject(project.pid);else{$('projects').replaceChildren(new Option('临时对话',''),...v.projects.map(o=>new Option(o.title,o.id)));$('tempInfo').hidden=false}
})}
$('project').onclick=$('library').onclick=openVault(false);$('memory').onclick=openVault(true)
$('vclose').onclick=()=>$('vault').close()
$('switchtab').onclick=()=>tab(!memoryTab)
$('addProject').onclick=guarded(async()=>{
 const title=(await dogAsk('给项目取一个简短的名称（最多 30 字）',true))?.trim()
 if(!title||!(await confirmed()))return
 const r=await db('create',{title});await switchProject(r.pid,true);vaultNote('项目已建立。')
})
$('projects').onchange=guarded(async()=>{
 const wanted=$('projects').value
 $('projects').value=project.pid
 if(!(await confirmed()))return
 await switchProject(wanted,true);vaultNote('已切换，当前仅使用所选项目。')
})
$('dropProject').onclick=guarded(async()=>{
 if(!await dogAsk('移除项目「'+project.title+'」、历史对话、全部资料、版本和记忆？此操作无法撤销，原文件不变。'))return
 if(await dogAsk('再次输入完整项目名称以确认移除',true)!==project.title)return
 await flush40();await db('drop',{approved:true});await switchProject('',true);vaultNote('已移除该项目。')
})
$('import').onclick=()=>$('docfile').click()
$('docfile').onchange=guarded(async()=>{
 const f=$('docfile').files[0];$('docfile').value=''
 if(!f||!project.pid)return
 if(f.size>20*1048576)return vaultNote('单个文件最多 20 MiB。')
 if(!await dogAsk('将 '+f.name+' 的可提取文字保存到「'+project.title+'」。入库后会开始新会话，当前临时对话会清空。确认导入？'))return
 const before=project.pid
 vaultNote('正在读取文字并保存在本机…')
 const v=await post('store',f,{'X-Project':before,'X-Revision':project.rev,'X-Name':encodeURIComponent(f.name)})
 await switchProject(before,true);vaultNote(v.message)
})
$('find').onclick=guarded(async()=>{
 const pid=project.pid,rev=project.rev
 $('hits').replaceChildren()
 const hits=(await post('search4',{pid,rev,q:$('query').value,retrieval:$('how').value})).hits
 if(project.pid!==pid||project.rev!==rev)return
 for(const hit of hits){
  const article=element('article'),desc=hit.info+' · '+hit.date
  article.append(element('b','',hit.name+'  ·  '+desc),element('p','',hit.text),
   button('查看原段','book',()=>showSource40(hit.doc,hit.i)),button('引用这段','file',()=>{
    if(pid!==project.pid||rev!==project.rev)return
    active.att={name:hit.name,text:hit.text,info:desc,ref:{doc:hit.doc,i:hit.i}}
    resetScope();active.deep=false
    $('vault').close();redraw();update();$('q').focus();note('已附原文快照，后续提问继续使用这段材料。')
   }))
  $('hits').append(article)
 }
 vaultNote(hits.length?'显示 '+hits.length+' 条，最多 12 条。':'未找到全部关键词同时出现的段落。')
})
$('query').onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)$('find').click()}
$('readmemo').onclick=()=>$('memfile').click()
function disarm(){$('approve').checked=false;$('remember').disabled=true}
$('memo').oninput=disarm
$('memfile').onchange=guarded(async()=>{
 const f=$('memfile').files[0];$('memfile').value=''
 if(!f)return
 if(f.size>8192)return vaultNote('请导入不超过 600 字的短记忆。')
 const text=new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer()).trim()
 if(!text||text.length>600)return vaultNote('请保留 1 至 600 字。')
 $('memo').value=text;disarm();vaultNote('已读入草稿，尚未保存。')
})
$('approve').onchange=()=>{$('remember').disabled=!$('approve').checked}
$('remember').onclick=guarded(async()=>{
 if(!$('approve').checked||!project.pid||!$('memo').value.trim())return vaultNote('请填写内容并确认。')
 if(!await dogAsk('确认替换「'+project.title+'」的项目记忆并隔开旧上下文？下次进入此项目会自动使用。'))return
 await flush40();await db('remember',{approved:true,text:$('memo').value});await switchProject(project.pid,true);vaultNote('已保存本项目记忆。')
})
$('forget').onclick=guarded(async()=>{
 if(!await dogAsk('确认清除「'+project.title+'」的项目记忆，并隔开旧上下文？'))return
 await flush40();await db('forget',{approved:true});await switchProject(project.pid,true);vaultNote('已清除记忆。')
})

$('derive').onclick=guarded(async()=>{
 const text=active.turns.filter(t=>t.ok).map(t=>t.q).join('\n').slice(-3500)
 if(!text)return vaultNote('在当前项目的对话中说出希望长期沿用的偏好，再回来归纳。')
 vaultNote('模型正在整理你说过的偏好…')
 const r=await post('propose',{pid:project.pid,rev:project.rev,text})
 $('memo').value=r.draft;disarm();vaultNote('已生成草稿。核对后，勾选并确认保存。')
})
$('cacheClear').onclick=guarded(async()=>{
 if(!await dogAsk('清理「'+project.title+'」的转写和选图缓存？文档与记忆保留。'))return
 const x=await post('clearcache',{pid:project.pid,rev:project.rev,approved:true});vaultNote(x.text)
})

const recipes={
 '邮件通知':'根据以下要点起草邮件，写明主题，保留时间和请求，结尾礼貌。',
 '周报总结':'根据材料写简短周报，分为已完成、困难和下一步。保留日期和数字。',
 '会议纪要':'提取决定和待办，写明负责人、日期和依据。未说明的标为待定。',
 '改稿润色':'修正错字和语病，简化措辞，保留原意和数据。',
 '中英翻译':'翻译成另一种语言（中英互译），保留术语、单位和专有名称。',
 'Excel 公式':'写出可粘贴的 Excel 公式，解释列和引用范围。',
 'PPT 提纲':'按页整理汇报。每页第一行写标题，再列至多五行要点。页间用单独一行 --- 分隔。',
 '提取明细':'提取事项与数据，按制表符分列，首行列名。只输出表格内容。',
 '截图识字':'逐行识别图中文字，保留数字、单位和表头，辨认困难处标记为待确认。'}
for(const [k,t] of Object.entries(recipes)){
 const b=element('button','',k);b.onclick=()=>{if(work)return;$('q').value=t+'\n'+$('q').value;$('desk').close();update();$('q').focus()};$('presets').append(b)
}
function clearDesk(){
 $('batchFiles').value='';$('batchList').textContent=$('officeMsg').textContent=$('needle').value=$('found').value=''
 $('batchAct').hidden=$('found').hidden=true
}
$('office').onclick=()=>{if(!work&&!reading&&!recording)$('desk').showModal()}
$('deskClose').onclick=()=>$('desk').close()
$('desk').onclose=clearDesk
$('batchChoose').onclick=()=>$('batchFiles').click()
function invalidateOffice(){$('batchAct').hidden=$('found').hidden=true;$('found').value=''}
$('needle').oninput=invalidateOffice
$('batchFiles').onchange=()=>{invalidateOffice();$('batchList').textContent=Array.from($('batchFiles').files).map(f=>f.name).join('  /  ')}
function batch(op){return async()=>{
 if(reading)return
 let files=Array.from($('batchFiles').files),needle=$('needle').value.trim()
 const msg=x=>$('officeMsg').textContent=x
 invalidateOffice()
 if(files.length<1||files.length>12||files.some(f=>f.size>20971520))return msg('请选择 1 至 12 份文件，每份限 20 MiB。')
 if(op==='stats'&&files.length!==1)return msg('统计时请只选择一份表格。')
 if(op==='diff'&&files.length!==2)return msg('对比时请选两份文件。')
 reading=true
 const dlg=$('desk');dlg.oncancel=e=>e.preventDefault();dlg.inert=true
 try{
  let parts=[],seen=new Map()
  for(const file of files){
   msg('读取 '+file.name)
   const r=await post('office',file,{'X-Type':'.'+file.name.split('.').pop().toLowerCase(),'X-Op':op,'X-Word':encodeURIComponent(needle)})
   if(op==='diff')parts.push(r.text)
   else if(op==='stats')parts.push(r.text)
   else{
    parts.push(file.name+'\n'+(seen.has(r.key)?'与 '+seen.get(r.key)+' 内容相同':r.text.slice(0,2800)||'所读范围没有匹配文字。')+(r.text.length>2800?' …〔节选〕':''))
    seen.set(r.key,file.name)
   }
  }
  let answer=op==='diff'?(await post('diff',{a:parts[0],b:parts[1]})).text:parts.join('\n\n')
  $('found').value=answer;$('batchAct').hidden=$('found').hidden=false
  msg((op==='stats'?'首张可见表，首行列名，最多 2000 条、32 列。含隐藏行列，公式按保存值。':op==='diff'?'按所选顺序逐行比较，减号为第一份，加号为第二份。最多显示 200 行差异。':'PDF 前 60 页，最多 3000 段，按读取范围匹配。')+(answer.length>4000?' 超出 4000 字时可导出，缩小范围后再提问。':''))
 }catch(e){msg(err(e))}finally{reading=false;dlg.inert=false;dlg.oncancel=null}
}}
$('statistics').onclick=batch('stats');$('compare').onclick=batch('diff');$('lookup').onclick=batch('lookup')
$('adopt').onclick=()=>{
 let t=$('found').value
 if(!t||t.length>4000)return $('officeMsg').textContent='请缩小到 4000 字以内。'
 active.att={name:'办公摘录',info:'所选文件',text:t};resetScope();$('desk').close();redraw();update();$('q').focus()
}
function download(bytes,label){
 const u=URL.createObjectURL(new Blob([bytes])),a=element('a')
 a.href=u;a.download='小狗助手-'+Date.now()+'.'+label;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),15000)
}
function exportText(t){$('outText').value=t;$('expMsg').textContent='';$('export').showModal()}
$('saveData').onclick=()=>exportText($('found').value)
$('expClose').onclick=()=>$('export').close()
$('export').onclose=()=>{$('outText').value=''}
for(const [id,fmt] of Object.entries({saveDoc:'docx',saveXls:'xlsx',savePpt:'pptx',saveTxt:'txt'}))$(id).onclick=async()=>{
 const text=$('outText').value
 if(!text.trim())return
 try{
  if(fmt==='txt')download('\ufeff'+text,fmt)
  else{const r=await post('export',{text,fmt});download(Uint8Array.from(atob(r.data),v=>v.charCodeAt(0)),fmt)}
  $('expMsg').textContent='已交给浏览器下载，请查看下载目录。'
 }catch(e){$('expMsg').textContent=err(e)}
}
function addTools(tools,t){
 tools.append(button('导出','file',()=>exportText(t.answer)),button('朗读','voice',async()=>{
  if(player5&&!player5.paused){stop5();return}
  const s=window.speechSynthesis
  if(s?.speaking){s.cancel();return}
  const res=await post('tts4',{auto:true,reply:true,text:t.answer.slice(0,3000),...scope40()})
  if(res.data){await play5(res.data);note(res.name+' · 再点一次停止。');return}
  if(!s)return note('浏览器没有提供本地朗读。')
  if(s.speaking){s.cancel();return}
  const v=s.getVoices().find(v=>v.localService&&/^zh/i.test(v.lang))
  if(!v)return note('尚未找到本机中文语音，请稍后再试或检查 Windows 语音设置。')
  const u=new SpeechSynthesisUtterance(t.answer.slice(0,3000));u.voice=v;u.lang=v.lang;s.speak(u);note('使用本机中文语音朗读前 3000 字。再点一次可停止。')
 }))
 if(t.srt)tools.append(button('字幕 SRT','file',()=>download('\ufeff'+t.srt,'srt')))
}
window.speechSynthesis?.getVoices()
let recording=null
$('mic').onclick=async()=>{
 if(recording){if(recording.state==='recording')recording.stop();return}
 if(reading||work||active.att)return note('请先完成当前任务或移除附件。')
 if(!await dogAsk('开始口述？允许麦克风后录音，最长 30 秒。再点一次结束，录音交给已分配的语音模型转写。'))return
 let stream
 try{
  const thread=active
  stream=await navigator.mediaDevices.getUserMedia({audio:true})
  if(active!==thread||work||reading||document.querySelector('dialog[open]')){stream.getTracks().forEach(x=>x.stop());return}
  const r=new MediaRecorder(stream,{mimeType:'audio/webm'}),parts=[]
  recording=r;r.ondataavailable=e=>parts.push(e.data)
  r.onstop=()=>{
   stream.getTracks().forEach(t=>t.stop());recording=null;$('mic').classList.remove('live')
   if(active===thread&&!work&&!reading&&!active.att&&!document.querySelector('dialog[open]')){openFile(new File(parts,['口述录音.webm']));if(active.att){active.att.video=false;active.att.info='口述';active.att.mode='audio';$('mode').value='audio';update();note('直接发送转写，或先写下整理要求。')}}
  }
  r.start();$('mic').classList.add('live');note('正在录音，再点麦克风结束。');setTimeout(()=>{if(r.state==='recording')r.stop()},30000)
 }catch{stream?.getTracks().forEach(t=>t.stop());recording=null;note('麦克风未启用。可改选已有的录音文件。')}
}
window.addEventListener('pagehide',()=>{recording?.stream.getTracks().forEach(t=>t.stop());window.speechSynthesis?.cancel()})
$('ctx').onchange=()=>{active.ctx=Number($('ctx').value);msg5('当前对话使用 GGUF 文件时采用 '+(active.ctx/1024)+'K 上下文。')}
$('think').onchange=()=>{active.think=$('think').checked;note(active.think?'在支持思考的模型上启用。':'已关闭本对话的思考模式。')}
$('bench').onclick=async()=>{
 if(work||reading||!await dogAsk('空闲时用日常对话模型 测一次简短的文字任务？会加载模型。'))return
 $('bench').disabled=true;$('benchMsg').textContent='测速中…'
 try{$('benchMsg').textContent=(await post('bench',{ctx:active.ctx||8192})).text}catch(e){$('benchMsg').textContent=err(e)}finally{$('bench').disabled=false}
}

$('agent').onclick=async()=>{if(work||recording||reading)return
 $('agentBox').showModal()
 $('agentState').textContent='连接使用程序的当前位置。移动程序后请更新配置。'
 await $('agentSelect').onchange()
}
$('agentClose').onclick=()=>$('agentBox').close()
$('agentCopy').onclick=async()=>{try{await navigator.clipboard.writeText($('agentText').textContent);$('agentState').textContent='已复制。'}catch{$('agentState').textContent='请选中上面的指令，按 Ctrl + C。'}}

const presets31=[
 ['DeepSeek','https://api.deepseek.com','chat'],['MiniMax','https://api.minimax.cn/v1','chat'],['OpenAI','https://api.openai.com/v1','chat'],['OpenAI Responses','https://api.openai.com/v1','responses'],['Anthropic','https://api.anthropic.com/v1','messages'],['通义千问 · 北京','https://dashscope.aliyuncs.com/compatible-mode/v1','chat'],['腾讯云 TokenHub','https://tokenhub.tencentmaas.com/v1','chat'],['Ollama','http://127.0.0.1:11434/v1','chat'],['LM Studio','http://127.0.0.1:1234/v1','chat'],['自定义兼容服务','','chat']]
let saved31=[],editing31=null,pending31=false
function show31(t){$('apiResult').textContent=t}
for(let [i,r] of presets31.entries())$('apiTpl').add(new Option(r[0],i))
function fill31(d,idx=0){
 editing31=d
 $('apiList').value=d?.id||''
 $('apiTpl').value=d?Math.max(0,presets31.findIndex(x=>x[1]===d.base&&x[2]===d.protocol)):idx
 if(d&&!presets31.some(x=>x[1]===d.base&&x[2]===d.protocol))$('apiTpl').value=presets31.length-1
 const v=presets31[idx]
 $('apiName').value=d?.name||v[0];$('apiBase').value=d?.base||v[1];$('apiProto').value=d?.protocol||v[2]
 $('apiVis').checked=!!d?.vision;$('apiSpeaker').value=d?.voice||'';proto5()
 $('apiModel').value=d?.model||'';$('apiKey').value=''
 $('apiKey').placeholder=d?.hasKey?'密钥已保存 · 留空沿用，填写可替换':'本机未开启鉴权时可留空'
 $('apiCatalog').replaceChildren(new Option('返回的型号',''))
 $('apiDelete').hidden=!d
 show31(d?'每次使用前预览发送内容。密钥由当前 Windows 账户加密保存。':'输入基础地址与密钥。测试或获取型号时先保存设置，再查询服务目录。')
}
async function refresh31(id){
 saved31=(await post('profiles',{op:'list'})).rows.filter(x=>!x.file)
 $('apiList').replaceChildren(new Option('新服务',''),...saved31.map(r=>new Option(id5(r),r.id)))
 fill31(id===false?null:saved31.find(r=>r.id===id)||saved31[0])
}
function busy31(fn){return async()=>{
 if(pending31||work)return
 pending31=true
 const panel=$('services')
 try{await fn()}catch(e){show31(err(e))}finally{pending31=false}
}}
$('services').oncancel=e=>{if(pending31)e.preventDefault()}
$('apiOpen').onclick=busy31(async()=>{$('services').showModal();await refresh31(active.api?.id)})
$('apiNew').onclick=()=>{if(!pending31)fill31(null,presets31.length-1)}
$('apiLocal').onclick=()=>{if(!pending31)fill31(null,8)}
$('apiTpl').onchange=()=>fill31(null,Number($('apiTpl').value))
$('apiList').onchange=()=>fill31(saved31.find(s=>s.id===$('apiList').value))
$('apiCatalog').onchange=()=>{if($('apiCatalog').value)$('apiModel').value=$('apiCatalog').value}
$('apiClose').onclick=()=>{if(!pending31)$('services').close()}
$('services').onclose=()=>{$('apiKey').value='';if($('center5').open)open5('more')}
async function persist31(){
 const old=editing31
 let r=await post('profiles',{op:'save',vision:$('apiVis').checked&&!$('apiVisBox').hidden,voice:$('apiSpeaker').value,id:old?.id,version:old?.version,base:$('apiBase').value,name:$('apiName').value,key:$('apiKey').value,protocol:$('apiProto').value,model:$('apiModel').value})
 for(const thread of list)if(thread.api?.id===r.id){thread.api=null;thread.custom=''}
 $('apiKey').value='';await refresh31(r.id);update();show31('已保存。在“模型中心 → 按任务分配”选择用途。编辑已分配的条目后，请重新核对分配。')
 return r
}
$('apiSave').onclick=busy31(persist31)
$('apiUse').onclick=busy31(async()=>{
 if(!$('apiModel').value.trim())return show31('请选择可用型号或手动填写模型 ID。')
 let r=await persist31()
 active.deep=false;active.custom='';active.api=r
 $('services').close();$('center5').close();update();note('当前对话使用 '+r.name+' · '+r.model+'。每次发送前会先预览。')
})
$('apiDelete').onclick=busy31(async()=>{
 const d=editing31
 if(!d||!await dogAsk('移除 '+d.name+' 和已保存的密钥？关联任务将等待重新分配。'))return
 await post('profiles',{id:d.id,version:d.version,op:'drop',confirmed:true})
 for(const t of list)if(t.api?.id===d.id)t.api=null
 await refresh31();update();show31('已移除该服务与密钥。')
})
async function probe31(op){
 if(!await dogAsk('保存当前配置，使用该服务的密钥查询型号目录？\n'+$('apiBase').value.trim()+'\n只查询目录，聊天内容留在本机。'))return
 let r=await persist31();show31('正在查询型号目录…')
 let {models,count}=await post('profiles',{op,id:r.id,version:r.version,confirmed:true})
 $('apiCatalog').replaceChildren(new Option('选择型号（'+count+'）',''),...models.map(x=>new Option(x,x)))
 show31('目录连接成功，共 '+count+' 个型号。可从列表选择或手填模型 ID。实际权限以调用结果为准。')
}
$('apiTest').onclick=busy31(()=>probe31('test'))
$('apiModels').onclick=busy31(()=>probe31('listModels'))
function preview31(v,signal){
 return new Promise(resolve=>{
  const d=$('confirm31'),dest=$('dest31'),e=$('what31'),r=v.provider
  dest.textContent=r.name+'  ·  '+r.model+'\n'+r.base+'  ·  '+r.protocol
  e.replaceChildren()
  const sensitive=/(?:\b1[3-9]\d{9}\b|\b\d{17}[\dxX]\b|Bearer\s+\S+|sk-[\w-]{10,}|密码|口令|secret|密钥|[\w.-]+@[\w.-]+\.[a-z]+)/i.test(JSON.stringify(v.messages))
  e.append(element('div','warn40',(sensitive?'发现可能的私人信息或凭据，请核对。 ':'')+(v.estimate||'')))
  for(let [role,text] of v.messages)e.append(element('b','',({user:'本次内容',assistant:'之前的回答',audio:'音频',voice:'朗读设置',embed:'向量输入'})[role]||role),element('div','out31',text))
  if(v.pic){let img=document.createElement('img');img.style.maxHeight='32vh';img.src='data:image/jpeg;base64,'+v.pic;img.alt='本次发送的图片';e.append(img)}
  let wav5
  if(v.audio){const au=document.createElement('audio');au.controls=true;wav5=URL.createObjectURL(new Blob([bytes40(v.audio)],{type:'audio/wav'}));au.src=wav5;e.append(au)}
  d.returnValue=''
  $('go31').disabled=true
  const unlock=setTimeout(()=>{$('go31').disabled=false},280)
  $('go31').onclick=()=>d.close('ok');$('keep31').onclick=()=>d.close('no')
  const stop=()=>{if(d.open)d.close('no')}
  signal.addEventListener('abort',stop,{once:true})
  d.onclose=()=>{clearTimeout(unlock);if(wav5)URL.revokeObjectURL(wav5);signal.removeEventListener('abort',stop);e.replaceChildren();dest.textContent='';resolve(d.returnValue==='ok')}
  d.showModal();e.scrollTop=0;$('keep31').focus()
 })
}
async function launch51(){
 if(work||reading)return
 const inCenter=$('center5').open,out=inCenter?msg5:note
 $('openOllama').disabled=$('launch5').disabled=true
 out('正在打开 Ollama…')
 try{out((await query5('openOllama',{confirmed:true})).text)}catch(e){out(err(e))}
 finally{$('openOllama').disabled=$('launch5').disabled=false}
}
$('openOllama').onclick=$('launch5').onclick=launch51

$('agentSelect').onchange=async()=>{try{
 const r=await post('agent-profile',{client:$('agentSelect').value})
 $('agtSource').value=r.config;$('agentText').textContent=r.prompt
}catch(e){$('agentState').textContent=err(e)}}
$('agtCopy').onclick=async()=>{try{await navigator.clipboard.writeText($('agtSource').value);$('agentState').textContent='已复制连接器配置。'}catch{$('agtSource').select();$('agentState').textContent='按 Ctrl + C 复制。'}}

$('samples31').onclick=()=>{if(!work){$('examples31').showModal();$('demoState').textContent=''}}
$('samplesClose').onclick=()=>$('examples31').close()
$('dSample').onclick=async()=>{
 try{
  let name=$('pickDemo').value,r=await post('sampledata',{name}),a=document.createElement('a')
  let url=URL.createObjectURL(new Blob([Uint8Array.from(atob(r.data),c=>c.charCodeAt(0))],{type:'application/octet-stream'}))
  a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),15000)
  $('demoState').textContent='已发起保存。请在浏览器下载列表或选定的文件夹里找 '+name+'。'
 }catch(e){$('demoState').textContent=err(e)}
}

let fourReady=false,isPrivate=!!popupTicket||sessionStorage.getItem('private40')==='yes',agent40=false,saver40=Promise.resolve(),saveTimer40,saveFailed=false
const gen40=()=>crypto.randomUUID().replaceAll('-','')
const scope40=()=>({pid:project.pid||'',rev:project.rev||0})
function show40(k){if(!$(k).open)$(k).showModal()}
function issue40(e){note(err(e))}
function schedule40(){clearTimeout(saveTimer40);if(!isPrivate&&fourReady)saveTimer40=setTimeout(()=>save40(active),420)}
function save40(t){
 if(!t||isPrivate||!fourReady||t.deleted||t.fake)return saver40
 if(t===active)t.draft=$('q').value
 if(!t.stamp&&!t.draft&&!t.turns.length&&!t.pinned&&!t.star&&t.name==='新对话')return saver40
 const item={...t,turns:t.turns.filter(x=>x.answer).map(({pic,...x})=>x)}
 for(let key of ['att','api','voiceDraft','custom','customVision','sig','revision','stamp','kb'])delete item[key]
 const scope=scope40(),sig=JSON.stringify(item)
 if(t.sig===sig)return saver40
 t.sig=sig
 saver40=saver40.then(async()=>{
  if(t.deleted)return
  const r=await post('history4',{op:'save',...scope,stamp:t.stamp||0,item:JSON.parse(sig)})
  t.stamp=r.stamp;t.revision=scope.rev;saveFailed=false
 }).catch(e=>{t.sig='';saveFailed=true;note('保存失败 · '+err(e))})
 return saver40
}
async function flush40(){clearTimeout(saveTimer40);await save40(active);if(saveFailed)throw Error('有未保存的对话，请先导出。')}
function reset40(){stop5();
 fourReady=false;clearTimeout(saveTimer40)
 window.speechSynthesis?.cancel();clearDesk();$('sumText').value='';$('outText').value='';$('search').value='';$('how').value='smart';$('filter40').value='live'
 $('conversation').replaceChildren();list=[];active=null;$('q').value=''
 if(typeof clearJobs40==='function')clearJobs40()
}
async function restore40(){
 const state=scope40()
 list=isPrivate?[]:(await post('history4',{op:'list',...state})).rows
 for(const t of list){
  if(t.revision!==state.rev){t.cut=t.originalCut=t.turns.length;t.summary='';t.stale=true}
  t.att=null;t.api=null;t.kb=false
 }
 const t=list.find(x=>!x.archived)
 if(t)select(t);else fresh()
 fourReady=true;refreshHeader();redraw();update()
 if(t?.stale)note('已更新资料。上次记录留作查阅，这次从新上下文开始。')
}
function sync40(){
 sessionStorage.setItem('private40',isPrivate?'yes':'no');$('private').classList.toggle('incog',isPrivate)
 $('private').replaceChildren(glyph('lock'),isPrivate?'临时对话 · 返回日常':'本地保存 · 切至临时')
 $('whole').hidden=!active.att?.media
 $('whole').disabled=!!work
 const all=active.turns.slice(active.cut||0).filter(x=>x.ok),hist=all.map(x=>x.q+x.answer).join('\n'),q=$('q').value
 const visible=hist+(active.summary||'')+(active.att?.text||'')+q
 const tokenN=Math.ceil((visible.match(/[\u3400-\u9fff]|[a-zA-Z0-9_]{1,4}|[^\s\w]/g)||[]).length*1.12)
 const limit=active.ctx||8192,percent=Math.round(tokenN*100/limit),meter=$('meter40')
 meter.replaceChildren()
 if(active.turns.length||q||active.att){
  meter.append(element('span','',active.api?.file?'文字估算 '+tokenN+' / '+(limit/1024)+'K · '+percent+'%':'文字估算 '+tokenN+' Token'))
  if(all.length>7||hist.length>(active.att?900:3100)||active.api?.file&&percent>=75)meter.append(button('前文较长，建议压缩','memo',compact))
  if(active.stale)meter.append(element('span','','早期记录仅供查阅'))
 }else meter.textContent=isPrivate?'临时对话 · 关闭即清空':project.pid?'仅在当前项目保存':'对话保存在此 Windows 账户下'
 meter.title='按可见文字估算。发送时另有历史条数和字数上限，实际用量以模型返回值为准。'
 if(!work)schedule40()
}
function format(node,txt){
 node.replaceChildren()
 const inline=(e,line)=>{
  const snippets=line.split(/(\$[^$\n]{1,250}\$|\\\(.{1,240}?\\\))/g)
  for(let part of snippets){
   if((part.startsWith('$')&&part.endsWith('$')&&part.length>2)||part.startsWith('\\(')){
    let expr=part.startsWith('$')?part.slice(1,-1):part.slice(2,-2)
    const M=(tag,v)=>{const n=document.createElementNS('http://www.w3.org/1998/Math/MathML',tag);if(v)n.textContent=v;return n},math=M('math')
    expr=expr.replace(/\\(alpha|beta|gamma|pi|times|sum|le|ge|pm|infty|Delta|mu|theta)/g,(a,k)=>({alpha:'α',beta:'β',gamma:'γ',pi:'π',times:'×',sum:'∑',le:'≤',ge:'≥',pm:'±',infty:'∞',Delta:'Δ',mu:'μ',theta:'θ'}[k]))
    for(let v of expr.match(/\\frac\{[^{}]+\}\{[^{}]+\}|\\sqrt\{[^{}]+\}|[\^_](?:\{[^{}]+\}|.)|\d+(?:\.\d+)?|./gu)||[]){
     if(v.startsWith('\\frac{')){let f=M('mfrac');for(let m of v.matchAll(/\{([^{}]+)\}/g))f.append(M('mtext',m[1]));math.append(f)}
     else if(v.startsWith('\\sqrt{')){let f=M('msqrt');f.append(M('mtext',v.slice(6,-1)));math.append(f)}
     else if((v[0]==='^'||v[0]==='_')&&math.lastChild&&v.length>1){let f=M(v[0]==='^'?'msup':'msub');f.append(math.lastChild,M('mtext',v.slice(1).replace(/[{}]/g,'')));math.append(f)}
     else math.append(M(/\d/.test(v)?'mn':/[a-zA-Z]/.test(v)?'mi':'mo',v))
    }
    math.title=expr;e.append(math)
   }else{const tmp=element('span');plain40(tmp,part);e.append(tmp)}
  }
 }
 if(txt.length>45000){node.textContent=txt;return}
 for(const [n,b] of txt.split('\x60\x60\x60').entries()){
  if(n%2){const pre=element('pre');for(const t of b.split(/(\b(?:function|return|def|import|from|for|else|if|var|let|const|class|True|False|None|print|async|await)\b|"[^"\n]*"|'[^'\n]*')/g))pre.append(/^(function|return|def|import|from|for|else|if|var|let|const|class|True|False|None|print|async|await)$/.test(t)?element('span','kw',t):/^["']/.test(t)?element('span','code40',t):document.createTextNode(t));node.append(pre);continue}
  const lines=b.split('\n')
  for(let i=0;i<lines.length;i++){
   const line=lines[i]
   if(line.includes('|')&&/^\s*\|?[: \-|]+\|[: \-|]*$/.test(lines[i+1]||'')){
    let table=element('table');let head=true
    while(i<lines.length&&lines[i].includes('|')){
     const tr=element('tr')
     for(let val of lines[i].trim().replace(/^\||\|$/g,'').split('|')){let cell=element(head?'th':'td');inline(cell,val.trim());tr.append(cell)}
     table.append(tr);i+=head?2:1;head=false
    }
    i--;node.append(table);continue
   }
   const row=element(/^#{1,2} /.test(line)?'h3':/^#{3,5} /.test(line)?'h4':'div','line4')
   inline(row,line.replace(/^#{1,5} /,'').replace(/^\s*[-*] /,'• '));node.append(row)
  }
 }
}
function turnTools40(tools,t,text){
 function replay(edit){
  if(work||reading||running40)return
  let idx=active.turns.indexOf(t)
  if(active.att||t.file||t.source||active.stale||active.kb||idx<(active.cut||0)){
   $('q').value=t.q;update();$('q').focus();note('已还原提问，请核对项目资料或重新附上当前文件后发送。');return
  }
  const original=active,copy={id:gen40(),stamp:0,name:(original.name+' · 新版本').slice(0,48),turns:original.turns.slice(0,idx),draft:t.q,ctx:active.ctx,summary:active.summary,cut:active.cut,api:active.api,custom:active.custom,customVision:active.customVision}
  list.unshift(copy);select(copy);if(!edit)send();else $('q').focus()
 }
 tools.append(button('编辑提问','write',()=>replay(true)),button('重试','auto',()=>replay(false)))
 if(!t.ok)return
 const cite=button('引用','memo',()=>{if(work)return;const sel=window.getSelection(),chunk=sel?.anchorNode&&text.contains(sel.anchorNode)?sel.toString():'';const str=chunk||t.answer
  $('q').value='引用「'+str.slice(0,1100)+'」\n'+$('q').value;update();$('q').focus()})
 cite.onmousedown=e=>e.preventDefault();tools.append(cite)
 if(t.source&&project.pid)tools.append(button('定位原段','book',async()=>{
  const doc=project.docs.find(d=>t.source.includes(d.name)&&t.source.includes(d.digest))
  if(doc)await showSource40(doc.id,null,t.source);else note('资料版本已变化，请在知识库中查看历史。')
 }))
}
$('manage').onclick=()=>{
 if(work)return
 $('nickname').value=active.name;$('category').value=active.group||''
 for(let [k,f] of [['pin','pinned'],['star','star'],['arch','archived']])$(k).checked=!!active[f]
 show40('threadDialog')
}
$('change40').onclick=()=>{
 Object.assign(active,{name:$('nickname').value.trim()||'新对话',group:$('category').value.trim(),pinned:$('pin').checked,star:$('star').checked,archived:$('arch').checked})
 $('filter40').value=active.archived?'archive':'live';redraw();save40(active);$('threadDialog').close()
}
$('filter40').onchange=redraw
$('remove40').onclick=()=>$('clear').click()
$('clear').onclick=async()=>{
 if(work||!await dogAsk('删除当前对话、草稿和压缩摘要？项目资料和记忆会保留。'))return
 try{
  await flush40()
  if(!isPrivate&&active.stamp)await post('history4',{...scope40(),op:'remove',confirmed:true,id:active.id,stamp:active.stamp})
  active.deleted=true;$('threadDialog').close();list=list.filter(t=>t!==active);active=null;$('q').value=''
  if(list.some(x=>!x.archived))select(list.find(x=>!x.archived));else fresh()
 }catch(e){note(err(e))}
}
function docText40(){return '# '+active.name+'\n\n'+active.turns.map(t=>'## 我\n'+t.q+'\n\n## 小狗助手\n'+t.answer+(t.source?'\n\n原文\n'+t.source:'')).join('\n\n')}
$('md40').onclick=()=>download('\ufeff'+docText40(),'md')
$('doc40').onclick=()=>{$('threadDialog').close();exportText(docText40())}
function print40(text){$('paper40').textContent=text;window.print();$('paper40').textContent=''}
$('pdf40').onclick=()=>{$('threadDialog').close();print40(docText40())}
$('private').onclick=async()=>{
 if(work||reading||recording||running40||jobs40.some(j=>!j.ended))return note('请先完成或取消待处理的任务。')
 if(isPrivate&&!await dogAsk('关闭本次临时对话，返回本地保存的日常对话？'))return
 await flush40();reset40();project={pid:''};isPrivate=!isPrivate;await restore40()
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)save40(active)})
window.addEventListener('pagehide',()=>{
 if(fourReady&&!isPrivate&&active&&active.id&&$('q').value&&!work){
  const {api,att,custom,sig,turns,...row}=active
  const body=JSON.stringify({op:'save',...scope40(),item:{...row,turns:turns.map(({pic,...x})=>x),draft:$('q').value},stamp:active.stamp||0})
  if(new Blob([body]).size<58000)fetch('/history4',{method:'POST',headers:{'X-Desk':token},body,keepalive:true}).catch(()=>{})
 }
})



let chosen40=[],result40=null,taskLog=[]
function log40(str){taskLog.unshift(new Date().toLocaleTimeString()+'　'+str);taskLog.length=Math.min(taskLog.length,80);$('joblog').textContent=taskLog.join('\n')}
function plan40(q){
 const op=/公式/.test(q)?'formula':/合并.*PDF|PDF.*合并/i.test(q)?'merge':/表格转|提取.*表格/.test(q)?'table':/拆分/.test(q)?'split':/压缩/.test(q)?'compress':/旋转/.test(q)?'rotate':/选页|提取.*页/.test(q)?'extract':/录音|视频|听写|转写|字幕/.test(q)?'media':/重命名|归类|分类整理/.test(q)?'organize':/填入|排版|替换|改成/.test(q)?'edit':/统计|制图|Excel|清洗|去重|按.+汇总/i.test(q)?'excel':/转.*pdf/i.test(q)?'print':/转.*txt/i.test(q)?'text':/汇总|总结|摘要|报告|纪要|归纳|整理/.test(q)?'summary':'collect'
 if(op==='media')return openLong40(null,q)
 openWork40(op,q)
 if(op==='formula'){
  $('addr40').value=q.match(/(?:[a-zA-Z0-9_]+!)?[A-Za-z]{1,3}\d+:[A-Za-z]{1,3}\d+/)?.[0]||''
  $('func40').value=/平均/.test(q)?'AVERAGE':/最大/.test(q)?'MAX':/最小/.test(q)?'MIN':/个数|计数/.test(q)?'COUNT':'SUM'
 }
 const m=q.match(/按[照]?[「“]?([^，。、\s」”]{1,15}?)[」”]?(?:分组|汇总|统计)(?:[「“]?([^，。、\s」”]{1,14}))?/)
 if(m&&op==='excel'){$('group40').value=m[1];$('value40').value=m[2]||''}
 const r=q.match(/(?:把|将)[「“]?(.{1,60}?)[」”]?(?:改成|替换[成为]|换成)[「“]?(.+?)[」”。]?$/)
 if(r&&op==='edit'){$('old40').value=r[1];$('new40').value=r[2]}
 $('dedup40').checked=/去重|删除重复/.test(q)
 $('style40').checked=/排版/.test(q)
 $('chart40').value=/折线/.test(q)?'line':/散点/.test(q)?'scatter':'bar'
 if(/模板/.test(q)&&op==='edit')$('template40').checked=true
 $('workTitle').textContent='Agent · 核对执行计划'
 $('workMsg').textContent='根据任务选择了“'+$('op40').selectedOptions[0].text+'”。核对文件和参数，预览结果后另存。'
}
function display40(op){
 for(let [id,on] of Object.entries({formula40:op==='formula',exc40:op==='excel',ed40:op==='edit',prefix40:op==='organize',range40:['merge','extract','split','rotate','compress','table'].includes(op),task40:op==='summary'}))$(id).hidden=!on
 $('explain40').textContent=({formula:'选择一份 XLSX。输入范围，留空表名默认首张可见表。核对数据区边界及数值后，生成可复制的公式。',excel:'首行列名。留空统计所有数值列，填写分组时同时填数值列。读取所有可见表，含隐藏行列，公式按已保存结果。清理首尾空格与空行，空白项和异常候选单独列出。',edit:'预览文字差异，保存新副本。统一排版用于普通 Word 正文。填模板时每行输入一个占位词、制表符和对应内容，也可从两列 Excel 粘贴。',collect:'按文件顺序提取文字，可把摘录带回聊天。',summary:'所选模型分段整理，再合并为报告。每批最多 65000 字。',organize:'保留原件。按首段与文件名识别主题，在 ZIP 中按编号、前缀、类别、摘要命名。',table:'适合文字型 PDF 的分栏表格，依照字间距拆列。合并单元格需要核对。',print:'各文件提取文字后依次分页。打印时选“另存为 PDF”，生成一份汇编。',text:'各自提取正文，多份打成 ZIP。'})[op]||'按选择顺序处理页面。留空取全部，单批最多 120 页。输出为页面副本，批注、表单和交互链接将被移除。'
 forgetWork40()
}
function forgetWork40(){result40=null;$('diff40').hidden=true;$('diff40').textContent='';$('workMsg').textContent='';for(let id of ['keepWork','takeWork','undoWork'])$(id).hidden=true}
function clearWork40(){chosen40=[];$('workFiles').value='';$('wfiles').textContent='每批 1–12 份，每份 20 MiB 以内，合计 40 MiB。';forgetWork40()
 for(let key of ['addr40','group40','value40','old40','new40','range40','prefix40','page40','task40'])$(key).value=''
 for(let key of ['style40','template40','dedup40'])$(key).checked=false}
function openWork40(op='excel',q=''){
 if(work||reading)return
 $('desk').close();$('queuePanel').close();clearWork40();$('workTitle').textContent='文件加工 · 另存副本'
 $('op40').value=op;$('task40').value=q;display40(op);show40('workPanel')
}
$('op40').onchange=()=>display40($('op40').value)
$('workPanel').oninput=forgetWork40
$('workPanel').onclose=clearWork40
$('work40').onclick=$('queueWork').onclick=()=>openWork40()
$('pickWork').onclick=()=>$('workFiles').click()
$('workFiles').onchange=()=>{
 chosen40=Array.from($('workFiles').files);$('wfiles').textContent=chosen40.map((f,i)=>(i+1)+'. '+f.name).join('　')
}
async function process40(files,opts){
 if(!files.length||files.length>12||files.some(f=>f.size>20*1048576)||files.reduce((a,f)=>a+f.size,0)>40*1048576)throw Error('每批 1–12 份，每份最多 20 MiB，合计 40 MiB。')
 const meta=new TextEncoder().encode(JSON.stringify({...opts,items:files.map(f=>({name:f.name,size:f.size}))}))
 return post('work4',new Blob([meta,...files]),{'X-Bytes':meta.length})
}
async function attachDoc40(f){
 if(reading||work)return
 reading=true
 try{
 const r=await process40([f],{op:'collect'})
 active.att={info:'本机摘录',text:r.text.slice(0,4000),name:f.name};resetScope();$('picker').value='';redraw();update();note(r.text.length>4000?'已带入前 4000 字。全文整理请用 Agent 多文档报告。':'已加入当前对话。')
 }finally{reading=false}
}
async function merge40(text,q,cb=async()=>{},route=agent40?"agent":"office"){
 if(!text.trim())throw Error('没有可用于汇总的文字。')
 const parts=s=>s.match(/[\s\S]{1,3150}/g)||[]
 let rows=parts(text)
 for(let round=0;round<5;round++){
  const out=[]
  for(let i=0;i<rows.length;i++){
   await cb(i+1,rows.length)
   const lead=rows.length===1?'按要求整理最终结果，保留出处、时间、单位和冲突信息。':'提取与用户要求有关的事实和出处，保留时间与数字，限 320 字。'
   const data=await post('ask4',{...scope40(),route,q:lead+'\n'+q.slice(0,600),text:rows[i]})
   out.push(data.text)
  }
  if(rows.length===1)return out[0]
  const next=parts(out.join('\n'));if(next.length>=rows.length)throw Error('分段摘要过长，请缩小整理范围。')
  rows=next
 }
 throw Error('归纳轮数已达上限。')
}
$('runWork').onclick=async()=>{
 if(reading||work)return
 forgetWork40()
 const op=$('op40').value,panel=$('workPanel'),opts={op:['summary','print'].includes(op)?'collect':op}
 for(let key of ['func','addr','range','group','value','chart','old','new','page','prefix'])opts[key]=$(key+'40').value
 for(let key of ['dedup','style','template'])opts[key]=$(key+'40').checked
 reading=true;panel.inert=true;panel.oncancel=e=>e.preventDefault()
 try{
  $('workMsg').textContent='正在处理 '+chosen40.length+' 份文件…'
  let r=await process40(chosen40,opts)
  if(op==='summary')r.text=await merge40(r.text,$('task40').value||'形成简明汇总报告',async(i,n)=>{$('workMsg').textContent='整理 '+i+' / '+n})
  result40={...r,op};$('diff40').textContent=r.text.slice(0,22000);$('diff40').hidden=false
  $('keepWork').hidden=$('undoWork').hidden=false;$('takeWork').hidden=!r.text
  $('keepWork').textContent=op==='formula'?'复制公式':op==='print'?'打印 / PDF':r.data?'保存副本':'导出结果'
  $('workMsg').textContent=r.text.length>22000?'已显示节选，导出可取完整文本。':'预览已生成，源文件保留。'
  log40($('op40').selectedOptions[0].text+' · '+chosen40.length+' 份，已生成预览')
 }catch(e){$('workMsg').textContent=err(e);log40('文件任务未完成')}
 finally{reading=false;panel.inert=false;panel.oncancel=null}
}
$('undoWork').onclick=()=>{forgetWork40();$('workMsg').textContent='已丢弃本次预览。';log40('已撤销未保存的结果')}
const bytes40=b=>Uint8Array.from(atob(b),v=>v.charCodeAt(0))
$('keepWork').onclick=()=>{
 const r=result40;if(!r)return
 if(r.data)download(bytes40(r.data),r.ext)
 else if(r.op==='formula'){navigator.clipboard.writeText(r.text.split('\n')[0]).then(()=>$('workMsg').textContent='已复制公式。请粘贴在所选数据以外的单元格。')}
 else if(r.op==='print'){
  $('paper40').replaceChildren()
  let rest=r.text
  for(let i=0;i<chosen40.length;i++){
   const name=chosen40[i].name;rest=rest.slice(name.length+1)
   const next=i===chosen40.length-1?-1:rest.indexOf('\n\n'+chosen40[i+1].name+'\n')
   $('paper40').append(element('h2','',name),document.createTextNode(next<0?rest:rest.slice(0,next)))
   rest=next<0?'':rest.slice(next+2)
  }
  window.print();$('paper40').replaceChildren()
 }else if(r.text.length>40000)download('\ufeff'+r.text,'txt');else exportText(r.text)
}
function toChat40(text,name){
 if(work)return;fresh();active.att={name,text:text.slice(0,4000),info:'文本摘录'};resetScope()
 agent40=false;setMode40(false);update();redraw();$('q').focus()
 note(text.length>4000?'已加入前 4000 字，完整内容可在任务中心另存。':'材料已准备好，请继续提问。')
}
$('takeWork').onclick=()=>{const r=result40;if(!r)return;$('workPanel').close();toChat40(r.text,'办公结果')}
async function showSource40(id,i,match=''){
 const r=await post('kb4',{op:'doc',...scope40(),doc:id})
 $('srcHead').textContent=r.name;$('searchSrc').value='';$('srcFoot').replaceChildren()
 const show=()=>{
  $('sourceBody').replaceChildren()
  r.blocks.forEach(([pos,x],k)=>{
   if($('searchSrc').value&&!x.toLowerCase().includes($('searchSrc').value.toLowerCase()))return
   const el=element('article',i===k||match.includes(x)?'marked':'')
   el.append(element('b','',pos),x);$('sourceBody').append(el)
  })
 }
 $('searchSrc').hidden=false;$('searchSrc').oninput=show;show();show40('source40')
 $('sourceBody').querySelector('.marked')?.scrollIntoView({block:'center'})
 if(r.name.toLowerCase().endsWith('.pdf')){
  let open=button('核对原 PDF 页','book',()=>{
   const input=element('input');input.type='file';input.accept='.pdf'
   input.onchange=async()=>{
    const file=input.files[0];if(!file||file.size>20*1048576)return
    if(await digest40(file)!==r.digest){$('srcFoot').textContent='原件版本已经改变，请先更新快照。';return}
    const page=Number(($('sourceBody').querySelector('.marked b')?.textContent||'').match(/\d+/)?.[0]||1)
    const data=await post('read',file,{'X-Type':'.pdf','X-Page':page,'X-Row':1,'X-Picture':'1'})
    const im=element('img');im.src='data:image/jpeg;base64,'+data.pic;im.style.width='100%';$('sourceBody').replaceChildren(im)
   };input.click()
  });$('srcFoot').append(open)
 }
}
async function digest40(file){return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await file.arrayBuffer()))).map(b=>b.toString(16).padStart(2,'0')).join('')}
$('versions').onclick=guarded(async()=>{
 let r=await post('kb4',{op:'versions',...scope40()});$('srcHead').textContent='历史版本 · 仅供对照';$('searchSrc').hidden=true
 $('srcFoot').replaceChildren();$('sourceBody').textContent=r.rows.length?'':'本项目尚无替换记录。'
 for(let x of r.rows){
  let e=element('article');e.append(button(x.name+'　'+x.date+'　'+x.digest,'file',async()=>{
   const old=await post('kb4',{...scope40(),op:'previous',id:x.id});e.textContent=x.name+'　历史快照\n'+old.text
  }));$('sourceBody').append(e)
 }
 show40('source40')
})
$('source40').onclose=()=>{$('sourceBody').replaceChildren();$('srcFoot').replaceChildren();$('searchSrc').oninput=null;$('srcHead').textContent=''}
$('folderBtn').onclick=()=>$('folder').click()
for(const key of ['docfile','folder'])$(key).onchange=guarded(async()=>{
 const files=[...$(key).files];$(key).value=''
 if(!project.pid||!files.length)return
 const ok=files.filter(f=>/\.(pdf|txt|md|docx|pptx|xlsx|csv|jpg|png|jpeg|webp)$/i.test(f.name)&&f.size<=20*1048576&&!f.name.startsWith('~$'))
 if(!ok.length||ok.length>150)return vaultNote('每次选择 1–150 个支持的文件，每份至多 20 MiB。')
 const name=f=>f.webkitRelativePath?f.webkitRelativePath.replaceAll('/',' › '):f.name
 if(!await dogAsk('将 '+ok.length+' 份资料导入「'+project.title+'」？图片将交给本地视觉模型。相同内容跳过，替换前单独核对。未选入 '+(files.length-ok.length)+' 份。\n'+ok.slice(0,6).map(name).join('\n')+(ok.length>6?'\n及其他选定文件':'')))return
 await flush40()
 let n=0,log=[],rev=project.rev
 for(let [i,f] of ok.entries()){
  vaultNote('正在处理 '+(i+1)+' / '+ok.length+'　'+f.name)
  const sendIt=action=>post('put4',f,{'X-Name':encodeURIComponent(name(f)),'X-Project':project.pid,'X-Revision':rev,'X-Action':action,'X-Approve':'yes'})
  try{
   let r=await sendIt('check')
   if(r.conflict){
    if(!await dogAsk(r.message)){log.push(f.name+' 保留已有版本');continue}
    r=await sendIt('replace')
   }
   rev=r.rev
   if(!r.skip)n++
   if(r.skip||ok.length===1)log.push(r.message)
  }catch(e){log.push(f.name+' '+err(e));if(/负载|内存|变更/.test(e.message)){log.push('已暂停，请稍后重选文件夹继续。');break}}
 }
 await switchProject(project.pid,true);vaultNote('本次更新 '+n+' 份。'+log.slice(-4).join('　'))
})



let jobs40=[],running40=false,stop40=false,file40=null,scheduled40=null
const wait40=t=>new Promise(resolve=>setTimeout(resolve,t))
function clearJobs40(){
 clearTimeout(scheduled40);jobs40=[];taskLog=[];file40=null
 $('jobs').replaceChildren();$('joblog').textContent='';$('timeline').replaceChildren()
 $('longTask').value='';$('speakerFolder').value='';$('longLabel').textContent=''
 if($('movie').open)$('movie').close()
}
function openLong40(file,q=''){
 if(work||reading)return
 $('desk').close();$('queuePanel').close();file40=file||null
 $('longTask').value=q||'';$('longLabel').textContent=file?.name||'请添加原始音视频文件。';$('longMsg').textContent=''
 $('lc').checked=false;$('lc').disabled=!project.pid
 $('longMode').value=file&&/\.(mov|mp4|mkv|webm|m4v)$/i.test(file.name)?(/原声|说|核对|讲者|声音/.test(q)?'both':'frames'):'audio'
 $('when40').value='';$('noise').checked=$('dual40').checked=false;$('speakerFolder').value=''
 show40('longPanel')
}
$('whole').onclick=()=>openLong40(active.att?.raw,$('q').value)
$('long40').onclick=$('queueMedia').onclick=()=>openLong40(null)
$('longPick').onclick=()=>$('longFile').click()
$('longFile').onchange=()=>{
 const f=$('longFile').files[0];$('longFile').value='';if(!f)return
 const q=$('longTask').value;openLong40(f,q)
}
function queueStatus(){
 const ui=$('jobs');ui.replaceChildren()
 $('pause40').textContent=stop40?'继续队列':'暂停队列'
 $('queueTip').textContent=jobs40.length?'一次处理一项。暂停或取消将在当前小段结束后生效。关窗前请导出结果。':'目前没有排队任务。可以选择文件加工或按段分析整场录音。'
 for(const item of jobs40){
  const el=element('article'),row=element('div','row40'),p=element('progress');p.max=100;p.value=item.percent
  el.append(element('b','',item.f.name),element('div','',item.state),p)
  if(item.parts.length)row.append(button('查看与定位','search',()=>timeline40(item)))
  if(!item.ended)row.append(button('取消任务','close',async()=>{
    if(await dogAsk('取消这个任务？已经处理的片段仍可查看。')){item.cancel=true;if(!item.now){item.state='已取消';item.ended=true}queueStatus()}
  }))
  if(item.ended&&item.failed)row.append(button('重试','auto',()=>{item.ended=item.cancel=item.failed=false;item.start=Date.now();item.state='等待重试';queueStatus();drain40()}))
  el.append(row);ui.append(el)
 }
}
$('jobopen').onclick=()=>{queueStatus();show40('queuePanel')}
$('pause40').onclick=()=>{stop40=!stop40;queueStatus();if(!stop40)drain40()}
$('wipeJobs').onclick=()=>{jobs40=jobs40.filter(x=>!x.ended);taskLog=[];$('joblog').textContent='';queueStatus()}
$('enqueue').onclick=async()=>{
 if(!file40||file40.size>4*1024**3)return $('longMsg').textContent='请选择 4 GiB 内的文件。'
 if(jobs40.length>=8)return $('longMsg').textContent='队列最多 8 项，请先清除已结束记录。'
 const f=file40,mode=$('longMode').value,dual=$('dual40').checked,speakers=$('speakerFolder').value.trim(),task=$('longTask').value.trim()
 if(mode==='frames'&&(dual||speakers))return $('longMsg').textContent='双语字幕和说话人区分需要原声。'
 if(speakers&&!await dogAsk('只使用可信的本地模型目录。确认加载这两个 ONNX 模型？\n'+speakers))return
 const start=$('when40').value?new Date($('when40').value).getTime():Date.now()
 const entry={plan:(await query5('view')).rev,f,task,mode,speakers,dual,denoise:$('noise').checked,cache:!!project.pid&&$('lc').checked,...scope40(),start,percent:0,parts:[],state:start>Date.now()?'计划开始 '+new Date(start).toLocaleString():'等待处理'}
 jobs40.push(entry);file40=null;$('longPanel').close();$('jobopen').click();drain40()
}
function stamp40(value){
 const v=Math.round(value*1000),z=x=>String(Math.floor(x)).padStart(2,'0')
 return z(v/3600000)+':'+z(v/60000%60)+':'+z(v/1000%60)+','+String(v%1000).padStart(3,'0')
}
function partText40(x){return [stamp40(x.sec).slice(0,8),x.tx,x.other,x.info,x.visual].filter(Boolean).join('\n')}
async function check40(job,what,guard=true){
 while(true){
  if(job.cancel||job.pid!==(project.pid||'')||job.rev!==(project.rev||0))throw Error('任务取消或资料版本已更新。')
  if(!stop40&&!reading&&!work){
   if(!guard)break
   const h=await post('resource4',{brief:true})
   if(!h.wait)break
   job.state='资源忙，稍后自动继续 · CPU '+h.cpu+'% · 可用 '+h.ram+' GiB'
  }else job.state=stop40?'已暂停':'等待前台操作'
  queueStatus();await wait40(2600)
 }
 job.state=what;queueStatus()
}
async function processJob40(j){
 let id,f=j.f
 await check40(j,'准备本地临时分片')
 try{
  id=(await post('long4',{op:'start',pid:j.pid,rev:j.rev,size:f.size,ext:'.'+f.name.split('.').pop().toLowerCase()})).id
  for(let i=0;i<f.size;i+=2097152){
   if(i%33554432===0)await check40(j,'加密读取文件 · '+Math.floor(i/f.size*100)+'%',i>0)
   await post('long4',f.slice(i,i+2097152),{'X-At':String(i),'X-Block':id})
  }
  const r=await post('long4',{op:'length',mode:j.mode,id})
  j.sec=r.seconds;const count=Math.ceil(j.sec/30)
  for(let i=j.parts.length;i<count;i++){
   const start=i*30
   await check40(j,'处理 '+(i+1)+' / '+count+' 段 · '+stamp40(start).slice(0,8))
   const item=await post('long4',{op:'step',plan:j.plan,id,mode:j.mode,start,task:j.task,denoise:j.denoise,speakers:j.speakers,cache:j.cache})
   if(j.dual&&item.tx){
    await check40(j,'翻译第 '+(i+1)+' 段')
    item.other=(await post('ask4',{...scope40(),route:'translate',q:'把中文翻成英文，把英文翻成中文，保留原意，只返回译文。',text:item.tx.slice(0,3950)})).text
   }
   j.parts.push(item);j.percent=Math.round((i+1)/count*95);queueStatus()
  }
  if(j.task&&!/^(只要|仅)?(转写|原文|逐字稿)$/.test(j.task)){
   j.final=await merge40(j.parts.map(partText40).join('\n'),j.task,async(i,n)=>check40(j,'合并摘要 '+i+' / '+n),'audio')
  }
  j.percent=100;j.state='已完成 · '+count+' 段，复用 '+j.parts.filter(x=>x.reuse.length).length+' 段'
 }finally{
  if(id)await post('long4',{op:'close',id}).catch(()=>{})
 }
}
async function drain40(){
 if(running40||stop40)return
 clearTimeout(scheduled40)
 const j=jobs40.find(x=>!x.ended&&x.start<=Date.now())
 if(!j){if(jobs40.some(x=>!x.ended))scheduled40=setTimeout(drain40,2500);return}
 running40=true;j.now=true
 try{await processJob40(j)}
 catch(e){j.state=err(e);j.failed=!j.cancel}
 finally{
  j.ended=true;j.now=false;log40('音视频 · '+j.state);running40=false;queueStatus();setTimeout(drain40,400)
 }
}
function timeline40(j){
 const vid=$('mediaPlayer'),table=$('timeline'),url=URL.createObjectURL(j.f)
 vid.src=url;$('findTime').value=''
 const text=()=>[j.final||'',...j.parts.map(partText40)].join('\n\n').trim()
 function view(){
  const needle=$('findTime').value.trim().toLowerCase();table.replaceChildren()
  if(j.final&&!needle)table.append(element('div','info40',j.final))
  for(const item of j.parts){
   const txt=partText40(item);if(needle&&!txt.toLowerCase().includes(needle))continue
   const b=element('button')
   b.append(element('b','',stamp40(item.sec).slice(0,8)+'　定位原片'),txt.split('\n').slice(1).join('\n'))
   b.onclick=()=>{vid.currentTime=item.sec;vid.play().catch(()=>note('浏览器暂不支持原格式播放。'))};table.append(b)
  }
 }
 $('findTime').oninput=view;view()
 $('txt40').onclick=()=>download('\ufeff'+text(),'txt')
 $('sub40').disabled=!j.parts.some(x=>x.tx)
 $('sub40').onclick=()=>download('\ufeff'+j.parts.map((x,i)=>(i+1)+'\n'+stamp40(x.sec)+' --> '+stamp40(Math.min(j.sec,x.sec+30))+'\n'+x.tx+(x.other?'\n'+x.other:'')).join('\n\n'),'srt')
 $('tochat40').onclick=()=>{$('movie').close();$('queuePanel').close();toChat40(text(),'片段结果')}
 $('movie').onclose=()=>{
  vid.pause();vid.removeAttribute('src');vid.load();URL.revokeObjectURL(url);table.replaceChildren()
  $('findTime').oninput=$('txt40').onclick=$('tochat40').onclick=$('sub40').onclick=null
 };show40('movie')
}



let refreshTimer40,portal40='',favorites40=[],prices40={},accounts40=[],activePreview=false
const status40=v=>$('panelMsg').textContent=v
const desk4=(op,extra={})=>post('desk4',{op,confirm:true,...extra})
async function open40(where='quick'){
 if(reading||work||recording)return
 show40('panel40');status40('');portal40=where;clearTimeout(refreshTimer40)
 document.querySelectorAll('.tabs40 button').forEach(b=>b.classList.toggle('sel',b.dataset.place===where))
 document.querySelectorAll('.part40').forEach(b=>b.hidden=b.id!==where)
 if(where==='resources')await monitor40()
 if(where==='backup'){
  $('backupTitle').textContent='当前范围 · '+(isPrivate?'临时对话':project.title||'日常对话')
  $('export40').disabled=isPrivate
 }
 if(where==='billing')await bills40()
}
$('hub').onclick=()=>open40()
$('panel40').onclose=()=>{clearTimeout(refreshTimer40);portal40='';$('pass40').value='';$('sayPlayer').pause();$('say40').value=''}
document.querySelectorAll('.tabs40 button').forEach(b=>b.onclick=()=>open40(b.dataset.place))
async function monitor40(extra={}){
 if(activePreview)return
 clearTimeout(refreshTimer40);activePreview=true
 try{
  const r=await post('resource4',{...scope40(),...extra})
  if(portal40!=='resources')return
  if(!$('policy').matches(':focus')&&!$('policy').dataset.changed)$('policy').value=r.choice
  stat40('numbers40',{'CPU':r.cpu+'%','最忙 GPU 引擎':r.gpu==null?'无读数':r.gpu+'%','可用内存':r.ram+' GiB'})
  $('model40').textContent=r.power+' · '+({office:'办公',eco:'节电',power:'性能'})[r.mode]+' · '+(r.models===null?'Ollama 未连接':r.models.map(([m,x])=>m+'　显存分配 '+x+' GiB').join('  ')||'无已加载模型')+(r.desktop?' · 托盘已启用':'')
  $('space40').textContent=r.sizes?['向量','长任务','对话','短片'].map((k,i)=>k+' '+(r.sizes[i]/1048576).toFixed(2)+' MiB').join('　'):'进入项目后可查看缓存用量。'
  $('evict40').disabled=!project.pid
 }finally{activePreview=false;if(portal40==='resources')refreshTimer40=setTimeout(monitor40,5500)}
}
function stat40(id,o){
 $(id).replaceChildren()
 for(let [label,x] of Object.entries(o)){const el=element('div','info40',label);el.append(element('b','',String(x)));$(id).append(el)}
}
$('policy').onchange=()=>$('policy').dataset.changed='1'
$('applyMode').onclick=async()=>{await post('resource4',{mode:$('policy').value,brief:true});delete $('policy').dataset.changed;status40('已应用，电池供电时优先节电。');await monitor40()}
$('refreshLoad').onclick=()=>monitor40()
$('release40').onclick=async()=>{
 if(!await dogAsk('取消待办任务，并请求卸载此助手本轮加载的模型？共用 Ollama 的其他窗口也可能需要重新加载。'))return
 jobs40.forEach(j=>{if(!j.ended){j.cancel=true;if(!j.now){j.ended=true;j.state='已取消'}}});queueStatus()
 if(running40)status40('等待当前片段结束。')
 while(running40)await wait40(500)
 status40((await post('free4',{confirm:true})).text);monitor40()
}
$('evict40').onclick=async()=>{
 if(running40||!await dogAsk('清理当前项目的向量、媒体缓存与处理断点？保留原资料、对话和记忆。'))return
 await post('clearcache',{...scope40(),approved:true});await post('resource4',{...scope40(),clean:true});status40('已清理当前项目缓存。');monitor40()
}
async function bills40(action=null){
 const pane=$('billing')
 if(pane.inert)return
 pane.inert=true
 const id=$('priceModel').value
 try{
  if(action==='save'){
   const model=accounts40.find(x=>x.id===id)?.model
   if(!model)throw Error('请先选择已保存的服务和型号。')
   prices40=await post('billing4',{op:'set',id,model,input:$('priceIn').value,output:$('priceOut').value,budget:$('priceLimit').value})
  }else if(action==='fav'){
   const ids=favorites40.includes(id)?favorites40.filter(x=>x!==id):[...favorites40,id]
   prices40=await post('billing4',{op:'favs',ids})
  }else{
   $('priceSave').disabled=$('favmodel').disabled=true
   const rows=(await post('profiles',{op:'list'})).rows.filter(x=>x.model&&!x.file)
   prices40=await post('billing4',{op:'list'})
   accounts40=rows
   $('priceModel').replaceChildren(...accounts40.map(a=>new Option(a.name+' · '+a.model,a.id)))
   if(accounts40.some(x=>x.id===id))$('priceModel').value=id
  }
  favorites40=prices40.favorites||[]
  const no=!accounts40.length
  for(const key of ['priceSave','favmodel','priceIn','priceOut','priceLimit'])$(key).disabled=no
  if(no){
   for(const key of ['priceIn','priceOut','priceLimit'])$(key).value=''
   $('bills40').textContent='先在“模型中心 → 高级设置”添加服务并保存型号。';return
  }
  if(action!=='fav')$('priceModel').onchange()
  else $('favmodel').textContent=favorites40.includes(id)?'取消收藏':'收藏服务'
  if(action==='save'&&portal40==='billing')status40('已保存。后续请求按该型号的费率估算。')
 }catch(e){if(portal40==='billing')status40(e.message||'费率读取失败，请重试。')}
 finally{pane.inert=false}
}
$('priceModel').onchange=()=>{
 const id=$('priceModel').value,acc=accounts40.find(x=>x.id===id),c=prices40.totals[id]||{},p=prices40.prices[id]||{}
 if(!acc)return
 stat40('bills40',{'本月输入':c.input||0,'本月输出':c.output||0,'估算费用':(c.cost||0).toFixed(4)+' 元'})
 $('priceIn').value=p.model===acc.model?p.input||0:'';$('priceOut').value=p.model===acc.model?p.output||0:'';$('priceLimit').value=p.budget||0
 $('favmodel').textContent=favorites40.includes(id)?'取消收藏':'收藏服务'
 if(portal40==='billing')status40(prices40.month+' · '+(c.count||0)+' 次成功回复，其中 '+(c.unknown||0)+' 次缺少用量或费率。')
}
$('priceSave').onclick=()=>bills40('save')
$('favmodel').onclick=()=>bills40('fav')
async function backupKey40(salt){
 const pass=$('pass40').value
 if(pass.length<12)throw Error('密码至少 12 个字符。')
 const key=await crypto.subtle.importKey('raw',new TextEncoder().encode(pass),'PBKDF2',false,['deriveKey'])
 return crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:600000,hash:'SHA-256'},key,{name:'AES-GCM',length:256},false,['encrypt','decrypt'])
}
$('export40').onclick=async()=>{
 if(isPrivate)return
 try{
  await flush40()
  const salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12)),key=await backupKey40(salt)
  const data=await post('history4',{op:'backup',...scope40(),confirmed:true})
  const ct=await crypto.subtle.encrypt({name:'AES-GCM',iv},key,new TextEncoder().encode(JSON.stringify(data)))
  download(new Blob(['DOG4',salt,iv,ct]),'dogbackup');$('pass40').value='';status40('已交给浏览器保存加密备份。')
 }catch(e){status40(err(e))}
}
$('import40').onclick=()=>$('restoreFile').click()
$('restoreFile').onchange=async()=>{
 if(jobs40.some(j=>!j.ended))return status40('恢复前请先完成或取消排队任务。')
 const f=$('restoreFile').files[0];$('restoreFile').value=''
 if(!f||f.size>60*1048576)return status40('请选择 60 MiB 以内的备份。')
 let z
 try{
  const buf=new Uint8Array(await f.arrayBuffer());if(new TextDecoder().decode(buf.slice(0,4))!=='DOG4')throw Error()
  const key=await backupKey40(buf.slice(4,20))
  z=JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:buf.slice(20,32)},key,buf.slice(32))))
 }catch{return status40('请检查备份密码和文件完整性。')}
 const title=await dogAsk('将备份恢复为独立项目。请输入新项目名称。',true)
 if(!title)return
 await flush40()
 const r=await post('history4',{op:'restore',payload:z,title,confirmed:true})
 $('panel40').close();$('vault').showModal();tab(!!r.memory);await switchProject(r.pid,true)
 if(r.memory){$('memo').value=r.memory;disarm()}
 vaultNote(r.memory?'项目已恢复。请核对备份中的记忆，再确认保存。':'已恢复为独立项目。')
}
$('trayOn').onclick=async()=>{
 if(!await dogAsk('为本次运行注册快捷键和托盘？按 Ctrl + Alt + Q 时会将所选文字复制到系统剪贴板。语音输入由本人启动并确认。'))return
 await desk4('native',{enable:true,key:$('hot40').value.toUpperCase()});status40('快捷键和托盘已启用。')
}
$('trayOff').onclick=async()=>{await desk4('native',{enable:false});status40('已请求退出托盘。')}
for(const k of ['addVerb','delVerb'])$(k).onclick=async()=>{
 let enable=k==='addVerb'
 if(await dogAsk((enable?'添加':'移除')+'当前 Windows 用户的“用小狗助手打开”菜单？仅更改这一项，在更多选项里查看。')){
  await desk4('verb',{enable});status40('右键菜单已更新。')
 }
}
$('float40').onclick=()=>{window.open(location.origin+'/#'+token+'~float','_blank','popup,noopener,width=660,height=630');$('panel40').close()}
$('snip40').onclick=async()=>{await desk4('snip');$('panel40').close();note('框选完成后按 Ctrl + V 粘贴截图。')}
let mic40=null,voiceTarget='',flowMic40=Promise.resolve(),missed40=0
function qpanel40(text='',live=false){
 $('panel40').close();$('quickTitle').textContent=live?'连续听写 · 本地识别':'快捷输入';$('quickMsg').textContent=live?'每 10 秒识别一段，停止时处理最后一段。':'可以直接编辑文字。'
 $('quickText').value=text;$('return40').hidden=!voiceTarget;show40('quickPanel')
}
$('clip40').onclick=async()=>{let t='';try{t=(await navigator.clipboard.readText()).slice(0,4000)}catch{}qpanel40(t)}
$('live40').onclick=()=>qpanel40('',true)
function packMic40(data,sr){
 const n=Math.floor(data.length*16000/sr),b=new ArrayBuffer(44+2*n),v=new DataView(b)
 const put=(i,t)=>{for(const c of t)v.setUint8(i++,c.charCodeAt(0))}
 put(0,'RIFF');v.setUint32(4,36+n*2,true);put(8,'WAVEfmt ');v.setUint32(16,16,true)
 v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,16000,true);v.setUint32(28,32000,true);v.setUint16(32,2,true);v.setUint16(34,16,true);put(36,'data');v.setUint32(40,n*2,true)
 for(let i=0;i<n;i++)v.setInt16(44+2*i,Math.max(-32768,Math.min(32767,Math.round(data[Math.floor(i*sr/16000)]*32767))),true)
 let src='';for(let i=0;i<b.byteLength;i+=16384)src+=String.fromCharCode(...new Uint8Array(b,i,Math.min(16384,b.byteLength-i)))
 return btoa(src)
}
async function endMic40(cancel=false){
 const m=mic40;if(!m)return
 mic40=null;m.cancel=cancel;m.rec.disconnect();m.stream.getTracks().forEach(t=>t.stop());m.audio.close()
 if(!cancel)m.flush()
 $('dictate').disabled=true;await flowMic40;$('dictate').disabled=false;$('dictate').textContent='开始听写'
 if(!cancel)$('quickMsg').textContent=missed40?'有 '+missed40+' 段未完成，请复核或补录。':'已结束听写，请检查内容。'
}
$('dictate').onclick=async()=>{
 if(mic40)return endMic40()
 if(!await dogAsk('打开麦克风？每 10 秒交给已分配的语音模型处理，最多 10 分钟。再次点击或关闭窗口停止。'))return
 const stream=await navigator.mediaDevices.getUserMedia({audio:{noiseSuppression:true}})
 if(!$('quickPanel').open){stream.getTracks().forEach(t=>t.stop());return}
 try{
  const audio=new AudioContext(),rec=audio.createScriptProcessor(4096,1,1),source=audio.createMediaStreamSource(stream)
  let samples=[],n=0;missed40=0
  const m=mic40={audio,stream,rec,source,cancel:false,pending:0,flush(){
   if(n<audio.sampleRate*.3)return
   const data=new Float32Array(n);let pos=0
   for(const a of samples){data.set(a,pos);pos+=a.length}
   const wav=packMic40(data,audio.sampleRate);samples=[];n=0;m.pending++
   flowMic40=flowMic40.then(async()=>{
    try{
     if(m.cancel)return
     const r=await post('listen4',{wav})
     if(!m.cancel)$('quickText').value+=r.text+'\n'
    }catch(e){missed40++;$('quickMsg').textContent=err(e)}finally{m.pending--}
   })
  }}
  rec.onaudioprocess=e=>{if(!mic40||m!==mic40)return;let a=e.inputBuffer.getChannelData(0).slice();samples.push(a);n+=a.length;if(n>=audio.sampleRate*10)m.flush();if(m.pending>=4||$('quickText').value.length>3800)endMic40()}
  source.connect(rec);rec.connect(audio.destination);await audio.resume()
  $('dictate').textContent='停止听写';$('quickMsg').textContent='麦克风工作中 · 每 10 秒转写一段';setTimeout(()=>{if(mic40===m)endMic40()},600000)
 }catch(e){stream.getTracks().forEach(t=>t.stop());throw e}
}
$('quickPanel').onclose=()=>{endMic40(true);$('quickText').value='';voiceTarget=''}
for(let [id,q] of [['quickAdd',''],['quickTrans','中英对照翻译这段文字，保留专有名词和单位。'],['quickPolish','润色这段文字，保留事实和数据。']])$(id).onclick=async()=>{
 await endMic40();let v=$('quickText').value.trim();if(!v)return
 $('quickPanel').close();toChat40(v,'快捷选文');$('q').value=q;update();if(q)send()
}
$('return40').onclick=async()=>{
 await endMic40()
 if(await dogAsk('确认把编辑框内容复制到剪贴板并粘贴到以下窗口的当前光标位置？\n'+voiceTarget)){
  await desk4('insert',{ticket:popupTicket,text:$('quickText').value});$('quickPanel').close()
 }
}
$('sayNow').onclick=async()=>{
 let text=$('say40').value
 if(!text||!await dogAsk('将框内文字交给你已配置的 127.0.0.1:'+ $('ttsPort').value+' 语音服务？请确认它只在本地运行。'))return
 const r=await post('tts4',{confirm:true,port:$('ttsPort').value,voice:$('ttsVoice').value,text,model:$('ttsModel').value})
 const audio=$('sayPlayer');URL.revokeObjectURL(audio.src);audio.src=URL.createObjectURL(new Blob([bytes40(r.data)],{type:'audio/wav'}));audio.play()
}



function setMode40(yes){if(work||reading)return;agent40=yes;update();$('normal').classList.toggle('sel',!yes);$('smart').classList.toggle('sel',yes);$('agentHint').hidden=!yes;$('hero').querySelector('h1').textContent=yes?'想让我处理什么任务？':'今天想聊点什么？';$('q').placeholder=yes?'例如，按部门汇总金额，生成柱状图':'发消息，或将文件拖到这里'}
$('normal').onclick=()=>setMode40(false);$('smart').onclick=()=>setMode40(true)
document.querySelectorAll('[data-close]').forEach(b=>{b.title='关闭';b.onclick=()=>b.closest('dialog').close()})
window.addEventListener('unhandledrejection',e=>{
 const msg=err(e.reason)||'未完成，请核对选择。'
 if($('panel40').open)status40(msg);else if($('quickPanel').open)$('quickMsg').textContent=msg
 else if($('vault').open)vaultNote(msg);else note(msg)
})
let catalog5=null,player5=null
const cap5={text:'文字',vision:'视觉',asr:'语音转写',embed:'向量',speech:'语音合成'}
const source5=d=>d.file?'本地文件':d.ollama?'Ollama':d.local?'本机服务':'云端 API'
const id5=d=>d.name===d.model?d.name:d.name+' · '+d.model
const msg5=t=>$('msg5').textContent=t
const query5=(op,extra={})=>post('hub5',{op,...extra})
function tab5(t){
 for(let id of ['list','bind','file','more']){
  $(id+'Pane5').hidden=id!==t
  if(id!=='file')$(id+'5').classList.toggle('sel',id===t||t==='file'&&id==='more')
 }
 msg5('');$('center5').scrollTop=0
}
function clearFile5(){
 for(let n of ['fPath5','fMm5','fName5'])$(n).value=''
 $('fType5').value='chat';$('mm5').hidden=false
}
function pin5(d){
 active.api=d.ollama?null:d;active.custom=d.ollama?d.model:'';active.customVision=d.caps.includes('vision');active.deep=false
 $('center5').close();$('choice').close();update();note('手动选择 · '+id5(d)+'。仅用于当前对话。')
}
let fetchRev51=0
async function fetch5(refresh=false){
 const stamp=++fetchRev51
 const c=await query5('list',{refresh}),cards=$('cards5')
 if(stamp!==fetchRev51)return
 catalog5=c
 $('ollCount').textContent=c.connected?'Ollama 已连接 · '+c.rows.filter(x=>x.ollama).length+' 个本地模型':'Ollama 未连接'
 $('ctx').value=active.ctx||8192
 cards.replaceChildren()
 for(const d of c.rows){
  const block=element('div','card5'),details=element('div')
  details.append(element('b','',id5(d)),element('small','',(d.caps.map(k=>cap5[k]).join('、')||'请刷新能力信息')+'　'+(d.file||d.ollama?(d.size/1e9).toFixed(2)+' GB':d.base)))
  block.append(element('span','type5',source5(d)),details)
  function act(label,fn){let b=element('button','',label);b.onclick=async()=>{b.disabled=true;try{await fn()}catch(e){msg5(err(e))}finally{b.disabled=false}};block.append(b)}
  if(d.caps.includes('text')&&d.model)act('对话',()=>pin5(d))
  if(d.file)act('移除',async()=>{
   if(!await dogAsk('移除模型条目“'+d.name+'”？硬盘里的文件保留，相关任务会暂停到重新分配。'))return
   await post('profiles',{id:d.id,version:d.version,op:'drop',confirmed:true})
   for(const thread of list)if(thread.api?.id===d.id)thread.api=null
   await fetch5();update();msg5('已移除条目。请在“按任务分配”核对关联任务。')
  })
  else if(!d.ollama)act('编辑',()=>api5(null,d.id))
  cards.append(block)
 }
 if(!cards.children.length)cards.append(element('p','','先在 Ollama 选择本地模型，准备好后点“刷新模型”。'))
 const roles=$('roles5');roles.replaceChildren()
 for(const t of c.tasks){
  const wrap=element('label','',t.label),sel=element('select')
  sel.id='role5_'+t.id
  const auto='自动 · '+t.suggest
  sel.add(new Option(t.id==='deep'?(c.map.text?'沿用日常对话':auto):t.parent?'沿用'+c.tasks.find(x=>x.id===t.parent).label:auto,''))
  if(t.parent&&t.default)sel.add(new Option('单独'+auto,'default'))
  const prior=c.map[t.id]
  for(const d of c.rows)if(d.caps.includes(t.cap)&&d.model){
   const op=new Option(source5(d)+' · '+id5(d),d.id);op.title=op.text;sel.add(op)
  }
  if(prior?.id==='default')sel.value='default'
  else if(prior){
   const d=c.rows.find(x=>x.id===prior.id&&x.version===prior.version)
   if(!d||![...sel.options].some(x=>x.value===d.id)){sel.add(new Option('已变化 · 请重新选择','missing'));sel.value='missing'}
   else sel.value=d.id
  }
  sel.title=sel.selectedOptions[0].text;sel.onchange=()=>sel.title=sel.selectedOptions[0].text
  wrap.append(sel);roles.append(wrap)
 }
 const daily=$('role5_text'),deep=$('role5_deep')
 const revise=()=>{deep.options[0].text=daily.value?'沿用日常对话':'自动 · '+c.tasks.find(x=>x.id==='deep').suggest;deep.onchange()}
 daily.addEventListener('change',revise);revise()
}
async function open5(where='list',refresh=false){
 if(work||reading)return
 if(!$('center5').open)$('center5').showModal()
 tab5(where);msg5('正在读取模型列表…')
 $('apply5').disabled=$('sync5').disabled=true
 try{await fetch5(refresh);msg5(refresh?'已刷新模型和能力。':'');$('apply5').disabled=false}catch(e){msg5(err(e))}
 finally{$('sync5').disabled=false}
}
async function api5(idx,id){
 $('services').showModal();await refresh31(id||false);if(idx!=null)fill31(null,idx)
}
$('center5').onclose=()=>{clearFile5();update()}
$('list5').onclick=()=>tab5('list')
$('bind5').onclick=()=>tab5('bind')
$('more5').onclick=()=>tab5('more')
$('file5').onclick=()=>tab5('file')
$('sync5').onclick=()=>open5('list',true)
$('server5').onclick=()=>api5(8)
$('cloud5').onclick=()=>api5(presets31.length-1)
$('local').onclick=()=>open5()
$('manage5').onclick=()=>{$('choice').close();open5('bind')}
$('fType5').onchange=()=>$('mm5').hidden=$('fType5').value!=='chat'
for(const [id,dest] of [['fPick5','fPath5'],['fVision5','fMm5']])$(id).onclick=async()=>{
 $(id).disabled=true;try{$(dest).value=(await query5('pick')).path;msg5('')}catch(e){msg5(err(e))}finally{$(id).disabled=false}
}
$('fSave5').onclick=async()=>{
 const b=$('fSave5');b.disabled=true
 try{
  const d=await query5('file',{name:$('fName5').value,path:$('fPath5').value,projector:$('mm5').hidden?'':$('fMm5').value.trim(),protocol:$('fType5').value})
  clearFile5();await fetch5();tab5('list');msg5('已登记 '+d.name+'。点“对话”立即使用，或进入“按任务分配”指定长期用途。')
 }catch(e){msg5(err(e))}finally{b.disabled=false}
}
$('notice5').onclick=async()=>{$('terms5').textContent=(await query5('license')).text;$('licenses5').showModal()}
$('apply5').onclick=async()=>{
 const b=$('apply5');b.disabled=true
 try{
  const map={}
  for(const t of catalog5.tasks){
   const id=$('role5_'+t.id).value
   if(id==='missing')throw Error('“'+t.label+'”的原模型已变化，请重新选择。')
   if(id)map[t.id]={id,version:catalog5.rows.find(x=>x.id===id)?.version||'default'}
  }
  const saved=await query5('bind',{map,rev:catalog5.rev,confirmed:true})
  catalog5.rev=saved.rev;catalog5.map=saved.map
  update();msg5('分配已保存。'+(active.api||active.custom?'当前对话仍为手动选择，点模型名称切回自动。':'当前对话按任务自动选择。'))
 }catch(e){msg5(err(e))}finally{b.disabled=false}
}
function proto5(){
 const p=$('apiProto').value
 $('apiVisBox').hidden=!['chat','responses','messages'].includes(p)
 $('apiSpeakerBox').hidden=p!=='speech'
 $('apiUse').hidden=$('apiVisBox').hidden
 const tip={asr:'转写接口接收 WAV 文件，返回 JSON 中的 text。',speech:'朗读接口返回 WAV。音色按服务商提供的名称填写。',embed:'向量接口按批接收检索词和资料段落。'}
 $('protoTip5').textContent=(tip[p]||'看图模型请勾选视觉能力。')+' 每个型号单独保存，在模型中心分配任务。'
}
$('apiProto').onchange=proto5
async function play5(data,audio){
 if(player5){player5.pause();URL.revokeObjectURL(player5.src)}
 player5=audio||new Audio()
 player5.src=URL.createObjectURL(new Blob([bytes40(data)],{type:'audio/wav'}))
 await player5.play()
}
function stop5(){
 if(player5){player5.pause();URL.revokeObjectURL(player5.src);player5=null}
}
window.addEventListener('pagehide',stop5)

;(async()=>{
 $('q').disabled=true
 try{
  await restore40()
  if(popupTicket){
   document.body.classList.add('fold')
   if(popupTicket!=='float'){
    const r=await post('desk4',{op:'popup',ticket:popupTicket})
    if(r.kind==='select')qpanel40(r.value)
    if(r.kind==='voice'){voiceTarget=r.target;qpanel40('',true)}
   }
  }
  const init=await post('pulse')
  if(init.initial&&await dogAsk('将 '+init.initial+' 加入本次对话？每次仅打开所选文件，右键入口限 20 MiB。')){
   const r=await desk4('open');openFile(new File([bytes40(r.data)],r.name))
  }
  const bills=await post('billing4',{op:'list'});favorites40=bills.favorites||[]
 }catch(e){if(!active){isPrivate=true;reset40();await restore40()};note('请核对本地状态。'+err(e))}
 finally{$('q').disabled=false;startup()}
})()

