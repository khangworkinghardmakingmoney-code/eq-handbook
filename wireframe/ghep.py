"""Ghép các mock-up đã duyệt thành eq-handbook.html. Sửa từng phần trong *-hifi.html rồi chạy lại: python3 ghep.py"""
import re
DEN_AM=True   # False = giữ xanh navy #182033 theo brief ở phần 1-4, 6
MAU={'#182033':'#141110','%23182033':'%23141110','#4f586a':'#5f5853','#858a94':'#8c837c','#6b717d':'#716862','#3b2028 72%':'#3a190e 72%','#0b0f1a99':'#0000008c','#10151ff0':'#141110f0'}
def doi(s):
    if DEN_AM:
        for a,b in MAU.items(): s=s.replace(a,b)
    return s
def rules(css):
    i=0;css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
    while True:
        j=css.find('{',i)
        if j<0: return
        d=1;k=j+1
        while d: d+={'{':1,'}':-1}.get(css[k],0);k+=1
        yield css[i:j].strip(),css[j+1:k-1];i=k
def cat(sel):   # tách theo dấu phẩy ngoài ngoặc
    o=[];d=0;b=''
    for c in sel:
        d+=(c in '([')-(c in ')]')
        if c==',' and not d: o.append(b);b=''
        else: b+=c
    return [x.strip() for x in o+[b]]
def scope(css,p):
    r=''
    for sel,body in rules(css):
        if sel.startswith('@keyframes'): r+=f'{sel}{{{body}}}\n'
        elif sel.startswith('@'): r+=f'{sel}{{\n{scope(body,p)}}}\n'
        else:
            L=[p if x in(':root','body') else f'{p} {x}' for x in cat(sel) if x!='html']
            if sel=='html,body': continue
            r+=f'{",".join(L)}{{{body.strip()}}}\n'
    return r
C=H=J=''
for n,f in enumerate(['hero','trust','usecase','peek','bridge','faq'],1):
    s=open(f+'-hifi.html').read()
    s=doi(s)
    css=re.search(r'<style>(.*?)</style>',s,re.S)[1]
    body=re.search(r'<body>(.*)</body>',s,re.S)[1]
    js=''.join(re.findall(r'<script>(.*?)</script>',body,re.S)); body=re.sub(r'<script>.*?</script>','',body,flags=re.S).strip()
    body=body.replace('hero-hifi.html#form','#form')
    if n>2: body=re.sub(r'<img (?![^>]*loading=)(?=[^>]*src=)','<img loading="lazy" ',body)
    if n==1: body=body.replace('<main class="hero">','<div class="hero">').replace('</main></div>','</div></div>')
    js=re.sub(r"\nif\(location\.hash=='#buoc-2'\)\{.*?go\(2\)\}",'',js)
    C+=f'/* ===== {n}. {f} ===== */\n'+scope(css,f'.s{n}'); H+=f'<!-- {n}. {f} -->\n<div class="s{n}">\n{body}\n</div>\n'; J+=f'// {n}. {f}\n{js.strip()}\n'
hd=doi(open('hero-hifi.html').read()); head=hd[:hd.index('<style>')]
J+='''// chung
{const $=i=>document.getElementById(i);
document.querySelectorAll('a[href="#form"]:not(#jump)').forEach(a=>a.onclick=e=>{e.preventDefault();$('jump').click()});
// điền ở form nào thì hai form còn lại có sẵn
for(const k of ['ten','email','ok','sdt','cv']){const g=['','p-','f-'].map(p=>$(p+k));g.forEach(a=>a.addEventListener('input',()=>g.forEach(b=>{if(b!==a){b.value=a.value;b.checked=a.checked}})))}}
'''
ENDPOINT=re.sub(r'(?m)^#.*$','',open('endpoint.txt').read()).strip()   # link /exec của Apps Script
assert not ENDPOINT or re.fullmatch(r'https://script\.google\.com/macros/s/[\w-]+/exec',ENDPOINT),'endpoint.txt phải là link /exec'
J+="const ENDPOINT='"+ENDPOINT+"';"+'''
// gửi đăng ký: Apps Script ghi Google Sheet rồi đưa sang MailerLite
{const utm=['utm_source','utm_medium','utm_campaign','utm_content'],q=new URLSearchParams(location.search);
let nguon={};try{nguon=JSON.parse(sessionStorage.eqNguon||'{}')}catch{}
if(!nguon.ref&&document.referrer&&!document.referrer.startsWith(location.origin))nguon.ref=document.referrer.slice(0,200);
if(utm.some(k=>q.get(k)))for(const k of utm)nguon[k]=q.get(k)||'';
try{sessionStorage.eqNguon=JSON.stringify(nguon)}catch{}
const ma=crypto.randomUUID?crypto.randomUUID():Date.now()+'-'+Math.random().toString(36).slice(2);   // bấm gửi lại không tạo dòng trùng
let dang=false;
window.guiDangKy=async(ten,p,f)=>{
  if(dang)return;const $=k=>document.getElementById(p+k),nut=f.querySelector('.btn'),loi=f.querySelector('.loi'),chu=nut.innerHTML;
  if(!ENDPOINT&&['localhost','127.0.0.1'].includes(location.hostname)){location.href='cam-on.html';return}   // xem thử trên máy
  dang=true;loi.hidden=true;nut.setAttribute('aria-busy','true');nut.textContent='Đang gửi…';
  const c=new AbortController(),h=setTimeout(()=>c.abort(),30000);
  try{
    if(!ENDPOINT)throw 0;
    const r=await fetch(ENDPOINT,{method:'POST',signal:c.signal,body:new URLSearchParams({...nguon,id:ma,form:ten,name:$('ten').value.trim(),email:$('email').value.trim(),phone:$('sdt').value.trim(),title:$('cv').value,consent:$('ok').checked?'yes':'',website:f.elements.website.value})});
    if(!(await r.json()).ok)throw 0;
    addEventListener('pagehide',()=>{nut.innerHTML=chu},{once:true});location.href='cam-on.html';
  }catch{
    loi.innerHTML='Chưa gửi được. Bạn thử lại, hoặc nhắn <a href="mailto:info@thenewleaders.asia">info@thenewleaders.asia</a>.';loi.hidden=false;nut.innerHTML=chu;
  }finally{clearTimeout(h);dang=false;nut.removeAttribute('aria-busy')}
}}
'''
open('eq-handbook.html','w').write(f'{head}<style>\nhtml,body{{margin:0}}\n{C}</style>\n</head>\n<body>\n{H}<script>\n{J}</script>\n</body></html>')
