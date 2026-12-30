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
<body><a class="skip" href="#main">Skip to content</a>{'<p class="draft">Draft for review</p>' if S['draft'] else ''}
<header class="top"><div class="wrap"><a class="brand" href="{up or './'}">{LOGO}<span>{e(S['studio'])}</span></a><nav aria-label="Main">{nav}</nav></div></header>
<main id="main">{body.replace('{up}',up)}</main>
<footer><div class="wrap"><img src="{up}assets/img/seal.png" alt="Artist's red seal" width="64" height="57"><p>{e(S['studio'])}<br>{e(S['place'])}</p><p>Works and photographs<br>&copy; {e(S['artist'])}</p><p class="fnav">{nav}</p></div></footer>{js}</body></html>'''
    p=D/path/'index.html'; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(out,encoding='utf8')
def grid(ps,link=None):
    """Three columns; a wide piece takes two. Pieces open large, or lead to their series when link is given."""
    o=''; one=[p for p in ps if not p.get('wide')]
    for p in ps:
        c='tile wide' if p.get('wide') else 'tile fill' if len(one)%2 and p is one[-1] else 'tile'  # fill: takes the whole row on a phone
        o+=f'<a class="{c}" href="{{up}}{link}">{img(p)}</a>' if link else f'<button class="{c}" type="button">{img(p)}</button>'
    return f'<div class="grid">{o}</div>'
def head(s,more=''):
    return f'<div class="head"><div><h2>{e(s["title"])}</h2><p class="ko" lang="ko">{e(s["title_ko"])}</p></div><p>{e(s["text"])}</p>{more}</div>'
ZOOM='''<dialog class="zoom" aria-label="Larger view"><button class="x" type="button">Close</button><button class="pv" type="button" aria-label="Previous">&lsaquo;</button><img alt=""><button class="nx" type="button" aria-label="Next">&rsaquo;</button></dialog>
<script>{const t=[...document.querySelectorAll('button.tile img')],d=document.querySelector('.zoom'),m=d.querySelector('img');let i=0;
const s=n=>{i=(n+t.length)%t.length;m.src=t[i].src;m.alt=t[i].alt};t.forEach((x,n)=>x.parentNode.onclick=()=>{s(n);d.showModal()});
d.querySelector('.x').onclick=()=>d.close();d.querySelector('.pv').onclick=()=>s(i-1);d.querySelector('.nx').onclick=()=>s(i+1);
d.onclick=v=>{if(v.target===d)d.close()};d.onkeydown=v=>{if(v.key==='ArrowLeft')s(i-1);if(v.key==='ArrowRight')s(i+1)}}</script>'''

if D.exists(): shutil.rmtree(D)
D.mkdir(); shutil.copytree(R/'assets',D/'assets'); (D/'.nojekyll').touch()
if S['draft']: (D/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
Q=C['quote']; W=C['writing']; A=C['about']; X=A['exhibition']
QUOTE=f'<section class="quote">{img(Q)}<div><blockquote>{e(Q["text"])}</blockquote><p>{e(Q["credit"])}</p></div></section>'
ASK='<section class="ask"><div class="wrap"><h2>Ask about a work</h2><div><p>Tell us which piece you like and where you live, and we will write back.</p><a class="btn" href="{up}contact/%s">Send a message</a></div></div></section>'

page('',NAME,f'Ceramic houses, figures and calligraphy by {S["artist"]}, made in {S["place"]}.',
 '<section class="hero"><div class="wrap"><h1>White houses with stories written on them</h1></div>'
 +img({'image':'village.jpg','alt':'A village of white ceramic houses covered in Korean handwriting, with a gold moon and a crown in the windows'},eager=True)
 +f'</section><section class="wrap intro"><p>{e(S["artist"])} is a ceramic artist in {e(S["place"])}. He builds small houses out of clay, writes on them by hand, and sets something small behind each window.</p>{LOGO}</section>'.replace('He builds','The artist builds')
 +''.join(f'<section class="wrap series">{head(s,f"""<a class="go" href="{{up}}works/{s["slug"]}/">See the series</a>""")}{grid(s["home"],"works/"+s["slug"]+"/")}</section>'+(QUOTE if n==0 else '') for n,s in enumerate(SR))
 +f'<section class="wrap artist"><div>{img(A)}</div><div>{img(X)}</div><div class="t"><h2>{e(S["artist"])}</h2><p class="ko" lang="ko">{e(S["artist_ko"])}</p><p>{e(A["paragraphs"][0])}</p><a class="go" href="about/">About the artist</a></div></section>'+ASK%'')

page('works/',f'Works | {S["studio"]}','Works by '+S['artist'],
 '<section class="wrap title"><h1>Works</h1></section>'
 +''.join(f'<section class="wrap series">{head(s,f"""<a class="go" href="{{up}}works/{s["slug"]}/">Read about the series</a>""")}{grid(s["home"]+s["more"])}</section>' for s in SR)
 +f'<section class="wrap series"><div class="head"><div><h2>Other works</h2></div></div>{grid(C["others"])}</section>'+ASK%'','works/',ZOOM)

for n,s in enumerate(SR):
    o=SR[1-n]
    story=f'<section class="story"><div class="wrap">{img(W)}<div><h2>{e(W["heading"])}</h2>'+''.join(f'<p>{e(x)}</p>' for x in W['text'])+f'<p class="cap">{e(W["credit"])}</p></div></div></section>' if n==0 else ''
    page(f'works/{s["slug"]}/',f'{s["title"]} | {S["studio"]}',s['text'],
     f'<section class="wrap title"><h1>{e(s["title"])}</h1><p class="ko" lang="ko">{e(s["title_ko"])}</p></section>'
     f'<section class="wrap words">'+''.join(f'<p>{e(x)}</p>' for x in s['statement'])+f'<p class="cap">{e(S["artist"])}, translated from Korean</p></section>'
     f'<section class="wrap series first">{grid(s["home"]+s["more"]+([] if n==0 else s["details"]))}</section>'+story
     +ASK%f'?about={s["slug"]}'+f'<section class="wrap nextup"><p>Next series</p><a href="{{up}}works/{o["slug"]}/">{e(o["title"])}</a></section>','works/',ZOOM)

page('about/',f'About | {S["studio"]}',f'About {S["artist"]}',
 f'<section class="wrap title"><h1>{e(S["artist"])}</h1><p class="ko" lang="ko">{e(S["artist_ko"])}</p></section><section class="wrap bio">{img(A,eager=True)}<div>'
 +''.join(f'<p>{e(x)}</p>' for x in A['paragraphs'])+('<ul>'+''.join(f'<li>{e(x)}</li>' for x in A['cv'])+'</ul>' if A['cv'] else '')
 +f'</div></section>{QUOTE}<section class="wrap show">{img(X)}<div><h2>On show</h2><p>{e(X["caption"])}</p></div></section>'+ASK%'','about/')

ns=''.join(f'<article><h2>{e(n["title"])}</h2><p>{e(n["when"])}, {e(n["where"])}</p><p>{e(n.get("text",""))}</p></article>' for n in C['news']) or '<p>No exhibitions or sales are scheduled right now. Send a message and we will tell you about the next one.</p><a class="btn" href="{up}contact/">Send a message</a>'
page('news/',f'News | {S["studio"]}','Exhibitions and sales',f'<section class="wrap title"><h1>Exhibitions and sales</h1></section><section class="wrap bio news">{img(X,eager=True)}<div>{ns}</div></section>','news/')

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
page('contact/',f'Contact | {S["studio"]}','Ask about a work','<section class="wrap title"><h1>Ask about a work</h1></section><section class="wrap bio write"><div><p>Tell us which piece you are interested in and which country you live in. Please write in English or Korean.</p>'+img({'image':'poem-house.jpg','alt':'White house with a short poem written from the roof to the ground'},eager=True)+'</div>'+FORM+'</section>','contact/',JS)
print('built',len(list(D.rglob('index.html'))),'pages')
