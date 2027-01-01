#!/usr/bin/env python3
"""Build the static site. Korean (the official site, content/ko.json) goes to docs/, English (content/en.json) to docs/en/.
Run: python3 build.py   Needs: pillow, fonttools, brotli"""
import json,shutil,pathlib,html,re,hashlib,subprocess
from PIL import Image
R=pathlib.Path(__file__).resolve().parent; D=R/'docs'; I=R/'assets/img'; e=html.escape
TEXT={
'ko':dict(works='작품',about='작가',news='소식',contact='문의',name='{studio}, {artist}의 도자 작업',skip='본문으로 바로 가기',main='주 메뉴',seal='작가 낙관',rights='작품과 사진',draft='검토용 초안',
 close='닫기',prev='이전 작품',next='다음 작품',zoom='크게 보기',ask_h='작품 문의',ask_p='마음에 드는 작품이 있으면 편하게 물어보세요. 구입이나 전시에 관한 이야기도 좋습니다.',ask_b='문의 남기기',
 desc='{place}에서 작업하는 도예가 {artist}의 도자기 집과 인물, 손글씨 작품.',h1='흙으로 지은 집에 이야기를 적습니다',lead='창 안에는 작은 달과 왕관을 들이고, 벽에는 손으로 글을 씁니다.',village='손글씨로 덮인 하얀 도자기 집들이 모인 마을, 창 안에 금빛 달과 왕관이 보인다',
 intro='{artist}는 {place}에서 작업하는 도예가입니다. 집이 사람을 많이 닮았다고 생각해, 저마다 다른 모습과 이야기를 지닌 집을 흙으로 빚습니다.',see='작품 보기',street='집들이 늘어선 거리, 옆으로 넘겨 보기',walk='거리를 따라 걸어 보세요',back='거리 뒤로',fwd='거리 앞으로',
 more='작가 소개',read='연작 이야기 읽기',other='그 밖의 작품',said='{artist}, 작가의 글',nxt='다음 연작',show='전시와 판매',none='지금은 예정된 전시나 판매 소식이 없습니다. 문의를 남겨 주시면 다음 소식을 알려드리겠습니다.',
 o1='그 밖의 작품',o2='전시와 판매',o3='기타',f1='이름',f2='연락처 (전화번호나 이메일)',f3='어떤 문의인가요?',f4='내용',send='문의 보내기',sending='보내는 중',priv='남겨 주신 정보는 답변을 드리는 데에만 씁니다.',
 ok='고맙습니다. 문의가 잘 전달되었습니다.',bad='문의를 보내지 못했습니다. 잠시 뒤 다시 시도해 주세요.',write_p='궁금한 작품의 이름이나 생김새를 적어 주시면 답변을 드리기 쉽습니다.',other_lang='en'),
'en':dict(works='Works',about='About',news='News',contact='Contact',name='{studio}, ceramics by {artist}',skip='Skip to content',main='Main',seal="Artist's red seal",rights='Works and photographs',draft='Draft for review',
 close='Close',prev='Previous',next='Next',zoom='Larger view',ask_h='Ask about a work',ask_p='Tell us which piece you like and where you live, and we will write back.',ask_b='Send a message',
 desc='Ceramic houses, figures and calligraphy by {artist}, made in {place}.',h1='White houses with stories written on them',village='A village of white ceramic houses covered in Korean handwriting, with a gold moon and a crown in the windows',
 intro='{artist} is a ceramic artist in {place}. The artist builds small houses out of clay, writes on them by hand, and sets something small behind each window.',see='See the series',street='A street of houses, scroll sideways',walk='Walk along the street',back='Back along the street',fwd='Further along the street',
 more='About the artist',read='Read about the series',other='Other works',said='{artist}, translated from Korean',nxt='Next series',show='Exhibitions and sales',none='No exhibitions or sales are scheduled right now. Send a message and we will tell you about the next one.',
 o1='Another work',o2='Exhibitions and sales',o3='Something else',f1='Your name',f2='Email',f3='What is it about?',f4='Message',send='Send message',sending='Sending',priv='We use your details only to answer your message.',
 ok='Thank you. Your message has been sent.',bad='Your message could not be sent. Please try again in a few minutes.',write_p='Tell us which piece you are interested in and which country you live in. Please write in English or Korean.',other_lang='ko')}

CSS=hashlib.md5(b''.join((R/f).read_bytes() for f in('assets/style.css','build.py','content/ko.json','content/en.json'))).hexdigest()[:8]  # new address whenever styles or words change
LOGO=re.sub(r'<svg ','<svg aria-hidden="true" ',(I/'logo.svg').read_text(),count=1)
if D.exists(): shutil.rmtree(D)
D.mkdir(); shutil.copytree(R/'assets',D/'assets'); (D/'.nojekyll').touch()

def build(LANG,BASE):
    C=json.loads((R/f'content/{LANG}.json').read_text(encoding='utf8')); S=C['site']; SR=C['series']
    t={k:v.format(**{x:S[x] for x in('studio','artist','place')}) for k,v in TEXT[LANG].items()}; SUB=t['other_lang']; OUT=D/BASE
    NAV=[(x+'/',t[x]) for x in('works','about','news','contact')]
    NAME=t['name']

    def ver(f): return hashlib.md5((I/f).read_bytes()).hexdigest()[:8]  # a replaced photo gets a new address, so browsers never show the old one
    def img(p,cls='',eager=False):
        w,h=Image.open(I/p['image']).size
        return f'<img{f" class={cls}" if cls else ""} src="{{root}}assets/img/{p["image"]}?v={ver(p["image"])}" width="{w}" height="{h}" alt="{e(p["alt"])}"{"" if eager else " loading=lazy"}>'
    def page(path,title,desc,body,cur='',js=''):
        up='../'*path.count('/'); root=up+'../'*BASE.count('/')
        nav=''.join(f'<a href="{up}{h}"{" aria-current=page" if h==cur else ""}>{n}</a>' for h,n in NAV)
        out=f'''<!doctype html><html lang="{LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{'<meta name="robots" content="noindex,nofollow">' if S['draft'] else ''}<link rel="icon" href="{root}assets/img/seal.png"><link rel="stylesheet" href="{root}assets/style.css?v={CSS}"></head>
<body><a class="skip" href="#main">{t["skip"]}</a>
<header class="top{' on-wall' if path=='' else ''}"><div class="wrap"><a class="brand" href="{up or './'}">{LOGO}<span>{e(S.get("studio_en") or S["studio"])}</span></a><nav aria-label="{t["main"]}">{nav}</nav></div></header>
<main id="main">{body.replace('{up}',up).replace('{root}',root)}</main>
<footer><div class="wrap"><img src="{root}assets/img/seal.png" alt="{e(t["seal"])}" width="64" height="57"><p>{e(S['studio'])}<br>{e(S['place'])}</p><p>{t["rights"]}<br>&copy; {e(S['artist'])}</p><p class="fnav">{nav}</p>{f'<p class="draft">{t["draft"]}</p>' if S['draft'] else ''}</div></footer>{js}</body></html>'''
        p=OUT/path/'index.html'; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(out,encoding='utf8')
    def hang(rows,link=None):
        """Pieces side by side on one unbroken wall. Every photo has the same ground colour, so a row reads as one picture."""
        o=''
        for r in rows:
            o+='<div class="hang">'
            for p in r:
                w,h=Image.open(I/p['image']).size; st=f'style="--r:{w/h:.3f}"'
                o+=f'<a {st} href="{{up}}{link}">{img(p)}</a>' if link else f'<button class="tile" type="button" {st}>{img(p)}</button>'
            o+='</div>'
        return f'<div class="wall">{o}</div>'
    def head(s,more=''):
        return f'<div class="wrap head"><div><h2>{e(s["title"])}</h2><p class="ko" lang="{SUB}">{e(s["title_ko"])}</p></div><div><p>{e(s["text"])}</p>{more}</div></div>'
    ZOOM=f'''<dialog class="zoom" aria-label="{t["zoom"]}"><button class="x" type="button">{t["close"]}</button><button class="pv" type="button" aria-label="{t["prev"]}">&lsaquo;</button><img alt=""><button class="nx" type="button" aria-label="{t["next"]}">&rsaquo;</button></dialog>
<script>{{const t=[...document.querySelectorAll('button.tile img')],d=document.querySelector('.zoom'),m=d.querySelector('img');let i=0;
const s=n=>{{i=(n+t.length)%t.length;m.src=t[i].src;m.alt=t[i].alt}};t.forEach((x,n)=>x.parentNode.onclick=()=>{{s(n);d.showModal()}});
d.querySelector('.x').onclick=()=>d.close();d.querySelector('.pv').onclick=()=>s(i-1);d.querySelector('.nx').onclick=()=>s(i+1);
d.onclick=v=>{{if(v.target===d)d.close()}};d.onkeydown=v=>{{if(v.key==='ArrowLeft')s(i-1);if(v.key==='ArrowRight')s(i+1)}}}}</script>'''
    WALK='''<script>{const t=document.querySelector('.track'),[p,n]=document.querySelectorAll('.walk button');const g=k=>t.scrollBy({left:k*t.clientWidth*.7,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});
p.onclick=()=>g(-1);n.onclick=()=>g(1);const u=()=>{p.disabled=t.scrollLeft<4;n.disabled=t.scrollLeft>t.scrollWidth-t.clientWidth-4};t.addEventListener('scroll',u,{passive:true});addEventListener('resize',u);addEventListener('load',u);u()}</script>'''
    ARW='<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="%s" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'

    Q=C['quote']; W=C['writing']; A=C['about']; X=A['exhibition']
    QUOTE=f'<section class="wrap quote"><div><blockquote>{e(Q["text"])}</blockquote><p class="cap">{e(Q["credit"])}</p></div>{img(Q)}</section>'
    # the page ends on the same wall it began with, with one house left standing
    ASKT='<section class="ask"><div class="wrap"><div><h2>%(h)s</h2><p>%(p)s</p><a class="btn" href="{up}contact/%(q)s">%(b)s</a></div>'+img({'image':'st-moon-house.jpg','alt':''})+'</div></section>'
    def ask(q=''): return ASKT%dict(h=t['ask_h'],p=t['ask_p'],b=t['ask_b'],q=q)

    a,b=SR
    street=''.join(f'<a href="{{up}}works/{a["slug"]}/">{img(p,eager=True)}</a>' for p in a['street'])
    if LANG=='ko':
        # The Korean home page: quieter type, and the artist's own moon, cloud, boat, figure and handwriting as decoration
        M=lambda n,c,alt='':img({'image':f'm-{n}.webp','alt':alt},c,True)
        det={p['image']:p for p in b['details']}
        page('',NAME,t['desc'],
         f'<section class="hero"><div class="wrap"><h1>{t["h1"]}</h1><p class="lead">{e(t["lead"])}</p><a class="go" href="{{up}}works/">{t["see"]}</a></div>{M("moon","moon")}{M("cloud","cloud")}'
         +img({'image':'village.jpg','alt':t['village']},'village',True)+f'</section><section class="wrap intro">{LOGO}<p>{e(t["intro"])}</p></section>'
         +f'<section class="series">{head(a,f"""<a class="go" href="{{up}}works/{a["slug"]}/">{t["see"]}</a>""")}<div class="street"><div class="track" tabindex="0" role="region" aria-label="{t["street"]}">{street}</div></div>'
         +f'<div class="wrap walk"><p>{t["walk"]}</p><button type="button" aria-label="{t["back"]}">{ARW%"M20 12H4m6-6-6 6 6 6"}</button><button type="button" aria-label="{t["fwd"]}">{ARW%"M4 12h16m-6-6 6 6-6 6"}</button></div></section>'
         +f'<section class="wrap hand">{M("boat","boat")}{M("hand","ink",Q["text"])}{M("sign","sign","정민세 서명")}<p class="cap">{e(Q["credit"])}</p></section>'
         +f'<section class="series fox">{head(b,f"""<a class="go" href="{{up}}works/{b["slug"]}/">{t["see"]}</a>""")}<div class="wrap shelf">{M("child","child")}<div class="close">'
         +''.join(f'<a{" class=wide" if n=="d-cat.jpg" else ""} href="{{up}}works/{b["slug"]}/">{img(det[n])}</a>' for n in('d-flute.jpg','d-cat.jpg','d-snail.jpg','d-fox.jpg'))+'</div></div></section>'
         +f'<section class="wrap artist">{img(A)}<div><h2>{e(S["artist"])}</h2><p class="ko" lang="{SUB}">{e(S["artist_ko"])}</p>'+''.join(f'<p>{e(x)}</p>' for x in A['paragraphs'])+f'<a class="go" href="{{up}}about/">{t["more"]}</a></div>{img(X)}</section>'+ask(),'',WALK)
    else:
        page('',NAME,t['desc'],
         f'<section class="hero"><div class="wrap"><h1>{t["h1"]}</h1></div>'
         +img({'image':'village.jpg','alt':t['village']},eager=True)
         +f'</section><section class="wrap intro">{LOGO}<p>{e(t["intro"])}</p></section>'
         +f'<section class="series">{head(a,f"""<a class="go" href="{{up}}works/{a["slug"]}/">{t["see"]}</a>""")}<div class="street"><div class="track" tabindex="0" role="region" aria-label="{t["street"]}">{street}</div></div>'
         +f'<div class="wrap walk"><p>{t["walk"]}</p><button type="button" aria-label="{t["back"]}">{ARW%"M20 12H4m6-6-6 6 6 6"}</button><button type="button" aria-label="{t["fwd"]}">{ARW%"M4 12h16m-6-6 6 6-6 6"}</button></div></section>'+QUOTE
         +f'<section class="series">{head(b,f"""<a class="go" href="{{up}}works/{b["slug"]}/">{t["see"]}</a>""")}{hang(b["rows"],"works/"+b["slug"]+"/")}</section>'
         +f'<section class="wrap artist">{img(A)}<div><h2>{e(S["artist"])}</h2><p class="ko" lang="{SUB}">{e(S["artist_ko"])}</p><p>{e(A["paragraphs"][0])}</p><a class="go" href="{{up}}about/">{t["more"]}</a></div></section>'+ask(),'',WALK)

    page('works/',f'{t["works"]} | {S["studio"]}',t['desc'],
     f'<section class="wrap title"><h1>{t["works"]}</h1></section>'
     +''.join(f'<section class="series">{head(s,f"""<a class="go" href="{{up}}works/{s["slug"]}/">{t["read"]}</a>""")}{hang(s["rows"])}</section>' for s in SR)
     +f'<section class="series"><div class="wrap head"><div><h2>{t["other"]}</h2></div></div>{hang([C["others"]])}</section>'+ask(),'works/',ZOOM)

    for n,s in enumerate(SR):
        o=SR[1-n]
        extra=f'<section class="wrap story">{img(W)}<div><h2>{e(W["heading"])}</h2>'+''.join(f'<p>{e(x)}</p>' for x in W['text'])+f'<p class="cap">{e(W["credit"])}</p></div></section>' if n==0 else '<section class="wrap near">'+''.join(f'<button class="tile{" wide" if p.get("wide") else ""}" type="button">{img(p)}</button>' for p in s['details'])+'</section>'
        page(f'works/{s["slug"]}/',f'{s["title"]} | {S["studio"]}',s['text'],
         f'<section class="wrap title said"><div><h1>{e(s["title"])}</h1><p class="ko" lang="{SUB}">{e(s["title_ko"])}</p></div><div>'+''.join(f'<p>{e(x)}</p>' for x in s['statement'])+f'<p class="cap">{e(t["said"])}</p></div></section>'
         +f'<section class="series">{hang(s["rows"])}</section>'+extra
         +f'<section class="wrap nextup"><p>{t["nxt"]}</p><a href="{{up}}works/{o["slug"]}/">{e(o["title"])}</a></section>'+ask(f'?about={s["slug"]}'),'works/',ZOOM)

    page('about/',f'{t["about"]} | {S["studio"]}',A['paragraphs'][0],
     f'<section class="wrap bio">{img(A,eager=True)}<div><h1>{e(S["artist"])}</h1><p class="ko" lang="{SUB}">{e(S["artist_ko"])}</p>'
     +''.join(f'<p>{e(x)}</p>' for x in A['paragraphs'])+('<ul>'+''.join(f'<li>{e(x)}</li>' for x in A['cv'])+'</ul>' if A['cv'] else '')
     +f'</div></section>{QUOTE}<section class="wrap show">{img(X)}<p>{e(X["caption"])}</p></section>'+ask(),'about/')

    ns=''.join(f'<article><h2>{e(n["title"])}</h2><p>{e(n["when"])}, {e(n["where"])}</p><p>{e(n.get("text",""))}</p></article>' for n in C['news']) or f'<p>{t["none"]}</p>'
    page('news/',f'{t["news"]} | {S["studio"]}',t['show'],f'<section class="wrap bio">{img(X,eager=True)}<div><h1>{t["show"]}</h1>{ns}</div></section>'+ask(),'news/')

    # English inquiries go to the shared form receiver (sheet + mail notice), told apart by the hidden "site" value
    opts=''.join(f'<option value="{e(x["title"])}" data-s="{x["slug"]}">{e(x["title"])}</option>' for x in SR)+f'<option>{t["o1"]}</option><option>{t["o2"]}</option><option>{t["o3"]}</option>'
    CT='type="email" autocomplete="email"' if LANG=='en' else 'type="text"'
    FORM=f'''<form class="inquiry" method="post" action="{e(S["form_action"])}"><input type="hidden" name="site" value="{e(S["form_site"])}"><input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label>{t["f1"]}<input name="name" autocomplete="name" required></label><label>{t["f2"]}<input {CT} name="contact" required></label><label>{t["f3"]}<select name="type">{opts}</select></label><label>{t["f4"]}<textarea name="message" rows="6" required></textarea></label>
<button class="btn">{t["send"]}</button><p class="cap">{t["priv"]}</p><p class="form-msg" role="status" hidden></p></form>'''
    JS='''<script>{const f=document.querySelector('form.inquiry'),b=f.querySelector('button'),m=f.querySelector('.form-msg');
const w=new URLSearchParams(location.search).get('about'),o=w&&[...f.type.options].find(x=>x.dataset.s===w);if(o)o.selected=true;
f.addEventListener('submit',async v=>{v.preventDefault();b.disabled=true;b.textContent='%(sending)s';m.hidden=true;
try{const r=await fetch(f.action,{method:'POST',body:new URLSearchParams(new FormData(f))});const j=await r.json();if(!j.ok)throw 0;f.reset();m.textContent='%(ok)s'}
catch(_){m.textContent='%(bad)s'}
m.hidden=false;b.disabled=false;b.textContent='%(send)s'})}</script>'''%t
    page('contact/',f'{t["contact"]} | {S["studio"]}',t['ask_p'],f'<section class="wrap title said write"><div><h1>{t["ask_h"]}</h1><p>{t["write_p"]}</p></div>'+FORM+'</section>','contact/',JS)

build('ko','')
build('en','en/')

# Korean fonts are large, so the site carries only the letters its pages use. Visitors' own typing falls back to the phone's font.
used=''.join(sorted(set(''.join(p.read_text(encoding='utf8') for p in D.rglob('*.html')))|set(map(chr,range(32,127)))))
(R/'.used.txt').write_text(used,encoding='utf8')
for n in('gowun-batang','pretendard-400','pretendard-600'):
    subprocess.run(['pyftsubset',str(R/f'fonts-src/{n}.woff2'),f'--text-file={R/".used.txt"}','--flavor=woff2','--layout-features=*',f'--output-file={D}/assets/fonts/{n}.woff2'],check=True)
(R/'.used.txt').unlink()
css=D/'assets/style.css'; css.write_text(css.read_text().replace('.woff2)','.woff2?v='+hashlib.md5(used.encode()).hexdigest()[:8]+')'))
print('built',len(list(D.rglob('index.html'))),'pages')
