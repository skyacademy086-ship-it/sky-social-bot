#!/usr/bin/env python3
"""Daily current-affairs cards. Usage: python3 render.py data/<date>.json
data JSON: {"date":"2026-12-06","india":[item..],"ap":[..],"tg":[..]}
item: {"tag":"Sports","h":"Headline","pts":["Tinglish bullet with <b>bold</b>",...],"gk":"static gk","ex":"exam angle"}
India 2-3 items, AP/TG 1-3 items (skip a region with 0). Outputs out/<date>/1_india.jpg, 2_ap.jpg, 3_tg.jpg (1080x1350) + short.mp4."""
import json,sys,os,subprocess,datetime
D=json.load(open(sys.argv[1])); T=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tpl.json')))
CSS,FOOT,logo=T['CSS'],T['FOOT'],T['logo']
dt=datetime.date.fromisoformat(D['date']); dl=dt.strftime('%d %b %Y').upper()
out=f"out/{D['date']}"; os.makedirs(out,exist_ok=True)
HEAD=lambda t: f'<div class="logo"><img src="data:image/png;base64,{logo}"></div><div class="pill">SSC | RRB | <b>APPSC</b> | TGPSC</div><div class="date">{dl}<small>డైలీ కరెంట్ అఫైర్స్</small></div>{t}'
def nc(n,it):
    li=''.join(f'<li>{p}</li>' for p in it['pts'])
    if it.get('gk'): li+=f'<li><span class="gk">STATIC GK</span>{it["gk"]}</li>'
    if it.get('ex'): li+=f'<li><span class=ex>EXAM ANGLE</span>{it["ex"]}</li>'
    return f'<div class="nc"><div class="hd"><div class="n">{n}</div><div><span class="tag">{it["tag"]}</span><div class="h">{it["h"]}</div></div></div><ul>{li}</ul></div>'
def page(region,items):
    cls='list three' if len(items)>2 else 'list'
    t=f"<div class=title>TODAY'S <span>{region}</span><br>IMPORTANT NEWS</div>"
    return f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{HEAD(t)}<div class="{cls}">'+''.join(nc(i+1,x) for i,x in enumerate(items))+f'</div>{FOOT}</body></html>'
pages=[]
for i,(k,r) in enumerate([('india','INDIA'),('ap','AP'),('tg','TELANGANA')]):
    if D.get(k): f=f'{out}/{i+1}_{k}'; open(f+'.html','w').write(page(r,D[k][:3])); pages.append(f)
js=f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1350}}}});
for(const f of {json.dumps([os.path.abspath(x) for x in pages])}){{await p.goto('file://'+f+'.html');await p.waitForTimeout(2500);await p.evaluate(()=>document.fonts.ready);
const over=await p.evaluate(()=>{{const l=document.querySelector('.list').getBoundingClientRect(),ft=document.querySelector('.foot').getBoundingClientRect();return [...document.querySelectorAll('.nc')].some(n=>n.scrollHeight>n.clientHeight+2)||l.bottom>ft.top+2}});
if(over)console.log('OVERFLOW '+f);await p.screenshot({{path:f+'.png'}});}}await b.close();}})();"""
open(f'{out}/shot.js','w').write(js); r=subprocess.run(['node',f'{out}/shot.js'],capture_output=True,text=True); print(r.stdout,r.stderr)
for f in pages: subprocess.run(['convert',f+'.png','-quality','92',f+'.jpg'],check=True) if subprocess.run(['which','convert'],capture_output=True).returncode==0 else subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.png','-q:v','2',f+'.jpg'],check=True)
# Vertical short: each card on a branded 1080x1920 frame (HTML), 9s each with crossfades
FR="""<html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Anton&family=Poppins:wght@600;800&family=Noto+Sans+Telugu:wght@700&display=swap" rel="stylesheet"><style>
body{margin:0;width:1080px;height:1920px;background:radial-gradient(circle at 50% 30%,#123a8c,#071a45);font-family:Poppins;color:#fff;overflow:hidden}
.top{position:absolute;top:70px;width:100%;text-align:center}.top .a{font:400 92px Anton;letter-spacing:2px;color:#ffd447}.top .b{font:700 44px 'Noto Sans Telugu';margin-top:6px}
.card{position:absolute;top:285px;left:0;width:1080px;height:1350px}
.bot{position:absolute;top:1665px;width:100%;text-align:center;font:800 40px Poppins}.bot span{display:inline-block;background:#0d6b37;border-radius:40px;padding:14px 40px;margin-top:12px;font-size:34px}
</style></head><body><div class=top><div class=a>DAILY CURRENT AFFAIRS</div><div class=b>@@T@@</div></div><img class=card src="@@I@@"><div class=bot>👍 Like • Share • Subscribe<br><span>📲 skyacademytelugu.in/install</span></div></body></html>"""
names={'india':'🇮🇳 India','ap':'ఆంధ్రప్రదేశ్','tg':'తెలంగాణ'}
for f in pages:
    k=f.rsplit('_',1)[1]; open(f+'_v.html','w').write(FR.replace('@@T@@',f"{names[k]} • {dl}").replace('@@I@@','file://'+os.path.abspath(f+'.png')))
js2=f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
for(const f of {json.dumps([os.path.abspath(x) for x in pages])}){{await p.goto('file://'+f+'_v.html');await p.waitForTimeout(2500);await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:f+'_v.png'}});}}await b.close();}})();"""
open(f'{out}/shot2.js','w').write(js2); subprocess.run(['node',f'{out}/shot2.js'],check=True)
seg=9; xf=0.6; n=len(pages); inputs=[]; fl=[]
for i,f in enumerate(pages): inputs+=['-loop','1','-framerate','30','-t',str(seg),'-i',f+'_v.png']
for i in range(n): fl.append(f"[{i}:v]scale=1080:1920,setsar=1,format=yuv420p[s{i}]")
last='s0'
for i in range(1,n):
    fl.append(f"[{last}][s{i}]xfade=transition=slideleft:duration={xf}:offset={i*seg-i*xf}[x{i}]"); last=f'x{i}'
total=n*seg-(n-1)*xf
subprocess.run(['ffmpeg','-y','-loglevel','error',*inputs,'-f','lavfi','-t',str(total),'-i','anullsrc=r=44100:cl=stereo','-filter_complex',';'.join(fl),'-map',f'[{last}]','-map',f'{n}:a','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-shortest',f'{out}/short.mp4'],check=True)
print('done',out,[os.path.basename(p) for p in pages])
