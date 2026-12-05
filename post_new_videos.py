#!/usr/bin/env python3
"""Post newly public SKY Academy Telugu YouTube videos to Telegram. No YouTube API key needed (public RSS feed).
Env: TELEGRAM_BOT_TOKEN (required), TELEGRAM_CHAT_ID (default: SKY Academy Telugu), DRY_RUN=1 to skip sending."""
import os,re,json,sys,urllib.request,urllib.parse,xml.etree.ElementTree as ET
CHANNEL_ID='UCngnwxEHMxv7Z6-62aFvWVg'
CHAT=os.environ.get('TELEGRAM_CHAT_ID','-1002492710276')
STATE='state/posted.json'
TOKEN=os.environ.get('TELEGRAM_BOT_TOKEN','')
NS={'a':'http://www.w3.org/2005/Atom','y':'http://www.youtube.com/xml/schemas/2015'}
def get(url,data=None):
    return urllib.request.urlopen(urllib.request.Request(url,data=data,headers={'User-Agent':'sky-social-bot'}),timeout=30).read()
def tg(method,**kw):
    r=urllib.request.Request(f'https://api.telegram.org/bot{TOKEN}/{method}',data=urllib.parse.urlencode(kw).encode())
    return json.load(urllib.request.urlopen(r,timeout=60))
def thumb(v):
    for q in ('maxresdefault','sddefault','hqdefault'):
        try:
            b=get(f'https://i.ytimg.com/vi/{v}/{q}.jpg')
            if len(b)>5000: return b
        except Exception: pass
    return None
def send_photo(b,caption,url):
    import uuid
    bd=uuid.uuid4().hex; parts=[]
    def f(n,v): parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode())
    f('chat_id',CHAT); f('caption',caption)
    f('reply_markup',json.dumps({'inline_keyboard':[[{'text':'▶ Watch now','url':url}]]}))
    parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="photo"; filename="t.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()+b+b'\r\n')
    parts.append(f'--{bd}--\r\n'.encode())
    r=urllib.request.Request(f'https://api.telegram.org/bot{TOKEN}/sendPhoto',data=b''.join(parts),headers={'Content-Type':'multipart/form-data; boundary='+bd})
    return json.load(urllib.request.urlopen(r,timeout=60))
feed=ET.fromstring(get(f'https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}'))
items=[(e.find('y:videoId',NS).text,e.find('a:title',NS).text) for e in feed.findall('a:entry',NS)]
os.makedirs('state',exist_ok=True)
first=not os.path.exists(STATE)
posted=json.load(open(STATE)) if not first else []
new=[(v,t) for v,t in items if v not in posted]
if first:  # seed: do not flood the channel with old videos
    json.dump([v for v,_ in items],open(STATE,'w')); print('seeded',len(items)); sys.exit(0)
for v,t in reversed(new):  # oldest first
    url=f'https://youtu.be/{v}'
    print('new:',v,t)
    if os.environ.get('DRY_RUN'): continue
    cap=f'{t}\n\n{url}'[:1024]
    b=thumb(v)
    res=send_photo(b,cap,url) if b else tg('sendMessage',chat_id=CHAT,text=cap,reply_markup=json.dumps({'inline_keyboard':[[{'text':'▶ Watch now','url':url}]]}))
    if not res.get('ok'): print('send failed',res); sys.exit(1)
    posted.append(v); json.dump(posted,open(STATE,'w'))  # save after each so we never double post
print('done',len(new))
