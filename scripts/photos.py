# Google Photos shared album -> photos placed by time. Run in the work folder; needs video.json and rows.json.
#   photos.py fetch   download the album list, write photos_day.json and numbered contact sheets
#   (look at the sheets, put repeats, videos and unwanted shots in video.json photos.skip)
#   photos.py place   write photos.json and the bordered p<id>.jpg files
import json,re,os,sys,subprocess,datetime as dt,urllib.parse
from PIL import Image,ImageDraw,ImageOps
F=30000/1001
C=json.load(open('video.json',encoding='utf-8'));PH=C['photos']
stamp={k:re.search(r'VID_(\d{8})_(\d{6})',v).groups() for k,v in C['recordings'].items()}
sec=lambda h:int(h[:2])*3600+int(h[2:4])*60+int(h[4:6])
start={k:sec(h) for k,(d,h) in stamp.items()};DAY=min(d for d,h in stamp.values())
def get(url,path): subprocess.run(['curl','-sfL','-o',path,url],check=True)
def items(html,url):  # the shared page holds only the first 300 items; the rest come by page token
    d=json.loads(re.search(r"AF_initDataCallback\(\{key: 'ds:1'.*?data:(\[.*?\]), sideChannel",html,re.S).group(1))
    L,tok=list(d[1]),d[2]
    aid=re.search(r'/share/([^?/]+)',url).group(1);key=urllib.parse.parse_qs(urllib.parse.urlparse(url).query)['key'][0]
    while tok:
        req=[[["snAcKc",json.dumps([aid,tok,None,key]),None,"generic"]]]
        r=subprocess.run(['curl','-sf','-m','60','-A','Mozilla/5.0','--data-urlencode','f.req='+json.dumps(req),
            'https://photos.google.com/_/PhotosUi/data/batchexecute?rpcids=snAcKc'],capture_output=True,encoding='utf-8',check=True).stdout
        p=json.loads(json.loads(next(l for l in r.split('\n') if l.startswith('[["wrb.fr"')))[0][2])
        L+=p[1];tok=p[2]
    return L
def parse(L):
    D={(i[2]+i[4])/1000:i[1][0] for i in L}
    return [[x.strftime('%H:%M:%S'),u] for s,u in sorted(D.items()) for x in [dt.datetime.fromtimestamp(s+PH.get('offset_s',0),dt.timezone.utc)] if x.strftime('%Y%m%d')==DAY]
if sys.argv[1]=='fetch':
    url=subprocess.run(['curl','-sfL','-o','album.html','-w','%{url_effective}',PH['album']],capture_output=True,text=True,check=True).stdout
    J=parse(items(open('album.html',encoding='utf-8').read(),url))
    assert J,'no photos found for this day (is the album shared by link?)'
    json.dump(J,open('photos_day.json','w'))
    for n in range(0,len(J),30):
        S=Image.new('RGB',(1800,1650))
        for k,(h,u) in enumerate(J[n:n+30]):
            get(u+'=w300-h330','thumb.jpg');im=Image.open('thumb.jpg').convert('RGB');x,y=k%6*300,k//6*330;S.paste(im,(x,y))
            d=ImageDraw.Draw(S);d.rectangle((x,y,x+96,y+14),fill='black');d.text((x+2,y+2),f'{n+k} {h}',fill='yellow')
        S.save(f'sheet{n//30}.jpg',quality=80)
    print(len(J),'photos; look at sheet*.jpg')
else:
    J=json.load(open('photos_day.json'));R=json.load(open('rows.json',encoding='utf-8'));o=0
    for r in R:  # recompute output times from frame counts; stored 'out' values can be stale
        n=(round(r['b']*F)-round(r['a']*F))//r['speed'];r['o']=o/F;r['n_']=n if n>=2 else 0;o+=r['n_']
    TOP=json.load(open('tops.json')) if os.path.exists('tops.json') else []  # from cards.py
    out=[];last=-9
    for i,(h,u) in enumerate(J):
        if i in PH.get('skip',[]): continue
        T=sec(h.replace(':',''));best=None
        for r in R:
            if not r['n_']: continue
            a,b=start[r['rec']]+r['a'],start[r['rec']]+r['b'];gap=max(a-T,0,T-b)
            if best is None or gap<best[0]: best=(gap,r['o']+min(max(T-a,0),b-a)/r['speed'])
        if best[0]>120: continue
        t=max(best[1]-2,last+7,9)
        for a,b in TOP:  # photos sit at the top right: wait until a top card has gone
            if t<b+.5 and t+5.5>a: t=b+.5
        if t+6>=o/F: continue
        last=t;out.append({'i':i,'t':round(t,2),'gap':round(best[0]),'shift':round(t-best[1]+2,1),'url':u})
    for x in out:
        get(x['url']+'=w1600-h1600','full.jpg')
        im=ImageOps.exif_transpose(Image.open('full.jpg')).convert('RGB');im.thumbnail((740,740))
        ImageOps.expand(im,8,'white').save(f"p{x['i']:03d}.jpg",quality=90)
    json.dump(out,open('photos.json','w'))
    print(len(out),'placed; largest delay',max((x['shift'] for x in out),default=0),'s')
