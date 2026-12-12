import subprocess,concurrent.futures,json
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
p=Path('fresh');p.mkdir(exist_ok=True)
scenes=[('half_million',3440,3465),('rent_story',3543,3571),('relationship',1760,1809),('comedy_guests',2350,2365),('concert_cost',2186,2216)]
def get(x):
 name,a,b=x
 f=p/(name+'.mp4')
 cmd=['yt-dlp','--no-playlist','--retries','2','--socket-timeout','20','-S','res:720','--download-sections',f'*{a}-{b}','--force-keyframes-at-cuts','--merge-output-format','mp4','-o',str(f),'https://www.twitch.tv/videos/2946161444']
 subprocess.run(cmd,check=True)
 return x
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 for fut in concurrent.futures.as_completed([ex.submit(get,x) for x in scenes]):
  try: print('DOWNLOADED',fut.result(),flush=True)
  except Exception as e: print('FAIL',str(e),flush=True)
m=WhisperModel('base',device='cpu',compute_type='int8',cpu_threads=4)
for name,a,b in scenes:
 f=p/(name+'.mp4')
 if not f.exists():continue
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-vn','-ac','1','-ar','16000','-f','f32le','-'])
 segs,_=m.transcribe(np.frombuffer(raw,dtype=np.float32).copy(),language='ru',beam_size=4,word_timestamps=True,condition_on_previous_text=False)
 rows=[dict(start=round(z.start,2),end=round(z.end,2),text=z.text.strip(),words=[dict(start=round(w.start,2),end=round(w.end,2),word=w.word) for w in z.words or []]) for z in segs]
 (p/(name+'.json')).write_text(json.dumps(rows,ensure_ascii=False))
 print('ASR',name,json.dumps([{k:v for k,v in x.items() if k!='words'} for x in rows],ensure_ascii=False),flush=True)
 subprocess.run(['ffmpeg','-v','error','-y','-ss','5','-i',str(f),'-frames:v','1','-vf','scale=640:-2',str(p/(name+'.jpg'))],check=True)
