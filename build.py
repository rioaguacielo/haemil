#!/usr/bin/env python3
"""Build the static site from content/site.json. Run: python3 build.py  (output: docs/)"""
import json,shutil,pathlib,html,re,hashlib
from PIL import Image
R=pathlib.Path(__file__).parent; D=R/'docs'; I=R/'assets/img'
C=json.loads((R/'content/site.json').read_text(encoding='utf8')); S=C['site']; SR=C['series']; e=html.escape
CSS=hashlib.md5((R/'assets/style.css').read_bytes()).hexdigest()[:8]  # new address whenever the styles change
LOGO=re.sub(r'<svg ','<svg aria-hidden="true" ',(I/'logo.svg').read_text(),count=1)
NAV=[('works/','Works'),('about/','About'),('news/','News'),('contact/','Contact')]
NAME=f'{S["studio"]}, ceramics by {S["artist"]}'

def ver(f): return hashlib.md5((I/f).read_bytes()).hexdigest()[:8]  # a replaced photo gets a new address, so browsers never show the old one
def img(p,cls='',eager=False):
    w,h=Image.open(I/p['image']).size
    return f'<img{f" class={cls}" if cls else ""} src="{{up}}assets/img/{p["image"]}?v={ver(p["image"])}" width="{w}" height="{h}" alt="{e(p["alt"])}"{"" if eager else " loading=lazy"}>'
def page(path,title,desc,body,cur='',js=''):
    up='../'*path.count('/')
    nav=''.join(f'<a href="{up}{h}"{" aria-current=page" if h==cur else ""}>{t}</a>' for h,t in NAV)
    out=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{'<meta name="robots" content="noindex,nofollow">' if S['draft'] else ''}<link rel="icon" href="{up}assets/img/seal.png"><link rel="stylesheet" href="{up}assets/style.css?v={CSS}"></head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="top{' on-wall' if path=='' else ''}"><div class="wrap"><a class="brand" href="{up or './'}">{LOGO}<span>{e(S['studio'])}</span></a><nav aria-label="Main">{nav}</nav></div></header>
<main id="main">{body.replace('{up}',up)}</main>
<footer><div class="wrap"><img src="{up}assets/img/seal.png" alt="Artist's red seal" width="64" height="57"><p>{e(S['studio'])}<br>{e(S['place'])}</p><p>Works and photographs<br>&copy; {e(S['artist'])}</p><p class="fnav">{nav}</p>{'<p class="draft">Draft for review</p>' if S['draft'] else ''}</div></footer>{js}</body></html>'''
    p=D/path/'index.html'; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(out,encoding='utf8')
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
    return f'<div class="wrap head"><div><h2>{e(s["title"])}</h2><p class="ko" lang="ko">{e(s["title_ko"])}</p></div><div><p>{e(s["text"])}</p>{more}</div></div>'
ZOOM='''<dialog class="zoom" aria-label="Larger view"><button class="x" type="button">Close</button><button class="pv" type="button" aria-label="Previous">&lsaquo;</button><img alt=""><button class="nx" type="button" aria-label="Next">&rsaquo;</button></dialog>
<script>{const t=[...document.querySelectorAll('button.tile img')],d=document.querySelector('.zoom'),m=d.querySelector('img');let i=0;
const s=n=>{i=(n+t.length)%t.length;m.src=t[i].src;m.alt=t[i].alt};t.forEach((x,n)=>x.parentNode.onclick=()=>{s(n);d.showModal()});
d.querySelector('.x').onclick=()=>d.close();d.querySelector('.pv').onclick=()=>s(i-1);d.querySelector('.nx').onclick=()=>s(i+1);
d.onclick=v=>{if(v.target===d)d.close()};d.onkeydown=v=>{if(v.key==='ArrowLeft')s(i-1);if(v.key==='ArrowRight')s(i+1)}}</script>'''
WALK='''<script>{const t=document.querySelector('.track'),[p,n]=document.querySelectorAll('.walk button');const g=k=>t.scrollBy({left:k*t.clientWidth*.7,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});
p.onclick=()=>g(-1);n.onclick=()=>g(1);const u=()=>{p.disabled=t.scrollLeft<4;n.disabled=t.scrollLeft>t.scrollWidth-t.clientWidth-4};t.addEventListener('scroll',u,{passive:true});addEventListener('resize',u);addEventListener('load',u);u()}</script>'''
ARW='<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="%s" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'

if D.exists(): shutil.rmtree(D)
D.mkdir(); shutil.copytree(R/'assets',D/'assets'); (D/'.nojekyll').touch()
if S['draft']: (D/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
Q=C['quote']; W=C['writing']; A=C['about']; X=A['exhibition']
QUOTE=f'<section class="wrap quote"><div><blockquote>{e(Q["text"])}</blockquote><p class="cap">{e(Q["credit"])}</p></div>{img(Q)}</section>'
# the page ends on the same wall it began with, with one house left standing
ASK='<section class="ask"><div class="wrap"><div><h2>Ask about a work</h2><p>Tell us which piece you like and where you live, and we will write back.</p><a class="btn" href="{up}contact/%s">Send a message</a></div>'+img({'image':'st-moon-house.jpg','alt':''})+'</div></section>'

a,b=SR
street=''.join(f'<a href="{{up}}works/{a["slug"]}/">{img(p,eager=True)}</a>' for p in a['street'])
page('',NAME,f'Ceramic houses, figures and calligraphy by {S["artist"]}, made in {S["place"]}.',
 '<section class="hero"><div class="wrap"><h1>White houses with stories written on them</h1></div>'
 +img({'image':'village.jpg','alt':'A village of white ceramic houses covered in Korean handwriting, with a gold moon and a crown in the windows'},eager=True)
 +f'</section><section class="wrap intro">{LOGO}<p>{e(S["artist"])} is a ceramic artist in {e(S["place"])}. The artist builds small houses out of clay, writes on them by hand, and sets something small behind each window.</p></section>'
 +f'<section class="series">{head(a,f"""<a class="go" href="{{up}}works/{a["slug"]}/">See the series</a>""")}<div class="street"><div class="track" tabindex="0" role="region" aria-label="A street of houses, scroll sideways">{street}</div></div>'
 +f'<div class="wrap walk"><p>Walk along the street</p><button type="button" aria-label="Back along the street">{ARW%"M20 12H4m6-6-6 6 6 6"}</button><button type="button" aria-label="Further along the street">{ARW%"M4 12h16m-6-6 6 6-6 6"}</button></div></section>'+QUOTE
 +f'<section class="series">{head(b,f"""<a class="go" href="{{up}}works/{b["slug"]}/">See the series</a>""")}{hang(b["rows"],"works/"+b["slug"]+"/")}</section>'
 +f'<section class="wrap artist">{img(A)}<div><h2>{e(S["artist"])}</h2><p class="ko" lang="ko">{e(S["artist_ko"])}</p><p>{e(A["paragraphs"][0])}</p><a class="go" href="{{up}}about/">About the artist</a></div></section>'+ASK%'','',WALK)

page('works/',f'Works | {S["studio"]}','Works by '+S['artist'],
 '<section class="wrap title"><h1>Works</h1></section>'
 +''.join(f'<section class="series">{head(s,f"""<a class="go" href="{{up}}works/{s["slug"]}/">Read about the series</a>""")}{hang(s["rows"])}</section>' for s in SR)
 +f'<section class="series"><div class="wrap head"><div><h2>Other works</h2></div></div>{hang([C["others"]])}</section>'+ASK%'','works/',ZOOM)

for n,s in enumerate(SR):
    o=SR[1-n]
    extra=f'<section class="wrap story">{img(W)}<div><h2>{e(W["heading"])}</h2>'+''.join(f'<p>{e(x)}</p>' for x in W['text'])+f'<p class="cap">{e(W["credit"])}</p></div></section>' if n==0 else '<section class="wrap near">'+''.join(f'<button class="tile{" wide" if p.get("wide") else ""}" type="button">{img(p)}</button>' for p in s['details'])+'</section>'
    page(f'works/{s["slug"]}/',f'{s["title"]} | {S["studio"]}',s['text'],
     f'<section class="wrap title said"><div><h1>{e(s["title"])}</h1><p class="ko" lang="ko">{e(s["title_ko"])}</p></div><div>'+''.join(f'<p>{e(x)}</p>' for x in s['statement'])+f'<p class="cap">{e(S["artist"])}, translated from Korean</p></div></section>'
     +f'<section class="series">{hang(s["rows"])}</section>'+extra
     +f'<section class="wrap nextup"><p>Next series</p><a href="{{up}}works/{o["slug"]}/">{e(o["title"])}</a></section>'+ASK%f'?about={s["slug"]}','works/',ZOOM)

page('about/',f'About | {S["studio"]}',f'About {S["artist"]}',
 f'<section class="wrap bio">{img(A,eager=True)}<div><h1>{e(S["artist"])}</h1><p class="ko" lang="ko">{e(S["artist_ko"])}</p>'
 +''.join(f'<p>{e(x)}</p>' for x in A['paragraphs'])+('<ul>'+''.join(f'<li>{e(x)}</li>' for x in A['cv'])+'</ul>' if A['cv'] else '')
 +f'</div></section>{QUOTE}<section class="wrap show">{img(X)}<p>{e(X["caption"])}</p></section>'+ASK%'','about/')

ns=''.join(f'<article><h2>{e(n["title"])}</h2><p>{e(n["when"])}, {e(n["where"])}</p><p>{e(n.get("text",""))}</p></article>' for n in C['news']) or '<p>No exhibitions or sales are scheduled right now. Send a message and we will tell you about the next one.</p>'
page('news/',f'News | {S["studio"]}','Exhibitions and sales',f'<section class="wrap bio">{img(X,eager=True)}<div><h1>Exhibitions and sales</h1>{ns}</div></section>'+ASK%'','news/')

# English inquiries go to the shared form receiver (sheet + mail notice), told apart by the hidden "site" value
opts=''.join(f'<option value="{e(x["title"])}" data-s="{x["slug"]}">{e(x["title"])}</option>' for x in SR)+'<option>Another work</option><option>Exhibitions and sales</option><option>Something else</option>'
FORM=f'''<form class="inquiry" method="post" action="{e(S["form_action"])}"><input type="hidden" name="site" value="{e(S["form_site"])}"><input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label>Your name<input name="name" autocomplete="name" required></label><label>Email<input type="email" name="contact" autocomplete="email" required></label><label>What is it about?<select name="type">{opts}</select></label><label>Message<textarea name="message" rows="6" required></textarea></label>
<button class="btn">Send message</button><p class="cap">We use your details only to answer your message.</p><p class="form-msg" role="status" hidden></p></form>'''
JS='''<script>{const f=document.querySelector('form.inquiry'),b=f.querySelector('button'),m=f.querySelector('.form-msg');
const w=new URLSearchParams(location.search).get('about'),o=w&&[...f.type.options].find(x=>x.dataset.s===w);if(o)o.selected=true;
f.addEventListener('submit',async v=>{v.preventDefault();b.disabled=true;b.textContent='Sending';m.hidden=true;
try{const r=await fetch(f.action,{method:'POST',body:new URLSearchParams(new FormData(f))});const j=await r.json();if(!j.ok)throw 0;f.reset();m.textContent='Thank you. Your message has been sent.'}
catch(_){m.textContent='Your message could not be sent. Please try again in a few minutes.'}
m.hidden=false;b.disabled=false;b.textContent='Send message'})}</script>'''
page('contact/',f'Contact | {S["studio"]}','Ask about a work','<section class="wrap title said write"><div><h1>Ask about a work</h1><p>Tell us which piece you are interested in and which country you live in. Please write in English or Korean.</p></div>'+FORM+'</section>','contact/',JS)
print('built',len(list(D.rglob('index.html'))),'pages')
