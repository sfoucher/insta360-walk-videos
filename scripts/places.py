import json,os,subprocess,time
P=json.load(open('plan.json'));FPS=30000/1001;T=time.time();os.makedirs('places/f',exist_ok=True)
for n,c,o,l in P['parts']:
    if os.path.exists(f'places/{n}.ok'): continue
    if time.time()-T>140: break
    subprocess.run(['ffmpeg','-y','-v','error','-skip_frame','nokey','-i',n+'.mp4','-an','-vsync','0','-vf',
     f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,7.9)',scale=960:540,drawtext=text='%{{pts\\:hms\\:{o/FPS:.3f}}}':fontsize=28:fontcolor=yellow:box=1:boxcolor=black@0.6:x=8:y=8",
     '-q:v','3',f'places/f/{n}_%02d.jpg'],check=True)
    open(f'places/{n}.ok','w')
print(sum(os.path.exists(f'places/{n}.ok') for n,*_ in P['parts']),len(os.listdir('places/f')),time.time()-T)
