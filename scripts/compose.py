import json,os,subprocess,sys
P=json.load(open('plan.json')); FPS=30000/1001
S=json.load(open('slots.json'))
# 4x intervals in output seconds, merged
fast=[]
for _r,a,b,sp,o in P['timeline']:
    if sp==4:
        x,y=o/FPS,(o+(b-a)//sp)/FPS
        if fast and x-fast[-1][1]<0.05: fast[-1][1]=y
        else: fast.append([x,y])
# boundaries between recordings
bounds=[];prev=None
for n,c,o,l in P['parts']:
    if prev and c!=prev: bounds.append(o/FPS)
    prev=c
end=P['total']/FPS
# a split starts late when it opens a chapter, so the tiny-planet opening shows
intro=json.load(open('intro.json')) if os.path.exists('intro.json') else []
hide=lambda T:75/FPS if any(abs(t-T)<1 for t in intro) else 0
en='+'.join(f'between(t,{x:.3f},{y:.3f})' for x,y in fast) or '0'
v=[f"drawtext=text=4x:fontsize=34:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=12:x=w-tw-60:y=60:enable='{en}'"]
for b in bounds:
    v.append(f"fade=t=out:st={b-.5:.3f}:d=0.5:enable='between(t,{b-.5:.3f},{b:.3f})'")
    v.append(f"fade=t=in:st={b:.3f}:d=0.5:enable='between(t,{b:.3f},{b+.5:.3f})'")
v.append(f"fade=t=out:st={end-.8:.3f}:d=0.8")
# audio: silent at 4x, short dips at recording changes
dist='*'.join(f'min(1,abs(t-{b:.3f})/0.5)' for b in bounds) or "1"
vol=f"volume='if({en},0,1)*{dist}*min(1,max(0,({end:.3f}-t)/0.8))':eval=frame"
import os,time
T0=time.time()
for k,(n,c,o,l) in enumerate(P['parts']):
    out=f'd_{k:02d}.mov'
    if os.path.exists(out) or (sys.argv[1:] and str(k) not in sys.argv[1:]): continue
    if time.time()-T0+l/FPS*0.6+10>165: break
    a0=o/FPS
    FX=[(o_/FPS,l_/FPS,f'sp{n_}.mp4') for n_,o_,l_ in P['splits']]
    use=[x for x in FX if x[0]<(o+l)/FPS and x[0]+x[1]>a0]
    gk=f"[0:v]setpts=PTS+{a0:.6f}/TB,{','.join(v)}[b0];[0:a]asetpts=PTS+{a0:.6f}/TB,{vol},asetpts=PTS-{a0:.6f}/TB[a];"
    inp=[];cur='b0';m=1
    ovl=[(T+hide(T),['-ss',f'{hide(T):.3f}','-i',f]) for T,D,f in use]+[(t,['-ss',str(s0),'-t',f'{d-0.2:.3f}','-c:v','libvpx-vp9','-i','cards.webm']) for s0,d,t in S if t<(o+l)/FPS and t+d>a0]
    for T,args in ovl:
        inp+=args
        gk+=f"[{m}:v]setpts=PTS-STARTPTS+{T}/TB[f{m}];[{cur}][f{m}]overlay=eof_action=pass:repeatlast=0:format=auto[b{m}];"
        cur=f'b{m}';m+=1
    gk+=f"[{cur}]setpts=PTS-{a0:.6f}/TB,format=yuv420p[v]"
    open('graph.txt','w').write(gk)
    subprocess.run(['ffmpeg','-y','-v','error','-i',n+'.mp4',*inp,'-filter_complex_script','graph.txt',
      '-map','[v]','-map','[a]','-frames:v',str(l),'-shortest','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','pcm_s16le','tmp.mov'],check=True)
    os.rename('tmp.mov',out); print(out,round(time.time()-T0),flush=True)
done=[k for k in range(len(P['parts'])) if os.path.exists(f'd_{k:02d}.mov')]
print('done',len(done),'of',len(P['parts']))
