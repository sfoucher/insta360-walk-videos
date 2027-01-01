import glob,re
from PIL import Image
f=sorted(glob.glob('places/f/*.jpg'),key=lambda p:[int(x) for x in re.findall(r'\d+',p.split('/')[-1])])
for i in range(0,len(f),6):
    S=Image.new('RGB',(1920,1620))
    for j,p in enumerate(f[i:i+6]): S.paste(Image.open(p),((j%2)*960,(j//2)*540))
    S.save(f'places/p{i//6:02d}.jpg',quality=85)
print(len(f),(len(f)+5)//6)
