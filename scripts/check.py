# contact sheet of card middles, run in the work folder: check.py video.mp4
import json,subprocess,sys,io
from PIL import Image,ImageDraw
S=json.load(open('slots.json'));P=json.load(open('plan.json'));v=sys.argv[1]
im=Image.new('RGB',(1920,270*((len(S)+3)//4)))
for i,(s,d,t) in enumerate(S):
    b=subprocess.run(['ffmpeg','-v','error','-ss',str(t+d/2),'-i',v,'-frames:v','1','-vf','scale=480:270','-f','image2pipe','-c:v','png','-'],capture_output=True,check=True).stdout
    f=Image.open(io.BytesIO(b));ImageDraw.Draw(f).text((420,4),str(t),fill='yellow');im.paste(f,(i%4*480,i//4*270))
im.save('check.jpg',quality=85)
dur=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,duration','-of','csv=p=0',v],capture_output=True,text=True).stdout
print('planned',P['total']*1001/30000,'got',dur)
