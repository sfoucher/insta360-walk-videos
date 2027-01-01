# rows.json (scenario) + video.json -> reframe360 part shots + plan.json. Run in the work folder.
import json
FPS=30000/1001
files=json.load(open('video.json',encoding='utf-8'))['recordings']
rows=json.load(open('rows.json',encoding='utf-8'))
K=lambda v:[{"frame":f,"value":round(x,4),"ease":"linear"} for f,x in v]
T={"version":1,"reference_frame":"world","heading_smoothing_s":1.2,"horizon_offset_deg":{"pitch_deg":0,"roll_deg":0},"lens_profile":"auto",
   "width":1920,"height":1080,"frame_rate":{"frames":30000,"seconds":1001},"projection":"rectilinear","follow":[],"keep_in_frame":[],"sound":"clip"}
def write(name,rec,n,src,yaw,pitch):
    end=max(r['b'] for r in rows if r['rec']==rec)-0.02
    s=dict(T,recording=files[rec],duration_frames=n,source_time_s=K([(f,min(t,end)) for f,t in src]),yaw_deg=K(yaw),pitch_deg=K(pitch),
           roll_deg=K([(0,0)]),horizontal_fov_deg=K([(0,100)]),virtual_shutter_angle_deg=K([(0,0)]))
    json.dump(s,open(name+'.json','w'))
def drift(y,n):  # small yaw wobble so static views do not repeat frames
    k=list(range(0,n,90))
    if n-1-k[-1]<30 and len(k)>1: k[-1]=n-1
    else: k.append(n-1)
    return [(f,y+(2 if i%2 else 0)) for i,f in enumerate(k)]
parts=[];tl=[];splits=[];cards=[];out=0;cur=None;lasty=0;pn={}
def flush():
    global cur
    if cur:
        rec,st,src,y,p,f=cur;pn[rec]=pn.get(rec,0)+1;name=f'{rec}_{pn[rec]}'
        write(name,rec,f,src,y,p);parts.append((name,rec,st,f));cur=None
for r in rows:
    rec,sp=r['rec'],r['speed']
    fa,fb=round(r['a']*FPS),round(r['b']*FPS)
    nout=(fb-fa)//sp
    if nout<2: continue
    if r.get('cap'):
        c=r['cap'];cards.append((round(out/FPS,3),c if isinstance(c,str) else c[0]))
    if r['kind']=='split':
        for tag,yw in (('t',r['top_yaw']),('b',r['bottom_yaw'])):
            write(f"s{r['n']}_{tag}",rec,nout,[(0,fa/FPS),(nout-1,(fa+nout-1)/FPS)],drift(yw,nout),[(0,10),(nout-1,10)])
        splits.append((r['n'],out,nout))
    y=r.get('yaw',r.get('top_yaw',lasty));done=0
    while done<nout:
        if cur and (cur[0]!=rec or cur[5]>=870): flush()
        if not cur: cur=[rec,out,[],[],[],0]
        take=min(nout-done,900-cur[5])
        if nout-done-take and nout-done-take<30: take-=30
        f=cur[5];a=fa+done*sp
        cur[2]+=[(f,a/FPS),(f+take-1,(a+(take-1)*sp)/FPS)]
        if r['kind']=='turn':
            def turn(i): u=(done+i)/(nout-1); return lasty+360*u*u*(3-2*u)
            cur[3]+=[(f+i,turn(i)) for i in list(range(0,take-1,10))+[take-1]]
        else: cur[3]+=[(f+i,v) for i,v in drift(y,take)]
        pt=r.get('pitch',7); cur[4]+=[(f,pt),(f+take-1,pt)]
        tl.append((rec,a,a+take*sp,sp,out));cur[5]+=take;done+=take;out+=take
    if r['kind']!='turn': lasty=y
flush()
json.dump(dict(parts=parts,timeline=tl,splits=splits,cards=cards,total=out),open('plan.json','w'))
assert sum(p[3] for p in parts)==out and all(2<=p[3]<=900 for p in parts), 'bad parts'
print(len(parts),'parts',len(splits),'splits',out,'frames',f'{out/FPS/60:.1f} min')
print([p[0] for p in parts]); print([s[0] for s in splits]); print(cards)
