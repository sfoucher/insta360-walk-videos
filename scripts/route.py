# video.json route.waypoints -> route.json (walking route). Waypoints without "lonlat" are geocoded.
import json,subprocess,time
R=json.load(open('video.json',encoding='utf-8'))['route'];P=[]
for w in R['waypoints']:
    c=w.get('lonlat')
    if not c:
        r=json.loads(subprocess.check_output(['curl','-sf','-G','-A','walk-video-map','https://nominatim.openstreetmap.org/search','--data-urlencode',f"q={w['name']}, {R['city']}",'-d','format=json','-d','limit=1']));time.sleep(1.2)
        assert r,('not found, give lonlat',w['name']);c=[float(r[0]['lon']),float(r[0]['lat'])]
    print(w['name'],c);P.append(c)
s=';'.join(f'{x:.5f},{y:.5f}' for x,y in P)
subprocess.run(['curl','-sf','-A','walk-video-map',f'https://routing.openstreetmap.de/routed-foot/route/v1/foot/{s}?overview=full&geometries=geojson&continue_straight=false','-o','route.json'],check=True)
r=json.load(open('route.json'));print(r['code'],r['routes'][0]['distance'],'m')
