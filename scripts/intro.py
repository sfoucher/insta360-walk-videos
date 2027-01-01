# tiny-planet chapter openings. usage (in day folder, after lens.py join): intro.py  -> reads intro.json
# [chapter_start_video_s,...]; writes <part>_I<k>.json to export. intro.py join -> overlays them (part kept as <part>_pre.mp4)
import json,sys,os,subprocess,time
T0=time.time()
F=30000/1001;N,HOLD=75,60   # 2 s move, then 0.5 s fade
P=json.load(open('plan.json'))['parts']
def at(k,f):
    a=[x for x in k if x['frame']<=f][-1:] or k[:1]; b=[x for x in k if x['frame']>f][:1] or a
    a,b=a[0],b[0]; u=0 if b['frame']==a['frame'] else (f-a['frame'])/(b['frame']-a['frame'])
    return a['value']+(b['value']-a['value'])*max(u,0)
K=lambda v:[dict(frame=f,value=x,ease='linear') for f,x in v]
def move(a,b): return [(f,a+(b-a)*(f/HOLD)**2*(3-2*f/HOLD)) for f in range(0,HOLD+1,4)]+[(N-1,b)]
todo={}
for k,t in enumerate(json.load(open('intro.json'))):
    n,c,o,l=next(p for p in P if p[2]<=round(t*F)+1<p[2]+p[3]); i=max(0,round(t*F)-o)
    assert i+N<=l,(t,n,'chapter too close to part end')
    todo.setdefault(n,[]).append((f'{n}_I{k}',i,l))
for n,L in todo.items():
    if sys.argv[1:]==['join']:
        if os.path.exists(n+'.introok'): continue
        if time.time()-T0>60: print('MORE: run again');sys.exit(0)
        if not os.path.exists(n+'_pre.mp4'): os.rename(n+'.mp4',n+'_pre.mp4')
        ins=[];fc='';cur='0:v'
        for j,(name,i,l) in enumerate(L):
            ins+=['-i',name+'.mp4']
            fc+=f"[{j+1}:v]format=yuva420p,fade=t=out:st={HOLD/F:.4f}:d={(N-HOLD)/F:.4f}:alpha=1,setpts=PTS+{i/F:.6f}/TB[f{j}];[{cur}][f{j}]overlay=eof_action=pass:format=auto[b{j}];";cur=f'b{j}'
        subprocess.run(['ffmpeg','-y','-v','error','-i',n+'_pre.mp4',*ins,'-filter_complex',fc+f'[{cur}]format=yuv420p[v]','-map','[v]','-map','0:a','-vsync','0','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','copy',n+'.mp4'],check=True)
        got=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',n+'.mp4']))
        print(n,got,L[0][2],'OK' if got==L[0][2] else 'MISMATCH',flush=True)
        if got==L[0][2]: open(n+'.introok','w').close()
    else:
        s=json.load(open(n+'.json'))
        for name,i,l in L:
            t=dict(s,duration_frames=N,projection='stereographic',horizontal_fov_deg=K(move(280,100)))
            for key,v in s.items():
                if isinstance(v,list) and v and 'frame' in v[0] and key!='horizontal_fov_deg':
                    t[key]=K([(0,at(v,i))]+[(x['frame']-i,x['value']) for x in v if i<x['frame']<i+N-1]+[(N-1,at(v,i+N-1))])
            y=t['yaw_deg'];t['yaw_deg']=K([(0,y[0]['value']),(N-1,y[-1]['value'])])
            t['pitch_deg']=K(move(-90,at(s['pitch_deg'],i)))
            json.dump(t,open(name+'.json','w'));print(name,i)
if sys.argv[1:]==['join']: print('ALL DONE')
