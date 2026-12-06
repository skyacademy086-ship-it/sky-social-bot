#!/usr/bin/env python3
"""Post Instagram Reels for YouTube Shorts after the Short is public (i.e. its id is in state/posted.json).
reels.json maps YouTube id -> {video_url, caption}. Env: IG_PAGE_TOKEN, IG_USER_ID. DRY_RUN=1 to skip."""
import os,json,time,urllib.request,urllib.parse
G='https://graph.facebook.com/v21.0/'
TOK=os.environ.get('IG_PAGE_TOKEN',''); IG=os.environ.get('IG_USER_ID','17841417370771359')
DONE='state/reels_posted.json'
def call(path,method='GET',**kw):
    kw['access_token']=TOK; q=urllib.parse.urlencode(kw)
    req=urllib.request.Request(G+path+('?'+q if method=='GET' else ''),data=None if method=='GET' else q.encode(),method=method)
    try: return json.load(urllib.request.urlopen(req,timeout=120))
    except urllib.error.HTTPError as e: return json.loads(e.read() or b'{}')
if not TOK or not os.path.exists('reels.json'): print('reels: skipped'); raise SystemExit(0)
reels=json.load(open('reels.json')); posted=json.load(open('state/posted.json')) if os.path.exists('state/posted.json') else []
done=json.load(open(DONE)) if os.path.exists(DONE) else {}
for v,r in reels.items():
    if v in done or v not in posted: continue
    print('reel:',v)
    if os.environ.get('DRY_RUN'): continue
    c=call(f'{IG}/media','POST',media_type='REELS',video_url=r['video_url'],caption=r['caption'][:2200],share_to_feed='true')
    if 'id' not in c: print('container failed',c); continue
    st=''
    for _ in range(40):
        time.sleep(15); st=call(c['id'],fields='status_code,status').get('status_code','')
        if st in ('FINISHED','ERROR','EXPIRED'): break
    if st!='FINISHED': print('not ready',st,call(c['id'],fields='status')); continue
    p=call(f'{IG}/media_publish','POST',creation_id=c['id'])
    if 'id' not in p: print('publish failed',p); continue
    done[v]=p['id']; json.dump(done,open(DONE,'w')); print('posted reel',p['id'])
