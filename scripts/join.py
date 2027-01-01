# resumable join onto the slow mount: regenerate the same fragmented mp4 each call, append what is missing
import os,subprocess,sys,time
out=sys.argv[1];T=time.time();skip=os.path.getsize(out) if os.path.exists(out) else 0
p=subprocess.Popen(['ffmpeg','-v','error','-f','concat','-safe','0','-i','list.txt','-c:v','copy','-c:a','aac','-b:a','192k',
 '-fflags','+bitexact','-flags:a','+bitexact','-movflags','frag_keyframe+empty_moov+default_base_moof','-f','mp4','pipe:1'],stdout=subprocess.PIPE)
pos=0;done=False
with open(out,'ab') as f:
    while time.time()-T<160:
        b=p.stdout.read(1<<22)
        if not b: done=p.wait()==0; break
        if pos+len(b)>skip: f.write(b[max(0,skip-pos):])
        pos+=len(b)
p.kill();print('DONE' if done else 'more',os.path.getsize(out),round(time.time()-T))
