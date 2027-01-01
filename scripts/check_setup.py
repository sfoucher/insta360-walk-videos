# usage: python3 check_setup.py  (in the shell on the computer with the footage). Installs nothing.
import shutil,importlib.util,glob,sys
need={t:shutil.which(t) for t in ('ffmpeg','ffprobe')}
need['Pillow']=importlib.util.find_spec('PIL')
need['DejaVu fonts']=glob.glob('/usr/share/fonts/**/DejaVu*.ttf',recursive=True)
heif=importlib.util.find_spec('pillow_heif')
for k,v in need.items(): print('OK     ' if v else 'MISSING',k)
print('OK     ' if heif else 'absent ','pillow-heif (only for HEIC photos)')
sys.exit(not all(need.values()))
