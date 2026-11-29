import subprocess,json,statistics
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import cv2
out=Path('finished');out.mkdir(exist_ok=True)
scenes=[(25,343.2,345.34,361.05,'ФАНТИК ПРО\nГОЛОСА РАВШАНА','RAVSHAN'),(2,3064,3066,3086,'КТО ЗАБЕРЁТ\nSLAY KING?','SLAY_KING'),(16,3227.86,3229.82,3247.18,'СТРИМЕРЫ ПРОСИЛИ\nГОЛОСОВАТЬ ЗА НИХ','VOTES'),(17,4702.03,4715.9,4725.5,'«ВСЕМ СКУЧНО\nНА ТВОЁМ СТРИМЕ»','DISCORD')]
def run(args):subprocess.run([str(x) for x in args],check=True)
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def overlay(title,path):
 im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im)
 lines=title.split('\n');fs=82
 while fs>36:
  f=ImageFont.truetype(font,fs)
  if max(d.textlength(l,font=f) for l in lines)<1010:break
  fs-=2
 for i,l in enumerate(lines):d.text((540,245+i*(fs+4)),l,font=f,anchor='mt',fill='white',stroke_width=6,stroke_fill='black')
 d.rectangle((194,1550,948,1680),fill='#a33df5')
 x,y=222,1571
 d.polygon([(x,y+15),(x+14,y),(x+73,y),(x+73,y+50),(x+51,y+72),(x+35,y+72),(x+18,y+91),(x+18,y+69),(x,y+69)],fill='#141018')
 d.polygon([(x+18,y+10),(x+63,y+10),(x+63,y+45),(x+47,y+60),(x+32,y+60),(x+24,y+68),(x+24,y+56),(x+18,y+56)],fill='white')
 for px in (x+35,x+49):d.rectangle((px,y+18,px+6,y+34),fill='#141018')
 d.text((348,1616),'FANTIK_69',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',105),anchor='lm',fill='white')
 im.save(path)
for n,base,st,en,title,name in scenes:
 src=next(Path('review').rglob(f'candidate_{n:02}.mp4'))
 v=next(x for x in probe(src)['streams'] if x['codec_type']=='video');w,h=v['width'],v['height']
 cap=cv2.VideoCapture(str(src));cas=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml');faces=[]
 for frac in (.15,.3,.5,.7,.85):
  cap.set(cv2.CAP_PROP_POS_MSEC,(st-base+(en-st)*frac)*1000);ok,im=cap.read()
  if not ok:continue
  for x,y,bw,bh in cas.detectMultiScale(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),1.1,5,minSize=(28,28)):
   if x>w*.55 and y>h*.4:faces.append((int(x),int(y),int(bw),int(bh)))
 cap.release()
 if faces:
  cx=statistics.median(x+bw/2 for x,y,bw,bh in faces);cy=statistics.median(y+bh/2 for x,y,bw,bh in faces);bw=statistics.median(bw for x,y,bw,bh in faces)
  cw=min(w,int(max(bw*3.2,w*.28)))//2*2;ch=min(h,int(cw*.78))//2*2;x=int(max(0,min(w-cw,cx-cw/2)))//2*2;y=int(max(0,min(h-ch,cy-ch*.43)))//2*2
 else:
  x=int(w*2/3)//2*2;y=int(h*2/3)//2*2;cw=(w-x)//2*2;ch=(h-y)//2*2
 png=out/f'{name}.png';overlay(title,png)
 vf=f'[0:v]split=2[full][cam];[cam]crop={cw}:{ch}:{x}:{y},split=2[a][b];[a]scale=540:960:force_original_aspect_ratio=increase,crop=540:960,gblur=sigma=28,eq=brightness=-0.15,scale=1080:1920[bg];[b]scale=1080:840:force_original_aspect_ratio=increase,crop=1080:840[fg];[full]scale=1080:310:force_original_aspect_ratio=decrease,pad=1080:310:(ow-iw)/2:(oh-ih)/2:black[site];[bg][fg]overlay=0:400[base];[base][site]overlay=0:1240[withsite];[withsite][1:v]overlay=0:0:format=auto,format=yuv420p[v]'
 dest=out/f'FANTIK69_{name}.mp4'
 run(['ffmpeg','-v','error','-y','-ss',st-base,'-i',src,'-i',png,'-t',min(en-st,19.9),'-filter_complex_threads','2','-filter_complex',vf,'-map','[v]','-map','0:a:0','-r','30','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart',dest])
 p=probe(dest);v=next(i for i in p['streams'] if i['codec_type']=='video');assert (v['width'],v['height'])==(1080,1920) and float(p['format']['duration'])<=20.1
 print('EXPORTED',dest, p['format']['duration'], 'crop',x,y,cw,ch,flush=True)
 run(['ffmpeg','-v','error','-y','-ss','2','-i',dest,'-frames:v','1','-vf','scale=540:960',out/f'{name}_preview.jpg'])
 png.unlink()
