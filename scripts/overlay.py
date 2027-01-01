# adds photos and route maps (items.json); rerun until it prints DONE
import json,os,subprocess as sp
C=json.load(open('video.json',encoding='utf-8'));V=C['output'];OUT=C['output_with_extras'];F=30000/1001;D=150
assert not os.path.exists(OUT),'choose a new output_with_extras name; finished videos are never overwritten'
def count(p): return int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',p]).decode().strip(' ,\n'))
N=count(V);P=json.load(open('items.json'))   # [file, start_frame, frames, x, y]
segs=[];s=0
while s<N:
    e=min(s+900,N)
    while True:
        cut=[a for _,a,d,_,_ in P if a<e<a+d]
        if not cut: break
        e=min(cut)   # never cut an overlay in two
    assert e>s;segs.append((s,e-s));s=e
for k,(s,n) in enumerate(segs):
    f=f'seg{k:03d}.mp4'
    if os.path.exists(f): continue
    inp=[];fc='';last='0:v'
    for j,(m,a,d,x,y) in enumerate([o for o in P if s<=o[1]<s+n],1):
        off=(a-s)/F
        if m.endswith('.mov'): inp+=['-i',m];fx=f'setpts=PTS+{off:.4f}/TB'
        else: inp+=['-loop','1','-framerate','30000/1001','-t','5','-i',m];fx=f'format=rgba,fade=in:st=0:d=0.4:alpha=1,fade=out:st=4.6:d=0.4:alpha=1,setpts=PTS+{off:.4f}/TB'
        fc+=f'[{j}:v]{fx}[p{j}];[{last}][p{j}]overlay={x}:{y}:eof_action=pass[v{j}];';last=f'v{j}'
    flt=['-filter_complex',fc[:-1],'-map',f'[{last}]'] if fc else []
    sp.run(['ffmpeg','-y','-v','error','-ss',f'{max(0,s/F-0.01):.4f}','-i',V,*inp,*flt,'-frames:v',str(n),'-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','tmp.mp4'],check=True)
    os.replace('tmp.mp4',f);print(k+1,'of',len(segs),flush=True)
open('segs.txt','w').write(''.join(f"file 'seg{k:03d}.mp4'\n" for k in range(len(segs))))
sp.run(['ffmpeg','-y','-v','error','-f','concat','-i','segs.txt','-i',V,'-map','0:v','-map','1:a','-c','copy','out.tmp.mp4'],check=True)
assert count('out.tmp.mp4')==N
os.replace('out.tmp.mp4',OUT);print('DONE',N)
