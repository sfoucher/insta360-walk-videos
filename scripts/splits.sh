# compose split screens in a day folder; rerun until "left 0"
T=$(date +%s)
for n in $(python3 -c "import json;print(*[s[0] for s in json.load(open('plan.json'))['splits']])"); do
  [ -f sp$n.mp4 ] && continue
  [ $(($(date +%s)-T)) -gt 140 ] && break
  ffmpeg -y -v error -i s${n}_t.mp4 -i s${n}_b.mp4 -filter_complex "[0]crop=1920:540:0:270[a];[1]crop=1920:540:0:270[b];[a][b]vstack,drawbox=x=0:y=537:w=1920:h=6:color=white@0.85:t=fill,format=yuv420p" -an -c:v libx264 -preset veryfast -crf 19 tmp_sp.mp4 && mv tmp_sp.mp4 sp$n.mp4
done
python3 -c "
import json,os;p=json.load(open('plan.json'))
print('left',sum(not os.path.exists(f'sp{s[0]}.mp4') for s in p['splits']),'missing clips',[x[0] for x in p['parts'] if not os.path.exists(x[0]+'.mp4')])"
