#!/usr/bin/env python3
"""Post daily current-affairs cards once their post_at time passes: Telegram album to the main channel + Instagram carousel.
Reads ca/out/<date>/manifest.json; done-state in state/ca_posted.json. Images are served from this public repo (raw.githubusercontent.com)."""
import os,json,glob,time,datetime,urllib.request,urllib.parse
RAW='https://raw.githubusercontent.com/skyacademy086-ship-it/sky-social-bot/main/ca/out/'
CHAT=os.environ.get('CA_CHAT','-1002492710276'); TG=os.environ.get('TELEGRAM_BOT_TOKEN','')
G='https://graph.facebook.com/v21.0/'; IG=os.environ.get('IG_USER_ID') or '17841417370771359'; PAGE='1350464301490897'
DONE=os.environ.get('CA_DONE','state/ca_posted.json'); done=json.load(open(DONE)) if os.path.exists(DONE) else {}
now=datetime.datetime.now(datetime.timezone.utc)
FOOT="\n\n📲 App: skyacademytelugu.in/install\n🌐 skyacademytelugu.in\n💬 WhatsApp (sales & support): wa.me/9491370061\n📢 Telegram: t.me/SKYACADEMYTELUGU"
def req(url,data=None):
    r=urllib.request.Request(url,data=urllib.parse.urlencode(data).encode() if data else None)
    try: return json.load(urllib.request.urlopen(r,timeout=120))
    except urllib.error.HTTPError as e: return json.loads(e.read() or b'{}')
def ig_token():
    t=os.environ.get('IG_PAGE_TOKEN','')
    if t or not os.environ.get('IG_USER_TOKEN'): return t
    acc=req(G+'me/accounts?fields=access_token&access_token='+os.environ['IG_USER_TOKEN'])
    return next((p['access_token'] for p in acc.get('data',[]) if p['id']==PAGE),'')
for mf in sorted(glob.glob('ca/out/*/manifest.json')):
    m=json.load(open(mf)); d=m['date']; st=done.setdefault(d,{})
    if not os.environ.get('CA_FORCE') and now<datetime.datetime.fromisoformat(m['post_at'].replace('Z','+00:00')) or (st.get('tg') and st.get('ig')): continue
    dl=datetime.date.fromisoformat(d).strftime('%d %b %Y'); urls=[RAW+d+'/'+i for i in m['images']]
    yt=f"\n▶️ YouTube: https://youtube.com/shorts/{m['youtube']}" if m.get('youtube') else ''
    if not st.get('tg') and TG:
        cap=f"📰 <b>Daily Current Affairs | {dl}</b>\n🇮🇳 India • ఆంధ్రప్రదేశ్ • తెలంగాణ (Tinglish){yt}"+FOOT
        media=[{'type':'photo','media':u} for u in urls]; media[0].update(caption=cap,parse_mode='HTML')
        r=req(f'https://api.telegram.org/bot{TG}/sendMediaGroup',{'chat_id':CHAT,'media':json.dumps(media)})
        print('ca tg',d,r.get('ok'),r.get('description'))
        if r.get('ok'): st['tg']=r['result'][0]['message_id']
    if not st.get('ig'):
        tok=ig_token()
        if tok:
            cap=f"📰 Daily Current Affairs | {dl}\nIndia • Andhra Pradesh • Telangana – Telugu + English (Tinglish) with Static GK & Exam Angle. Swipe ➡️"+FOOT+(f"\n▶️ Watch on our YouTube channel now: youtube.com/shorts/{m['youtube']}" if m.get('youtube') else "\n▶️ Watch on our YouTube channel now: youtube.com/@skyacademytelugu")+"\n\n#currentaffairs #dailycurrentaffairs #telugucurrentaffairs #APPSC #TGPSC #SSC #RRB #SKYAcademyTelugu"
            kids=[req(G+f'{IG}/media',{'image_url':u,'is_carousel_item':'true','access_token':tok}).get('id') for u in urls]
            if all(kids):
                c=req(G+f'{IG}/media',{'media_type':'CAROUSEL','children':','.join(kids),'caption':cap,'access_token':tok})
                for _ in range(20):
                    if 'id' not in c: break
                    s=req(G+c['id']+'?'+urllib.parse.urlencode({'fields':'status_code','access_token':tok})).get('status_code')
                    if s=='FINISHED': break
                    time.sleep(5)
                p=req(G+f'{IG}/media_publish',{'creation_id':c.get('id',''),'access_token':tok})
                print('ca ig',d,p)
                if 'id' in p:
                    st['ig']=p['id']; pl=req(G+p['id']+'?'+urllib.parse.urlencode({'fields':'permalink','access_token':tok})).get('permalink'); st['ig_link']=pl
            else: print('ca ig children failed',kids)
    json.dump(done,open(DONE,'w'),indent=1)
# also run Instagram promo posts (picked up by an already-running loop)
import subprocess; subprocess.run(['python3','post_promo.py'])
