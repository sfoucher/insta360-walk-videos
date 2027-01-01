# Museum videos. Run in the work folder with video.json and museum.json.
#   museum.py shots                  write art_<id>.json for each artwork (export each to art_<id>.mov)
#   museum.py fetch                  after photos.py fetch: download full-size photos to jpg/
#   museum.py art  OUT.mp4 [plan]    artworks only
#   museum.py walk OUT.mp4 [plan]    whole visit: plan.json parts + artwork clips + photo cards
#   museum.py music IN.mp4 OUT.mp4 TRACK...    music leads, museum sound at -10 dB
# Rerun art/walk until it prints DONE. "plan" lists cards and chapters without rendering.
import json,math,os,re,subprocess,sys,time
from PIL import Image,ImageDraw,ImageFont,ImageOps
F=30000/1001;W,H=1920,1080

def ang(Y,P,Fov,fx,fy):  # point (fx,fy) of a rectilinear 16:9 frame -> world yaw/pitch
    x=(2*fx-1)*math.tan(math.radians(Fov/2));y=(1-2*fy)*math.tan(math.radians(Fov/2))*9/16;p=math.radians(P)
    v=y*math.cos(p)+math.sin(p);z=math.cos(p)-y*math.sin(p)
    return Y+math.degrees(math.atan2(x,z)),math.degrees(math.atan2(v,math.hypot(x,z)))
assert abs(ang(0,0,90,1,.5)[0]-45)<1e-6 and abs(ang(10,5,90,.5,.5)[1]-5)<1e-6

def run(*a): subprocess.run(['ffmpeg','-v','error',*a],check=True,timeout=170)
def load(p): return json.load(open(p,encoding='utf-8'))
sec=lambda h:sum(int(v)*m for v,m in zip(h.split(':'),(3600,60,1)))
def starts():
    out={}
    for k,v in load('video.json')['recordings'].items():
        h=re.search(r'VID_\d{8}_(\d{6})',v)[1];out[k]=sec(f'{h[:2]}:{h[2:4]}:{h[4:]}')
    return out

def shots(M):
    files=load('video.json')['recordings']
    for a in M['artworks']:
        t0,t1=a['t0'],a['t1'];n=round((t1-t0)*F)
        keys=a.get('keys') or [[o[0],*ang(*o[1:])] for o in a['obs']]
        keys=sorted(map(list,keys))
        for p,q in zip(keys,keys[1:]):
            while q[1]-p[1]>180: q[1]-=360
            while q[1]-p[1]<-180: q[1]+=360
        def at(t,i):
            if t<=keys[0][0]: return keys[0][i]
            for p,q in zip(keys,keys[1:]):
                if t<=q[0]: return p[i]+(t-p[0])/(q[0]-p[0])*(q[i]-p[i])
            return keys[-1][i]
        ts=[t0]+[k[0] for k in keys if t0<k[0]<t1]+[t1]
        K=lambda v:[{"frame":f,"value":round(x,4),"ease":"linear"} for f,x in v]
        fr=[min(n-1,round((t-t0)/(t1-t0)*(n-1))) for t in ts]
        yaw=[at(t,1) for t in ts]
        if max(yaw)-min(yaw)<2: yaw=[y+2*(i%2) for i,y in enumerate(yaw)]  # static views repeat frames
        s={"version":1,"reference_frame":"world","heading_smoothing_s":1.2,"horizon_offset_deg":{"pitch_deg":0,"roll_deg":0},
           "lens_profile":"auto","width":W,"height":H,"frame_rate":{"frames":30000,"seconds":1001},"projection":"rectilinear",
           "follow":[],"keep_in_frame":[],"sound":"clip","recording":files[a['rec']],"duration_frames":n,
           "source_time_s":K([(0,t0),(n-1,t0+(n-1)/F)]),"yaw_deg":K(zip(fr,yaw)),"pitch_deg":K(zip(fr,[at(t,2) for t in ts])),
           "roll_deg":K([(0,0)]),"horizontal_fov_deg":K([(0,a.get('fov',75))]),"virtual_shutter_angle_deg":K([(0,0)])}
        json.dump(s,open(f"art_{a['id']}.json",'w'))
    print(len(M['artworks']),'shots')

def fetch():
    J=load('photos_day.json');skip=load('video.json')['photos'].get('skip',[]);os.makedirs('jpg',exist_ok=True)
    for i,(h,u) in enumerate(J):
        if i in skip: continue
        f=f'jpg/{i:03d}.jpg'
        if not os.path.exists(f): subprocess.run(['curl','-sfL','-o',f,u+'=w1600-h1600'],check=True)
        print(i,h,f)

def font(s,b=False): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
def text(d,x,y,s,f,w,fill):
    line=''
    for word in s.split():
        if d.textlength(line+' '+word,font=f)>w and line: d.text((x,y),line,font=f,fill=fill);y+=int(f.size*1.35);line=word
        else: line=(line+' '+word).strip()
    if line: d.text((x,y),line,font=f,fill=fill);y+=int(f.size*1.35)
    return y
def banner(label,title,sub,path):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rectangle((0,820,W,H),fill=(0,0,0,175));d.text((60,840),label,font=font(26,True),fill=(230,190,100))
    y=text(d,60,880,title,font(42,True),1800,'white');text(d,60,y+4,sub,font(29),1800,(225,225,225));im.save(path)
def photocard(src,p,path):
    if src.lower().endswith('.heic'):
        import pillow_heif;pillow_heif.register_heif_opener()
    im=Image.new('RGBA',(W,H),(16,16,18,255));ph=ImageOps.exif_transpose(Image.open(src)).convert('RGB');ph.thumbnail((1160,1020))
    im.paste(ph,(40+(1160-ph.width)//2,30+(1020-ph.height)//2));d=ImageDraw.Draw(im)
    y=text(d,1260,150,p['title'],font(48,True),610,'white')+20
    y=text(d,1260,y,p.get('sub',''),font(30),610,(230,190,100))+30
    text(d,1260,y,p.get('text',''),font(33),610,(220,220,220));im.save(path)

def clip_frames(f):
    return int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],text=True).strip(' ,\n'))

def walking(arts):
    """plan.json parts minus the source windows the artwork clips replace."""
    pieces=[]
    for name,*_ in load('plan.json')['parts']:
        rec=os.path.basename(name).split('_')[0];k=load(name+'.json')['source_time_s'];t=[]
        for a,b in zip(k,k[1:]):
            for fr in range(a['frame'],b['frame']): t.append(a['value']+(b['value']-a['value'])*(fr-a['frame'])/(b['frame']-a['frame']))
        t.append(k[-1]['value']);start=None
        for fr,s in enumerate(t+[None]):
            keep=s is not None and not any(x['rec']==rec and x['s']<=s<x['e'] for x in arts)
            if start is not None and (not keep or s-t[fr-1]>0.5):
                if fr-start>=60: pieces.append(dict(rec=rec,s=t[start],e=t[fr-1],src=name+'.mp4',off=start/F,n=fr-start))
                start=None
            if keep and start is None: start=fr
    return pieces

def build(M,mode,out,dry):
    assert not os.path.exists(out),'choose a new output name; finished videos are never overwritten'
    arts=[]
    for a in M['artworks']:
        clip=a.get('clip') or f"art_{a['id']}.mov"
        if mode=='art' and not a.get('title'): continue
        n=clip_frames(clip)
        arts.append(dict(rec=a['rec'],s=a['t0'],e=a['t0']+n/F,src=clip,off=0,n=max(n,round(8*F)) if mode=='art' else n,art=a['id']))
    pieces=(walking(arts) if mode=='walk' else [])+arts
    pieces.sort(key=lambda p:(p['rec'],p['s']))
    g=0
    for p in pieces: p['g']=g;g+=p['n']/F
    total=g;byart={p['art']:p for p in pieces if 'art' in p};T=starts()
    def at(a,lead=0):
        if isinstance(a,str): return byart[a[4:]]['g']+lead  # "art:<id>"
        rec,s=a
        for p in pieces:
            if p['rec']==rec and p['e']>=s: return p['g']+max(0,s-p['s'])
        return max(p['g']+p['n']/F for p in pieces if p['rec']==rec)-1
    os.makedirs('card_'+mode,exist_ok=True);card=lambda n:f'card_{mode}/{n}.png';ev=[]
    chapters=M.get('chapters',[])
    if mode=='art':  # keep only chapters that hold an artwork, and start them on it
        key=lambda a:(byart[a[4:]]['rec'],byart[a[4:]]['s']) if isinstance(a,str) else tuple(a)
        bounds=[key(c['at']) for c in chapters]+[('~',0)];kept_ch=[]
        for c,lo,hi in zip(chapters,bounds,bounds[1:]):
            first=next((p for p in pieces if lo<=(p['rec'],p['s'])<hi),None)
            if first: kept_ch.append(dict(c,at='art:'+first['art']))
        chapters=kept_ch
    for i,c in enumerate(chapters,1):
        banner(M['place'] if i==1 else f'CHAPTER {i}',c['title'],'Coming up: '+c['coming'] if c.get('coming') else '',card(f'ch{i}'))
        ev.append(dict(t=0 if i==1 else at(c['at']),d=4 if mode=='walk' else 3,f=card(f'ch{i}'),chap=c['title']))
    for i,p in enumerate(M.get('photos',[]) if mode=='walk' else []):
        a=p.get('at')
        if not a:
            t=sec(p['time']);rec=max((r for r in T if T[r]<=t),key=T.get,default=min(T,key=T.get));a=[rec,max(0,t-T[rec])]
        photocard(p['file'],p,card(f'ph{i}'));ev.append(dict(t=at(a,2.5),d=p.get('seconds',6),f=card(f'ph{i}'),gap=1.5))
    covered={p.get('at') for p in M.get('photos',[])} if mode=='walk' else set()  # its photo card already names it
    labels=[]
    for a in M['artworks']:
        if a['id'] in byart and a.get('title') and 'art:'+a['id'] not in covered:
            p=byart[a['id']];sub=', '.join(x for x in (a.get('artist'),a.get('date')) if x)
            if a.get('fact'): sub+=('. ' if sub else '')+a['fact']
            banner('ARTWORK',a['title'],sub,card(a['id']))
            labels.append(dict(t=p['g']+0.2,d=7,f=card(a['id']),until=p['g']+p['n']/F))
    kept=[]  # never two cards at once. Chapters take their time first, then artwork labels, then photos fill the gaps.
    for e in [e for e in ev if 'chap' in e]+labels+sorted((e for e in ev if 'chap' not in e),key=lambda e:e['t']):
        t,d,gap=e['t'],e['d'],e.get('gap',0.3)
        for k in sorted(kept,key=lambda k:k['t']):
            need=2 if 'until' in e else d  # a label may be shortened, never moved off its clip
            if k['t']+k['d']+k.get('gap',0.3)>t and t+need+gap>k['t']: t=k['t']+k['d']+k.get('gap',0.3)
        if 'until' in e: d=min([d,e['until']-t]+[k['t']-gap-t for k in kept if k['t']>=t])
        elif t+d>total: d=total-t
        if d<2: print('WARNING dropped card (no room):',e['f']);continue
        kept.append(dict(e,t=t,d=d))
    kept.sort(key=lambda e:e['t'])
    assert all(x['t']+x['d']<=y['t']+1e-6 for x,y in zip(kept,kept[1:])),'cards overlap'
    ts=lambda t:f'{int(t)//60:02d}:{int(t)%60:02d}'
    print('pieces',len(pieces),'total',ts(total),'cards',len(kept))
    for e in kept:
        if 'chap' in e: print(ts(e['t']),e['chap'])
    if dry: return
    seg='seg_'+mode;os.makedirs(seg,exist_ok=True);T0=time.time()
    for k,p in enumerate(pieces):
        o=f'{seg}/{k:03d}.mp4'
        if os.path.exists(o): continue
        if time.time()-T0>100: break
        D=p['n']/F;inp=['-ss',f"{p['off']:.4f}",'-i',p['src']]
        g=f"[0:v]scale={W}:{H},fps=30000/1001,tpad=stop_mode=clone:stop_duration={D:.3f},setsar=1[v0];";last='v0';j=0
        for e in kept:
            a,b=max(0,e['t']-p['g']),min(D,e['t']+e['d']-p['g'])
            if b>a:
                j+=1;inp+=['-loop','1','-t',f'{D+1:.3f}','-i',e['f']]
                g+=f"[{last}][{j}:v]overlay=enable='between(t,{a:.3f},{b:.3f})':shortest=0[v{j}];";last=f'v{j}'
        g+=f"[{last}]format=yuv420p[v];[0:a]aresample=48000,apad,atrim=0:{D:.4f},afade=t=in:d=0.1,afade=t=out:st={D-.1:.3f}:d=0.1[a]"
        run('-y',*inp,'-filter_complex',g,'-map','[v]','-map','[a]','-frames:v',str(p['n']),'-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','192k','-ac','2',seg+'/tmp.mp4')
        os.rename(seg+'/tmp.mp4',o)
    n=sum(os.path.exists(f'{seg}/{k:03d}.mp4') for k in range(len(pieces)))
    if n<len(pieces): print('done',n,'of',len(pieces));return
    open(seg+'/list.txt','w').write(''.join(f"file '{k:03d}.mp4'\n" for k in range(len(pieces))))
    run('-n','-f','concat','-safe','0','-i',seg+'/list.txt','-c','copy','-movflags','+faststart',out)
    print('DONE',out)

def music(src,out,tracks):
    assert not os.path.exists(out),'choose a new output name; finished videos are never overwritten'
    open('music.txt','w',encoding='utf-8').write(''.join(f"file '{os.path.abspath(t)}'\n" for t in tracks))
    run('-y','-f','concat','-safe','0','-i','music.txt','-vn','-ar','48000','-ac','2','music_all.wav')  # looping a concat list directly fails
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
    run('-n','-i',src,'-stream_loop','-1','-i','music_all.wav','-filter_complex',
        f'[0:a]volume=-10dB[m];[1:a]afade=t=out:st={d-4:.2f}:d=4[u];[m][u]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]',
        '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',out)
    print('DONE',out)

cmd=sys.argv[1]
if cmd=='shots': shots(load('museum.json'))
elif cmd=='fetch': fetch()
elif cmd=='music': music(sys.argv[2],sys.argv[3],sys.argv[4:])
else:
    assert cmd in ('art','walk')
    build(load('museum.json'),cmd,sys.argv[2],'plan' in sys.argv[3:])
