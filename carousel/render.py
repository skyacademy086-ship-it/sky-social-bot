#!/usr/bin/env python3
"""Daily SKY study carousel: python3 render.py data/<date>.json -> out/<date>/NN.jpg + <Topic>.pdf (1080x1350, paper-card SKY style)."""
import json,sys,os,subprocess,re
d=json.load(open(sys.argv[1])); out=f"out/{d['date']}"; os.makedirs(out,exist_ok=True)
LOGO='data:image/jpeg;base64,'+open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'logo.b64')).read()
N=len(d['slides'])
CSS="""
*{box-sizing:border-box}body{margin:0}
.s{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:'Poppins','Noto Sans Telugu',sans-serif;color:#1b1b1b;
 background:#f1e3c8 radial-gradient(circle at 30% 20%,#f8eedb 0,#f1e3c8 55%,#e6d2ad 100%);}
.s:before{content:'';position:absolute;inset:0;background-image:repeating-linear-gradient(0deg,rgba(120,90,40,.035) 0 2px,transparent 2px 6px),repeating-linear-gradient(90deg,rgba(120,90,40,.03) 0 1px,transparent 1px 7px);}
.hd{position:absolute;top:34px;left:44px;right:44px;height:84px;display:flex;align-items:center;justify-content:space-between;z-index:2}
.pill{background:#14532d;color:#fff;font:800 26px Poppins;padding:10px 24px;border-radius:40px;letter-spacing:1px;box-shadow:0 3px 0 #0b3a1e}
.badge{display:flex;align-items:center;gap:10px;background:#fff;border-radius:44px;padding:8px 22px 8px 10px;box-shadow:0 3px 10px rgba(0,0,0,.18)}
.badge img{width:56px;height:56px}.badge b{font:800 27px Poppins;color:#0b2a5b}
.num{position:absolute;top:134px;right:44px;background:#0b2a5b;color:#f6c344;font:800 24px Poppins;padding:6px 16px;border-radius:20px;z-index:2}
.t{position:absolute;top:140px;left:60px;right:160px;font:900 64px/1.1 'Roboto Slab','Noto Sans Telugu',serif;color:#0b2a5b;z-index:2}
.t:after{content:'';display:block;height:7px;width:220px;background:#c8962e;margin-top:14px;border-radius:4px}
.tag{display:inline-block;margin-top:12px;background:#e2c89a;border:2px solid #b58d4c;font:700 28px 'Noto Sans Telugu',Poppins;padding:6px 20px;border-radius:12px;color:#3a2a10}
.body{position:absolute;left:48px;right:48px;top:370px;bottom:146px;z-index:2;display:flex;flex-direction:column;gap:22px;justify-content:center}
.it.row>div:last-child{display:flex;justify-content:space-between;align-items:baseline;width:100%;gap:12px}.it.row .b{white-space:nowrap;font-weight:800;color:#14532d}
table{width:100%;border-collapse:collapse;border:3px solid #2b2112;border-radius:14px;overflow:hidden;background:rgba(255,250,240,.55)}
th{background:#e0c393;font:900 31px 'Roboto Slab',serif;padding:14px;border:2px solid #2b2112;color:#0b2a5b}
td{font:500 30px/1.38 'Poppins','Noto Sans Telugu';padding:12px 14px;border:2px solid #2b2112;vertical-align:top}
td.k{font:800 28px Poppins;background:#efe0c2;width:210px;color:#14532d}
.mem{background:#e2c89a;border:2px dashed #8a6524;border-radius:18px;padding:20px 26px;font:700 33px/1.42 'Poppins','Noto Sans Telugu';text-align:center;color:#2b2112}
.mem .h{font:900 30px 'Roboto Slab';color:#b3261e;display:block;margin-bottom:4px}
.it{display:flex;gap:18px;align-items:center;background:rgba(255,250,240,.7);border:2px solid #2b2112;border-radius:16px;padding:14px 20px}
.it .n{flex:none;width:54px;height:54px;border-radius:50%;background:#0b2a5b;color:#f6c344;font:800 28px Poppins;display:flex;align-items:center;justify-content:center}
.it .a{font:800 35px 'Roboto Slab','Noto Sans Telugu';color:#0b2a5b}.it .b{font:600 29px/1.38 'Poppins','Noto Sans Telugu';color:#3a2a10;margin-top:2px}
.note{background:#14532d;color:#fff;border-radius:16px;padding:18px 24px;font:600 29px/1.45 'Poppins','Noto Sans Telugu'}
.note b{color:#f6c344}
.ft{position:absolute;left:0;right:0;bottom:0;height:118px;background:#0b2a5b;color:#fff;z-index:3;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:4px;border-top:6px solid #c8962e}
.ft .r1{font:800 26px Poppins}.ft .r1 span{color:#f6c344}.ft .r2{font:600 22px Poppins;color:#dfe6f5}
.cv .t{top:250px;left:60px;right:60px;font-size:96px;text-align:center}.cv .t:after{margin:20px auto 0;width:300px}
.cv .sub{position:absolute;top:720px;left:80px;right:80px;text-align:center;font:700 40px/1.45 'Noto Sans Telugu',Poppins;color:#3a2a10;z-index:2}
.chips{position:absolute;top:880px;left:0;right:0;display:flex;justify-content:center;gap:14px;z-index:2;flex-wrap:wrap}
.chips span{background:#14532d;color:#fff;font:800 28px Poppins;padding:10px 22px;border-radius:30px}
.swipe{position:absolute;top:1000px;left:0;right:0;text-align:center;font:800 34px Poppins;color:#b3261e;z-index:2}
.biglogo{position:absolute;top:1075px;left:50%;transform:translateX(-50%);width:110px;z-index:2;border-radius:50%;background:#fff;padding:8px}
.q{background:rgba(255,250,240,.7);border:2px solid #2b2112;border-radius:16px;padding:16px 22px}
.q .qq{font:800 33px/1.35 Poppins;color:#0b2a5b}.q .oo{font:600 31px Poppins;margin-top:10px}
.ans{transform:rotate(180deg);text-align:center;font:700 28px Poppins;color:#6b5636}
.cta .t{top:250px;text-align:center;left:60px;right:60px;font-size:60px}.cta .t:after{margin:20px auto 0}
.links{position:absolute;top:620px;left:110px;right:110px;display:flex;flex-direction:column;gap:22px;z-index:2}
.links div{background:#fff;border:3px solid #0b2a5b;border-radius:18px;padding:18px 26px;font:800 32px Poppins;color:#0b2a5b}
.links small{display:block;font:600 24px 'Noto Sans Telugu',Poppins;color:#14532d}
"""
FT="""<div class="ft"><div class="r1">📲 App: <span>skyacademytelugu.in/install</span> &nbsp;•&nbsp; 💬 WhatsApp <span>9491370061</span></div><div class="r2">▶ YouTube: youtube.com/@skyacademytelugu &nbsp;•&nbsp; 📢 t.me/SKYACADEMYTELUGU</div></div>"""
def head(i,s): return f"""<div class="hd"><div class="pill">{d['subject']} • DAILY NOTES</div><div class="badge"><img src="{LOGO}"><b>SKY ACADEMY</b></div></div>"""+(f'<div class="num">{i}/{N}</div>' if i>1 else '')
def title(s): return f'<div class="t">{s["title"]}'+(f'<br><span class="tag">{s["tag"]}</span>' if s.get('tag') else '')+'</div>'
def mem(m): return f'<div class="mem"><span class="h">🔥 MEMORY</span>{m}</div>' if m else ''
def slide(i,s):
    t=s['type']; h=head(i,s)
    if t=='cover':
        return f'<div class="s cv">{h}<div class="t">{s["title"]}</div><div class="sub">{s["sub"]}</div><div class="chips">'+''.join(f'<span>{c}</span>' for c in s['chips'])+f'</div><div class="swipe">SWIPE ➜ {N-1} slides లో పూర్తి</div><img class="biglogo" src="{LOGO}">{FT}</div>'
    if t=='table':
        c=s['cols']; rows=''.join(f'<tr><td class="k">{r[0]}</td><td>{r[1]}</td>'+(f'<td>{r[2]}</td>' if len(r)>2 else '')+'</tr>' for r in s['rows'])
        th=f'<tr><th></th><th>{c[0]}</th><th>{c[1]}</th></tr>' if len(s['rows'][0])>2 else f'<tr><th>{c[0]}</th><th>{c[1]}</th></tr>'
        return f'<div class="s">{h}{title(s)}<div class="body"><table>{th}{rows}</table>{mem(s.get("memory"))}</div>{FT}</div>'
    if t=='list':
        row=all(len(b)<18 for a,b in s['items'])
        its=''.join(f'<div class="it{" row" if row else ""}"><div class="n">{k+1}</div><div><div class="a">{a}</div><div class="b">{b}</div></div></div>' for k,(a,b) in enumerate(s['items']))
        return f'<div class="s">{h}{title(s)}<div class="body">{its}'+(f'<div class="note">{s["note"]}</div>' if s.get('note') else '')+f'</div>{FT}</div>'
    if t=='memory':
        its=''.join(f'<div class="mem" style="text-align:left;font-size:34px">💡 {x}</div>' for x in s['items'])
        return f'<div class="s">{h}{title(s)}<div class="body">{its}</div>{FT}</div>'
    if t=='quiz':
        qs=''.join(f'<div class="q"><div class="qq">Q{k+1}. {q}</div><div class="oo">{o}</div></div>' for k,(q,o) in enumerate(s['qs']))
        return f'<div class="s">{h}{title(s)}<div class="body">{qs}<div class="ans">{s["ans"]}</div></div>{FT}</div>'
    if t=='cta':
        return f'<div class="s cta">{h}<div class="t">{s["title"]}</div><div class="links"><div>▶ youtube.com/@skyacademytelugu<small>Full classes – free</small></div><div>📲 skyacademytelugu.in/install<small>Daily Compass Guidance, tests & PDFs</small></div><div>💬 wa.me/9491370061<small>Sales & support WhatsApp</small></div><div>📢 t.me/SKYACADEMYTELUGU<small>Free PDFs & daily updates</small></div></div>{FT}</div>'
html='<html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700;800;900&family=Roboto+Slab:wght@800;900&family=Noto+Sans+Telugu:wght@500;600;700;800&display=swap" rel="stylesheet"><style>'+CSS+'</style></head><body>'+''.join(slide(i+1,s) for i,s in enumerate(d['slides']))+'</body></html>'
open(f'{out}/c.html','w').write(html)
js=f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1350}}}});
await p.goto('file://{os.path.abspath(out)}/c.html');await p.waitForTimeout(2500);await p.evaluate(()=>document.fonts.ready);
const ss=await p.$$('.s');for(let i=0;i<ss.length;i++){{
 const ov=await ss[i].evaluate(e=>{{const b=e.querySelector('.body');if(!b)return 0;return b.scrollHeight>b.clientHeight+2?1:0}});if(ov)console.log('OVERFLOW',i+1);
 await ss[i].screenshot({{path:'{os.path.abspath(out)}/'+String(i+1).padStart(2,'0')+'.jpg',type:'jpeg',quality:92}});}}
await p.pdf({{path:'{os.path.abspath(out)}/slides.pdf',width:'1080px',height:'1350px',printBackground:true}});await b.close();}})();"""
open(f'{out}/r.js','w').write(js); subprocess.run(['node',f'{out}/r.js'],check=True)
name='SKY_'+re.sub(r'[^A-Za-z0-9]+','_',d['topic']).strip('_')+'.pdf'; os.replace(f'{out}/slides.pdf',f'{out}/{name}')
print('done',out,name)
