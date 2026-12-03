import subprocess,json,concurrent.futures
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
from PIL import Image,ImageDraw
P=Path('review');P.mkdir(exist_ok=True)
slugs=["BloodyAstuteSheepCmonBruh-CpNBmnLRdAUJE9BJ","GracefulKathishDaikonUnSane-TYwx2IB7DoYhak9z","VastEnchantingGrasshopperDBstyle-IhokOAKdY18pADoZ","VictoriousSillyLasagnaKeyboardCat-AmU8FIxCaHGQIN6R","DarkDirtyKiwiShadyLulu-cgFrwjGKzG0wfB5o","SneakyRealPresidentHeyGirl-BmizzYcHbqPlw-oo","FunPeppyNuggetsBrokeBack-jiyw2FRPVz_kksxG","RockyWanderingArmadilloShadyLulu-usd4W-TJPCslIgsW","LazyClearBunnyCharlieBitMe-f_dx07RKA7Lnlry_","RoundSavageBunnyWoofer-rqh27jUthNsYxVN8","MuddyConcernedEggTBCheesePull-0rW7uoYR02o0AEEq","HelpfulCreativeManateeBCouch-ObeVGCmoLsgiruj_","BraveSquareDootCharlietheUnicorn-168_KnqUEi2PIWks","ZanyEncouragingDurianTwitchRaid-PgcOmTs740S_r9GU","FitPricklyParrotEleGiggle-u0o4-d3hT_uoM04p","EasyKathishPeanutDatSheffy-ssNBw9byo7jJ8_GN","SweetTameHabaneroHeyGuys-8_MuZGRu706_6veO","AttractiveIronicPepperSSSsss-jZ9nYXzJskswAtsf","ColorfulDeliciousMousePupper-BQmJ5rCnvr3JLMWi"]
def download(pair):
 i,slug=pair
 url='https://www.twitch.tv/fantik_69/clip/'+slug
 dst=P/f'clip_{i:02}.mp4'
 cmd=['yt-dlp','--no-playlist','--retries','2','--socket-timeout','20','-S','res:1080','--merge-output-format','mp4','-o',str(dst), '--print','after_move:%(title)s',url]
 try:
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=100)
  if not dst.exists(): raise RuntimeError(r.stderr[-400:])
  d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(dst)]))
  print('FETCHED',i,d,r.stdout.strip(),flush=True)
  return dict(id=i,url=url,title=r.stdout.strip(),duration=d,file=dst.name)
 except Exception as e:
  print('FAILED',i,str(e),flush=True);return dict(id=i,url=url,error=str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
 rows=list(pool.map(download,enumerate(slugs,1)))
(P/'metadata.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
model=WhisperModel('base',device='cpu',compute_type='int8',cpu_threads=4)
for row in rows:
 if 'file' not in row:continue
 i=row['id'];f=P/row['file'];d=row['duration']
 try:
  raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-vn','-ac','1','-ar','16000','-f','f32le','-'])
  segments,_=model.transcribe(np.frombuffer(raw,dtype=np.float32).copy(),language='ru',beam_size=3,word_timestamps=True,vad_filter=True,condition_on_previous_text=False)
  row['phrases']=[dict(start=round(s.start,2),end=round(s.end,2),text=s.text.strip(),words=[dict(start=round(w.start,2),end=round(w.end,2),word=w.word) for w in s.words or [] if w.start is not None and w.end is not None]) for s in segments]
 except Exception as e:row['asr_error']=str(e)
 for j,frac in enumerate((.1,.35,.6,.85)):
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(d*frac),'-i',str(f),'-frames:v','1','-vf','scale=640:-2',str(P/f'clip_{i:02}_frame_{j}.jpg')],check=False)
 print('REVIEW',i,json.dumps({k:v if k!='phrases' else [{x:y for x,y in a.items() if x!='words'} for a in v] for k,v in row.items()},ensure_ascii=False),flush=True)
 (P/'metadata.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
print('COMPLETE',sum('file' in r for r in rows),flush=True)
