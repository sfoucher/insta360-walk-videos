# route maps at every chapter + end recap -> map*.mov and items.json for overlay.py (includes photos.json if present).
import json,math,os,subprocess
from PIL import Image,ImageDraw,ImageFont
C=json.load(open('video.json',encoding='utf-8'));F=30000/1001
base=Image.open('base.png').convert('RGBA');P=[tuple(x) for x in json.load(open('px.json'))]
cum=[0]
for a,b in zip(P,P[1:]): cum.append(cum[-1]+math.dist(a,b))
L=cum[-1]
def at(s):
    for i in range(1,len(P)):
        if cum[i]>=s:
            u=(s-cum[i-1])/((cum[i]-cum[i-1]) or 1);return tuple(P[i-1][k]+u*(P[i][k]-P[i-1][k]) for k in (0,1))
    return P[-1]
seg=lambda a,b:[at(a)]+[p for p,c in zip(P,cum) if a<c<b]+[at(b)]
legs=[l['distance'] for l in json.load(open('route.json'))['routes'][0]['legs']]
S=[L*sum(legs[:i])/sum(legs) for i in range(len(legs)+1)]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
def frame(done,ahead,size,label):
    im=base.copy();d=ImageDraw.Draw(im)
    d.line(P,fill=(110,110,120,255),width=5,joint='curve')
    if done>0: d.line(seg(0,done),fill=(215,45,40),width=8,joint='curve')
    if ahead>done: d.line(seg(done,ahead),fill=(255,150,0),width=10,joint='curve')
    x,y=at(done);d.ellipse((x-12,y-12,x+12,y+12),fill=(215,45,40),outline='white',width=4)
    w=d.textlength(label,font=font);d.rounded_rectangle((12,12,36+w,52),8,fill=(15,22,38,225));d.text((24,18),label,font=font,fill='white')
    d.rectangle((0,0,899,699),outline=(15,22,38),width=6)
    return im.resize(size,Image.LANCZOS)
def write(name,n,fn,size,fps=15):
    q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{size[0]}x{size[1]}','-r',str(fps),'-i','-','-c:v','qtrle',f'{name}.mov'],stdin=subprocess.PIPE)
    for i in range(n):
        t=i/fps;im=fn(t);a=min(1,t/0.4,(n/fps-t)/0.4)
        im.putalpha(max(0,int(255*a)));q.stdin.write(im.tobytes())
    q.stdin.close();assert q.wait()==0
ease=lambda u:min(1,max(0,u))
N=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',C['output']]).decode().strip(' ,\r\n'))
ts=[c['t'] for c in C['chapters']]
A=[tuple(a) for a in C['route']['anchors']]+[(N/F,len(legs))]  # [video seconds, waypoint index reached]
def pos(t):
    for (a,i),(b,j) in zip(A,A[1:]):
        if t<=b: return S[i]+(S[j]-S[i])*max(0,t-a)/(b-a)
    return L
PH=json.load(open('photos.json')) if os.path.exists('photos.json') else []
SZ=(600,467);out=[]
TOP=json.load(open('tops.json')) if os.path.exists('tops.json') else []  # from cards.py
for k,t in enumerate(ts):
    a,b=pos(t),pos(ts[k+1]) if k+1<len(ts) else L
    if k==0: fn=lambda u:frame(0,L*ease((u-.4)/3),SZ,'Approximate route')
    else: fn=lambda u,a=a,b=b:frame(a,a+(b-a)*ease((u-.4)/2),SZ,'Approximate route')
    write(f'map{k}',120,fn,SZ)
    s=round(t*F);busy=any(round(x['t']*F)<s+240 and s<round(x['t']*F)+150 for x in PH)
    low=any(a<t+8 and t<b for a,b in TOP)  # a card at the top: map goes bottom right
    out.append([f'map{k}.mov',s,240,1280,573] if low else [f'map{k}.mov',s,240,40 if busy else 1280,40])
km=sum(legs)/1000
write('mapend',70,lambda u:frame(L*ease((u-.4)/4),0,(780,607),'Approximate route, '+(f'{km:.1f} km' if km<10 else f'{km:.0f} km')),(780,607),10)
out.append(['mapend.mov',N-210,210,570,120])
out+=[[f"p{x['i']:03d}.jpg",round(x['t']*F),150,'W-w-48',90] for x in PH]
assert all(o[1]+150<=N for o in out),'something runs past the end'
json.dump(sorted(out,key=lambda o:o[1]),open('items.json','w'));print(len(ts),'maps',len(PH),'photos')
