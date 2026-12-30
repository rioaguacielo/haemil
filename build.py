#!/usr/bin/env python3
"""Build the static site from content/site.json. Run: python3 build.py  (output: docs/)"""
import json,shutil,pathlib,html,re,hashlib
R=pathlib.Path(__file__).parent; D=R/'docs'
C=json.loads((R/'content/site.json').read_text(encoding='utf8')); S=C['site']; e=html.escape
CSS=hashlib.md5((R/'assets/style.css').read_bytes()).hexdigest()[:8]  # new address whenever the styles change
LOGO=re.sub(r'<svg ','<svg aria-hidden="true" ',(R/'assets/img/logo.svg').read_text(),count=1)
NAV=[('works/','Works'),('about/','About'),('news/','News'),('contact/','Contact')]
def head(up,cur):
    n=''.join(f'<a href="{up}{h}"{" aria-current=page" if h==cur else ""}>{t}</a>' for h,t in NAV)
    return f'<header class="head"><a class="brand" href="{up or "./"}">{LOGO}<span>{e(S["studio"])}</span></a><nav class="nav" aria-label="Main">{n}</nav></header>'
def page(path,title,desc,body,cur='',hero=False):
    up='../'*path.count('/')
    d='<p class="draft">Draft for review.</p>' if S['draft'] else ''
    robots='<meta name="robots" content="noindex,nofollow">' if S['draft'] else ''
    b=body.replace('{up}',up)
    out=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}<link rel="stylesheet" href="{up}assets/style.css?v={CSS}"></head>
<body><a class="skip" href="#main">Skip to content</a>{d}{'' if hero else head(up,cur)}<main id="main">{b.replace('{head}',head(up,cur))}</main>
<footer class="foot"><p>{e(S["studio"])}, {e(S["place"])}<br>Works and photographs &copy; {e(S["artist"])}</p><img src="{up}assets/img/seal.png" alt="Artist's red seal" width="64" height="57"></footer></body></html>'''
    p=D/path/'index.html'; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(out,encoding='utf8')
def row(ps,link=None):
    o=''
    for p in ps:
        l=link or p.get('link'); im=f'<img src="{{up}}assets/img/{p["image"]}" alt="{e(p["alt"])}" loading="lazy">'
        o+=f'<figure style="--h:{p["h"]}">'+(f'<a class="p" href="{{up}}works/{l}/">{im}</a>' if l else f'<div class="p">{im}</div>')+'</figure>'
    return f'<div class="row">{o}</div>'
def titled(s,h):
    return f'<{h}><a href="{{up}}works/{s["slug"]}/">{e(s["title"])}</a></{h}><p class="ko" lang="ko">{e(s["title_ko"])}</p><p>{e(s["text"])}</p>'
if D.exists(): shutil.rmtree(D)
D.mkdir(); shutil.copytree(R/'assets',D/'assets'); (D/'.nojekyll').touch()
if S['draft']: (D/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
SR=C['series']; W=C['writing']; name=f'{S["studio"]}, ceramics by {S["artist"]}'
home=[dict(p,link=s['slug']) for s in SR for p in s['pieces'] if p.get('home')]
page('',name,f'Ceramic houses, figures and calligraphy by {S["artist"]}, made in {S["place"]}.',
 f'<section class="hero">{{head}}<img class="hero-photo" src="assets/img/village.jpg" width="2800" height="1753" alt="A village of white ceramic houses covered in Korean handwriting, with a gold moon and a crown in the windows"><div class="hero-text"><h1>White houses with stories written on them</h1><p>Ceramics by {e(S["artist"])}, made by hand in {e(S["place"])}.</p><a class="btn" href="works/">See the works</a></div></section>'
 f'<section class="writing"><img src="assets/img/{W["image"]}" alt="{e(W["alt"])}" loading="lazy"><div><h2>{e(W["heading"])}</h2><blockquote>'+''.join(f'<p>{e(p)}</p>' for p in W['text'])+f'</blockquote><p class="credit">{e(W["credit"])}</p></div></section>'
 f'<section class="street"><h2>Works</h2>{row(home)}<div class="pair">'+''.join(f'<div>{titled(s,"h3")}</div>' for s in SR)+'</div></section>'
 '<section class="page prose"><h2>About the artist</h2>'+''.join(f'<p>{e(p)}</p>' for p in C['about']['paragraphs'][:1])+'<a class="more" href="about/">Read more about Jung Minse</a></section>',hero=True)
page('works/',f'Works | {S["studio"]}','Works by '+S['artist'],'<section class="page"><h1>Works</h1></section>'+''.join(f'<section class="street series">{titled(s,"h2")}{row(s["pieces"],s["slug"])}</section>' for s in SR)+(f'<section class="street series"><h2>Other works</h2>{row(C["others"])}</section>' if C['others'] else ''),'works/')
for s in SR:
    page(f'works/{s["slug"]}/',f'{s["title"]} | {S["studio"]}',s['text'],f'<article class="page"><h1>{e(s["title"])}</h1><p class="ko" lang="ko">{e(s["title_ko"])}</p><div class="statement">'+''.join(f'<p>{e(x)}</p>' for x in s['statement'])+f'<p class="credit">{e(S["artist"])}, translated from Korean</p></div><div class="wall">'+''.join(f'<figure><img src="{{up}}assets/img/{p["image"]}" alt="{e(p["alt"])}" loading="lazy">'+(f'<figcaption>{e(p["caption"])}</figcaption>' if p.get('caption') else '')+'</figure>' for p in s['pieces'])+'</div><a class="btn" href="{up}contact/?about='+s["slug"]+'">Ask about this series</a></article>','works/')
ab=C['about']
page('about/',f'About | {S["studio"]}',f'About {S["artist"]}',f'<section class="page prose bio">'+(f'<img class="portrait" src="{{up}}assets/img/{ab["image"]}" alt="{e(ab["alt"])}">' if ab['image'] else '')+f'<div><h1>{e(S["artist"])}</h1><p class="ko" lang="ko">{e(S["artist_ko"])}</p>'+''.join(f'<p>{e(p)}</p>' for p in ab['paragraphs'])+('<ul>'+''.join(f'<li>{e(x)}</li>' for x in ab['cv'])+'</ul>' if ab['cv'] else '')+'</div></section>'+(f'<figure class="show"><img src="{{up}}assets/img/{ab["exhibition"]["image"]}" alt="{e(ab["exhibition"]["alt"])}" loading="lazy"><figcaption>{e(ab["exhibition"]["caption"])}</figcaption></figure>' if ab.get('exhibition') else ''),'about/')
ns=''.join(f'<article><h2>{e(n["title"])}</h2><p>{e(n["when"])}, {e(n["where"])}</p><p>{e(n.get("text",""))}</p></article>' for n in C['news']) or '<p>No exhibitions or sales are scheduled right now. Send a message to hear about the next one.</p><a class="btn" href="{up}contact/">Send a message</a>'
page('news/',f'News | {S["studio"]}','Exhibitions and sales',f'<section class="page"><h1>Exhibitions and sales</h1>{ns}</section>','news/')
# English inquiries go to the shared form receiver (sheet + mail notice), told apart by the hidden "site" value
opts=''.join(f'<option value="{e(x["title"])}" data-s="{x["slug"]}">{e(x["title"])}</option>' for x in SR)+'<option>Another work</option><option>Exhibitions and sales</option><option>Something else</option>'
FORM=f'''<form class="inquiry" method="post" action="{e(S["form_action"])}"><input type="hidden" name="site" value="{e(S["form_site"])}"><input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label>Your name<input name="name" autocomplete="name" required></label><label>Email<input type="email" name="contact" autocomplete="email" required></label><label>What is it about?<select name="type">{opts}</select></label><label>Message<textarea name="message" rows="6" required></textarea></label>
<p>We use your details only to answer your message.</p><button class="btn">Send message</button><p class="form-msg" role="status" hidden></p></form>'''
JS='''<script>{const f=document.querySelector('form.inquiry'),b=f.querySelector('button'),m=f.querySelector('.form-msg');
const w=new URLSearchParams(location.search).get('about'),o=w&&[...f.type.options].find(x=>x.dataset.s===w);if(o)o.selected=true;
f.addEventListener('submit',async v=>{v.preventDefault();b.disabled=true;b.textContent='Sending';m.hidden=true;
try{const r=await fetch(f.action,{method:'POST',body:new URLSearchParams(new FormData(f))});const j=await r.json();if(!j.ok)throw 0;f.reset();m.textContent='Thank you. Your message has been sent.'}
catch(_){m.textContent='Your message could not be sent. Please try again in a few minutes.'}
m.hidden=false;b.disabled=false;b.textContent='Send message'})}</script>'''
page('contact/',f'Contact | {S["studio"]}','Ask about a work','<section class="page"><h1>Ask about a work</h1><p>Tell us which piece you are interested in and which country you live in. Please write in English or Korean.</p>'+FORM+'</section>'+JS,'contact/')
print('built',len(list(D.rglob('index.html'))),'pages')
