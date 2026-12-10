#!/usr/bin/env python3
"""Upload out/<date>/short.mp4 as a private YouTube Short scheduled for <date+1> 08:00 IST (6 AM is the daily long-video slot); writes out/<date>/manifest.json.
Usage (from ca/): python3 yt_upload.py <date>   Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN."""
import os,sys,json,datetime,requests
d=sys.argv[1]; dt=datetime.date.fromisoformat(d); out=f'out/{d}'
post=(dt+datetime.timedelta(days=1)).isoformat()+'T02:30:00Z'
data=json.load(open(f'data/{d}.json'))
heads=[x['h'] for k in ('india','ap','tg') for x in data.get(k,[])]
dl=dt.strftime('%d %b %Y')
title=f"Daily Current Affairs {dl} | డైలీ కరెంట్ అఫైర్స్ | India, AP, TG #Shorts"[:100]
lines=f"Daily current affairs for {dl} in Telugu + English (Tinglish): India, Andhra Pradesh and Telangana news with Static GK and exam angle.\n"+'\n'.join('• '+h for h in heads)+"\n#Shorts #CurrentAffairs"
desc=open('yt_head.txt').read()+lines+"\n\n"+open('yt_tail.txt').read()
tags=["daily current affairs","current affairs Telugu","current affairs "+dl,"AP current affairs","Telangana current affairs","APPSC","TGPSC","SSC","RRB","SKY Academy"]
r=requests.post('https://oauth2.googleapis.com/token',data={'client_id':os.environ['YT_CLIENT_ID'],'client_secret':os.environ['YT_CLIENT_SECRET'],'refresh_token':os.environ['YT_REFRESH_TOKEN'],'grant_type':'refresh_token'});H={'Authorization':'Bearer '+r.json()['access_token']}
p=f'{out}/short.mp4'; size=os.path.getsize(p)
body={'snippet':{'title':title,'description':desc,'tags':tags,'categoryId':'25','defaultLanguage':'te','defaultAudioLanguage':'te'},'status':{'privacyStatus':'private','publishAt':post,'selfDeclaredMadeForKids':False}}
r=requests.post('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',headers={**H,'X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(size)},json=body);r.raise_for_status()
with open(p,'rb') as fh: r=requests.put(r.headers['Location'],data=fh,headers={'Content-Type':'video/mp4'})
r.raise_for_status(); vid=r.json()['id']
r2=requests.post('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet',headers=H,json={'snippet':{'playlistId':'PLsuSZupJzsoSr69ozTHKElUSW9KxNnRe2','resourceId':{'kind':'youtube#video','videoId':vid}}})
imgs=sorted(f for f in os.listdir(out) if f.endswith('.jpg'))
json.dump({'date':d,'post_at':post,'youtube':vid,'images':imgs},open(f'{out}/manifest.json','w'),indent=1)
print('youtube',vid,post,'playlist',r2.status_code)
# keep post_new_videos.py from posting this Short as a separate Telegram link (the CA album carries the link)
sp='../state/posted.json'; ps=json.load(open(sp)); ps.append(vid) if vid not in ps else None; json.dump(ps,open(sp,'w'))
