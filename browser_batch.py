"""Browser-only, zero-paid-cost animal comedy batch producer."""
import json, math, os, shutil, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT=Path("output"); WORK=OUT/"work"; W,H,FPS=540,960,15
IDEAS=[
("The Cat's Budget Meeting",[("cat","Mittens","I called this meeting to discuss our spending."),("dog","Biscuit","Excellent. I spent the entire budget on snacks."),("cat","Mittens","There was a budget? I thought we had unlimited treats."),("dog","Biscuit","We did. Then I discovered delivery fees.")]),
("The Parrot's Secret",[("parrot","Captain Beak","I know what everyone says when the humans leave."),("dog","Biscuit","Tell us. We can keep a secret."),("parrot","Captain Beak","They said the dog is the smartest one here."),("cat","Mittens","That is definitely classified information.")]),
("The Duck's Job Interview",[("duck","Waddles","I am here for the position of office manager."),("cat","Mittens","What are your qualifications?"),("duck","Waddles","I can walk into a room and cause a quack-ward silence."),("cat","Mittens","You're hired. Please leave.")]),
("The Dog's Fitness Plan",[("dog","Biscuit","Starting today, I am becoming a fitness influencer."),("rabbit","Clover","Great. What's your first exercise?"),("dog","Biscuit","A five-minute sprint to the food bowl."),("rabbit","Clover","And the recovery plan?"),("dog","Biscuit","A three-hour nap. Subscribe for more.")])]
COLOURS={"cat":(236,177,110),"dog":(185,133,91),"parrot":(80,185,135),"duck":(245,208,75),"rabbit":(220,190,185)}
VOWELS=set("aeiouɑɐɒæəɛɜɞɪɔɵœʊʌ")
def cmd(a):
 p=subprocess.run(a,check=True,text=True,capture_output=True); return p.stdout.strip()
def font(n,b=False):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 return ImageFont.truetype(p,n) if Path(p).exists() else ImageFont.load_default()
def visemes(text,duration):
 ipa=cmd(["espeak-ng","-q","--ipa=1",text]); chars=[p for p in ipa.split("_") if p] or list(text.lower())
 weights=[1.5 if c in VOWELS else (.65 if c in "ptkbdgmfvszʃʒ" else 1) for c in chars]
 total=sum(weights); t=0; events=[]
 for c,w in zip(chars,weights):
  span=duration*w/total; c=c.lower(); lead=c[0]
  shape=("closed" if lead in "pbm" else "teeth" if lead in "fv" else "round" if lead in "ouw" else "wide" if lead in "ei" else "open" if lead in VOWELS else "closed")
  events.append((t,t+span,shape)); t+=span
 return events
def frame(animal,name,line,title,shape):
 im=Image.new("RGB",(W,H),(250,242,226)); d=ImageDraw.Draw(im)
 d.rounded_rectangle((18,18,W-18,H-18),radius=34,fill=(255,250,240),outline=(70,60,55),width=4)
 d.text((42,48),title[:36],font=font(25,True),fill=(55,50,48))
 col=COLOURS.get(animal,(180,160,130))
 d.ellipse((95,205,445,555),fill=col,outline=(65,55,50),width=7)
 if animal=="cat":
  d.polygon([(130,260),(145,125),(245,225)],fill=col,outline=(65,55,50)); d.polygon([(295,225),(395,125),(410,260)],fill=col,outline=(65,55,50))
 elif animal=="rabbit":
  d.ellipse((155,75,245,300),fill=col,outline=(65,55,50),width=6); d.ellipse((295,75,385,300),fill=col,outline=(65,55,50),width=6)
 elif animal=="dog":
  d.ellipse((75,240,180,420),fill=(135,90,65),outline=(65,55,50),width=5); d.ellipse((360,240,465,420),fill=(135,90,65),outline=(65,55,50),width=5)
 elif animal=="parrot": d.polygon([(250,205),(345,300),(260,345)],fill=(245,150,45),outline=(65,55,50))
 elif animal=="duck": d.ellipse((170,310,370,435),fill=(245,150,35),outline=(65,55,50),width=4)
 for x in (185,315):
  d.ellipse((x,315,x+40,365),fill="white",outline=(45,40,38),width=3); d.ellipse((x+14,330,x+29,352),fill=(35,30,28))
 d.ellipse((235,395,305,440),fill=(55,45,42))
 if shape=="closed": d.line((245,460,295,460),fill=(55,35,35),width=7)
 elif shape=="teeth":
  d.rounded_rectangle((225,445,315,490),radius=12,fill=(100,45,40)); d.rectangle((235,447,305,462),fill="white")
 elif shape=="round": d.ellipse((245,445,295,510),fill=(65,25,35),outline=(45,30,30),width=4)
 elif shape=="wide": d.ellipse((220,445,320,495),fill=(75,25,35),outline=(45,30,30),width=4)
 else:
  d.ellipse((230,440,310,515),fill=(75,25,35),outline=(45,30,30),width=4); d.ellipse((252,480,288,500),fill=(205,90,115))
 d.text((W//2,610),name,anchor="mm",font=font(35,True),fill=(55,45,40))
 d.rounded_rectangle((42,690,W-42,870),radius=26,fill="white",outline=(80,70,65),width=4)
 words=line.split(); lines=[]; cur=""
 for word in words:
  trial=(cur+" "+word).strip()
  if d.textbbox((0,0),trial,font=font(25,True))[2]>W-115: lines.append(cur); cur=word
  else: cur=trial
 if cur: lines.append(cur)
 y=735
 for part in lines[:4]: d.text((W//2,y),part,anchor="mm",font=font(25,True),fill=(45,40,38)); y+=38
 return im
def main():
 for x in ("ffmpeg","ffprobe","espeak-ng"):
  if not shutil.which(x): raise RuntimeError("Missing executable: "+x)
 OUT.mkdir(exist_ok=True); shutil.rmtree(WORK,ignore_errors=True); WORK.mkdir()
 api_story=OUT/"api_story.json"
 if api_story.exists():
  generated=json.loads(api_story.read_text(encoding="utf-8"))
  title=generated["title"]
  lines=[(s["animal"],s["character"],s["dialogue"]) for s in generated["scenes"]]
 else:
  title,lines=IDEAS[int(os.getenv("GITHUB_RUN_NUMBER","1"))%len(IDEAS)]
 videos=[]; report=[]
 for idx,(animal,name,text) in enumerate(lines,1):
  sd=WORK/f"scene_{idx:02d}"; fd=sd/"frames"; fd.mkdir(parents=True)
  audio=sd/"voice.wav"; cmd(["espeak-ng","-s","150","-v","en-us","-w",str(audio),text])
  duration=float(cmd(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(audio)]))+0.45
  events=visemes(text,duration); count=math.ceil(duration*FPS)
  for n in range(count):
   t=n/FPS; shape=next((s for a,b,s in events if a<=t<b),"closed")
   frame(animal,name,text,title,shape).save(fd/f"frame_{n:05d}.png")
  video=sd/"scene.mp4"
  cmd(["ffmpeg","-y","-framerate",str(FPS),"-i",str(fd/"frame_%05d.png"),"-i",str(audio),"-t",f"{duration:.3f}","-vf","scale=1080:1920:flags=lanczos,setsar=1","-c:v","libx264","-preset","ultrafast","-crf","25","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-shortest",str(video)])
  videos.append(video); report.append({"scene":idx,"animal":animal,"character":name,"dialogue":text,"duration_seconds":round(duration,2)})
 concat=WORK/"concat.txt"; concat.write_text("".join("file '"+str(p.resolve())+"'\n" for p in videos))
 final=OUT/"animal_comedy_draft.mp4"
 cmd(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c:v","libx264","-preset","ultrafast","-crf","25","-c:a","aac","-b:a","128k","-pix_fmt","yuv420p","-movflags","+faststart",str(final)])
 dur=float(cmd(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(final)]))
 streams=json.loads(cmd(["ffprobe","-v","error","-show_entries","stream=width,height","-select_streams","v:0","-of","json",str(final)]))["streams"][0]
 qa={"file_valid":final.stat().st_size>50000,"duration_15_to_60":15<=dur<=60,"vertical_1080x1920":streams.get("width")==1080 and streams.get("height")==1920,"scene_count":3<=len(report)<=5}
 result={"status":"DRAFT_READY_FOR_MANUAL_REVIEW" if all(qa.values()) else "QA_FAILED","title":title,"video_file":str(final),"duration_seconds":round(dur,2),"resolution":"1080x1920","fps":FPS,"lip_sync":"Approximate IPA-sequence-to-viseme animation; not forced phoneme alignment.","voice":"Offline eSpeak NG","qa":qa,"scenes":report,"limitations":["Deterministic templates, not a cloud LLM.","IPA symbols are distributed across measured utterance duration; timing may be imperfect.","No external footage or music."],"publication":"NOT UPLOADED. Human approval required.","cost_policy":"No paid API, cloud inference, GPU rental, or automatic paid fallback."}
 (OUT/"draft_report.json").write_text(json.dumps(result,indent=2))
 print(json.dumps(result,indent=2))
 if not all(qa.values()): raise SystemExit("QA failed")
if __name__=="__main__": main()
