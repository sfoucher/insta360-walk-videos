# widen yaw drift on the segment containing a frame (fixes "repeated frame" export failures)
import json,sys
p,f=sys.argv[1],int(sys.argv[2]); s=json.load(open(p)); y=s['yaw_deg']
# split keyframes into segments at gaps of <=1 frame (cuts)
segs=[[y[0]]]
for k in y[1:]:
    if k['frame']-segs[-1][-1]['frame']<=1: segs.append([k])
    else: segs[-1].append(k)
for g in segs:
    if g[0]['frame']<=f<=g[-1]['frame']:
        m=sum(k['value'] for k in g)/len(g)
        for i,k in enumerate(g): k['value']=round(m+(4 if i%2 else -4))
        print(p,'frames',g[0]['frame'],g[-1]['frame'],'yaw',[k['value'] for k in g][:6])
json.dump(s,open(p,'w'))
