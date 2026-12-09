#!/usr/bin/env python3
"""Instagram feed post (single image) for long YouTube videos listed in promo/promos.json. Posts once; state in state/promo_posted.json."""
import os,json,time,urllib.request,urllib.parse
RAW='https://raw.githubusercontent.com/skyacademy086-ship-it/sky-social-bot/main/promo/'
G='https://graph.facebook.com/v21.0/'; IG=os.environ.get('IG_USER_ID') or '17841417370771359'; PAGE='1350464301490897'
DONE='state/promo_posted.json'; done=json.load(open(DONE)) if os.path.exists(DONE) else {}
def req(url,data=None):
    r=urllib.request.Request(url,data=urllib.parse.urlencode(data).encode() if data else None)
    try: return json.load(urllib.request.urlopen(r,timeout=120))
    except urllib.error.HTTPError as e: return json.loads(e.read() or b'{}')
def ig_token():
    t=os.environ.get('IG_PAGE_TOKEN','')
    if t or not os.environ.get('IG_USER_TOKEN'): return t
    acc=req(G+'me/accounts?fields=access_token&access_token='+os.environ['IG_USER_TOKEN'])
    return next((p['access_token'] for p in acc.get('data',[]) if p['id']==PAGE),'')
tok=None
# one-time caption fix for already-posted promos (no 'link in bio')
for p in json.load(open('promo/promos.json')):
    st=done.get(p['id'],{})
    if st.get('ig') and not st.get('cap_fixed'):
        tok=tok or ig_token()
        if not tok: break
        r=req(G+st['ig'],{'caption':p['caption'],'access_token':tok}); print('promo caption fix',p['id'],r)
        st['cap_fixed']=r.get('success') and 1 or ('fail:'+json.dumps(r)[:200]); json.dump(done,open(DONE,'w'),indent=1)
pub=json.load(open('state/posted.json')) if os.path.exists('state/posted.json') else []
for p in json.load(open('promo/promos.json')):
    if done.get(p['id'],{}).get('ig'): continue
    if p.get('wait_public') and p['id'] not in pub: continue  # post only once the video is public
    tok=tok or ig_token()
    if not tok: print('promo: no IG token'); break
    c=req(G+f'{IG}/media',{'image_url':RAW+p['image'],'caption':p['caption'],'access_token':tok})
    for _ in range(20):
        if 'id' not in c: break
        if req(G+c['id']+'?'+urllib.parse.urlencode({'fields':'status_code','access_token':tok})).get('status_code')=='FINISHED': break
        time.sleep(5)
    r=req(G+f'{IG}/media_publish',{'creation_id':c.get('id',''),'access_token':tok}); print('promo ig',p['id'],r, c if 'id' not in c else '')
    if 'id' in r:
        link=req(G+r['id']+'?'+urllib.parse.urlencode({'fields':'permalink','access_token':tok})).get('permalink')
        done[p['id']]={'ig':r['id'],'ig_link':link}; json.dump(done,open(DONE,'w'),indent=1)
