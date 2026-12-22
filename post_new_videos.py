#!/usr/bin/env python3
"""Post newly public SKY Academy Telugu YouTube videos to Telegram. No YouTube API key needed (public RSS feed).
Env: TELEGRAM_BOT_TOKEN (required), TELEGRAM_CHAT_ID (default: SKY Academy Telugu), DRY_RUN=1 to skip sending."""
import datetime,os,re,json,sys,urllib.request,urllib.parse,xml.etree.ElementTree as ET
CHANNEL_ID=os.environ.get('CHANNEL_ID','UCngnwxEHMxv7Z6-62aFvWVg')
CHAT=os.environ.get('TELEGRAM_CHAT_ID','-1002492710276')
STATE=os.environ.get('STATE','state/posted.json')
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
import time
def getfeed():
    for u in (f'https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}','https://www.youtube.com/feeds/videos.xml?playlist_id=UU'+CHANNEL_ID[2:]):
        for _ in range(3):
            try: return ET.fromstring(get(u))
            except Exception as e: print('feed retry',u[-24:],e); time.sleep(4)
    print('feed unavailable, will retry next loop'); sys.exit(0)
feed=getfeed()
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
# --- attachments: PDFs/docs mapped to a video id in attachments.json, sent after that video was posted, once each
ATT=os.environ.get('ATT','attachments.json'); SENT=os.environ.get('SENT','state/sent_docs.json')
PDF_OFF=os.path.exists('pdf_off')  # Boss 22 Dec: no PDFs to Telegram until he says otherwise
if os.path.exists(ATT) and not PDF_OFF:
    att=json.load(open(ATT)); sent=json.load(open(SENT)) if os.path.exists(SENT) else []
    for v,docs in att.items():
        # STRICT RULE (Yusuf 12 Dec 2026): PDFs go out ONLY when their own video is published on YouTube.
        # No time-scheduled posts, ever.
        if v not in posted: continue
        for d in docs:
            url,cap=(d['url'],d.get('caption','')) if isinstance(d,dict) else (d,'')
            key=v+'|'+url
            if key in sent: continue
            print('doc:',url)
            if os.environ.get('DRY_RUN'): continue
            res=tg('sendDocument',chat_id=CHAT,document=url,caption=cap[:1024])
            if not res.get('ok'): print('doc failed',res); continue
            sent.append(key); json.dump(sent,open(SENT,'w'))
# --- cross-post (Boss 15 Dec 2026): reasoning videos on the TG YouTube channel go to BOTH Telegram channels.
# TG pass sets CROSS_CHAT (main chat id); titles matching CROSS_RE (default "reasoning") are also sent there, with their PDFs.
XCHAT=os.environ.get('CROSS_CHAT')
if XCHAT and not os.environ.get('DRY_RUN'):
    XRE=re.compile(os.environ.get('CROSS_RE','reasoning'),re.I)
    XST=os.environ.get('CROSS_STATE','state/xposted_tg.json'); xp=json.load(open(XST)) if os.path.exists(XST) else []
    titles=dict(items); main_chat=CHAT; CHAT=XCHAT
    for v in posted:
        if v in xp or v not in titles or not XRE.search(titles[v]): continue
        url=f'https://youtu.be/{v}'; cap=f'{titles[v]}\n\n{url}'[:1024]; b=thumb(v)
        res=send_photo(b,cap,url) if b else tg('sendMessage',chat_id=CHAT,text=cap,reply_markup=json.dumps({'inline_keyboard':[[{'text':'▶ Watch now','url':url}]]}))
        if not res.get('ok'): print('xpost failed',res); continue
        xp.append(v); json.dump(xp,open(XST,'w')); print('xposted',v)
    XSENT=os.environ.get('CROSS_SENT','state/sent_docs_xtg.json'); xs=json.load(open(XSENT)) if os.path.exists(XSENT) else []
    if os.path.exists(ATT) and not PDF_OFF:
        for v,docs in json.load(open(ATT)).items():
            if v not in xp: continue
            for d in docs:
                url,cap=(d['url'],d.get('caption','')) if isinstance(d,dict) else (d,'')
                if v+'|'+url in xs: continue
                res=tg('sendDocument',chat_id=CHAT,document=url,caption=cap[:1024])
                if res.get('ok'): xs.append(v+'|'+url); json.dump(xs,open(XSENT,'w'))
    CHAT=main_chat
print('done',len(new))
