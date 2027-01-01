# usage (in work folder): lens.py  -> reads lens.json [[from_s, to_s, look, fov]] (video seconds),
# writes <part>_L0/1/2.json slices; lens.py join -> rebuilds <part>.mp4 (original kept as <part>_rect.mp4)
import json,sys,os,subprocess,time
T0=time.time()
F=30000/1001
P=json.load(open('plan.json'));O={n:o for n,c,o,l in P['parts']}
def at(k,f):
    a=[x for x in k if x['frame']<=f][-1:] or k[:1]; b=[x for x in k if x['frame']>f][:1] or a
    a,b=a[0],b[0]
    u=0 if b['frame']==a['frame'] else (f-a['frame'])/(b['frame']-a['frame'])
    return a['value']+(b['value']-a['value'])*max(u,0)
def cut(s,i,j):
    t=dict(s,duration_frames=j-i)
    for key,k in s.items():
        if isinstance(k,list) and k and isinstance(k[0],dict) and 'frame' in k[0]:
            mid=[dict(x,frame=x['frame']-i) for x in k if i<x['frame']<j-1]
            t[key]=[dict(frame=0,value=at(k,i),ease='linear')]+mid+([dict(frame=j-i-1,value=at(k,j-1),ease='linear')] if j-i>1 else [])
    return t
L=json.load(open('lens.json'))  # [from_s,to_s,look,fov], video seconds, one whole shot each
for part,_c,o,N in P['parts']:
    segs=sorted((max(0,round(a*F)-o),min(N,round(b*F)-o),look,fov) for a,b,look,fov in L if round(a*F)<o+N and round(b*F)>o)
    segs=[x for x in segs if x[1]-x[0]>1]
    if not segs: continue
    s=json.load(open(part+'.json'));pieces=[];p=0
    for i,j,look,fov in segs:
        if i-p>1: pieces.append((p,i,None))
        else: i=p
        pieces.append((i,j,(look,fov)));p=j
    if N-p>1: pieces.append((p,N,None))
    else: pieces[-1]=(pieces[-1][0],N,pieces[-1][2])
    names=[f'{part}_L{k}' for k in range(len(pieces))]
    assert sum(q-p for p,q,_ in pieces)==N,part
    if sys.argv[1:]==['join']:
        def frames(f): return subprocess.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip() if os.path.exists(f) else ''
        pre=part+'_pre.mp4'
        # an intro made on a part that was not lensed or not complete is stale: redo it after the lens
        if os.path.exists(pre) and (not os.path.exists(part+'_rect.mp4') or frames(pre)!=str(N)):
            if os.path.exists(part+'.mp4'): os.replace(part+'.mp4','stale_'+part+'.mp4')
            if not os.path.exists(part+'_rect.mp4'): os.replace(pre,part+'.mp4')
            else: os.replace(pre,'stale_'+pre)
        if os.path.exists(part+'_rect.mp4') and frames(part+'.mp4')==str(N): continue
        if time.time()-T0>60: print('MORE: run again');sys.exit(0)
        if os.path.exists(part+'.introok'): os.replace(part+'.introok',part+'.introold')
        if not os.path.exists(part+'_rect.mp4'): os.rename(part+'.mp4',part+'_rect.mp4')
        ins=[y for n in names for y in ('-i',n+'.mp4')]
        fc=''.join(f'[{k}:v][{k}:a]' for k in range(len(names)))+f'concat=n={len(names)}:v=1:a=1[v][a]'
        subprocess.run(['ffmpeg','-y','-v','error',*ins,'-filter_complex',fc,'-map','[v]','-vsync','0','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k',part+'.mp4'],check=True)
        got=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',part+'.mp4']))
        print(part,got,N,'OK' if got==N else 'MISMATCH',flush=True)
    else:
        for (p,q,sp),n in zip(pieces,names):
            t=cut(s,p,q)
            if sp: t['projection'],fov=sp; t['horizontal_fov_deg']=[dict(frame=0,value=fov,ease='linear')]
            json.dump(t,open(n+'.json','w'))
        print(part,[(n,q-p,sp) for (p,q,sp),n in zip(pieces,names)])
if sys.argv[1:]==['join']: print('ALL DONE')
