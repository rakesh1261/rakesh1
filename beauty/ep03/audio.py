# Ep 3: TTSForFree Swara audio, 2 parts. Phrase spans mapped by hand from silencedetect (-35dB, 0.25s).
# Each script line = list of phrase spans; phrase gaps tightened to IG, line gaps to LG; sped up by TEMPO.
import subprocess, json
P1, P2 = "src/p1.mp3", "src/p2.mp3"
LINES = [
  [(P1,0.26,1.07),(P1,1.45,2.37),(P1,3.59,5.70)],                                   # Silky baal / bina dandruff? / champi galat?
  [(P1,6.81,9.28),(P1,10.46,11.47),(P1,11.84,13.56),(P1,14.00,15.60)],              # Mummy... / aaj todte / 4 myths / chautha mummy wala
  [(P1,16.70,17.42),(P1,17.97,19.29),(P1,19.86,23.83)],                             # pehla sach / ugata nahi / nariyal tel...
  [(P2,0.25,0.83),(P2,1.12,1.83),(P2,2.91,4.68),(P2,5.02,6.42)],                    # doosra / dandruff hai? / scalp avoid / badh sakta
  [(P2,7.50,7.98),(P2,8.45,9.41),(P2,9.86,11.58),(P2,12.60,13.14),(P2,13.55,14.64)],# teesra / thoda sa / lengths ends / baal hain / pakode
  [(P2,15.82,16.28),(P2,16.69,18.08),(P2,18.57,20.63),(P2,21.05,22.20)],            # chautha / raat bhar / 1-2 ghante / mild shampoo
  [(P2,23.58,25.78),(P2,26.88,27.67),(P2,28.82,29.90),(P2,31.00,31.72),(P2,32.10,34.33)], # soft shiny / naya oil / patch test / save / follow
]
PAD=0.04; IG=0.08; LG=0.22; TEMPO=1.38
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
t=0.2; clips=[]; timing=[]; phr=[]
for li,line in enumerate(LINES):
    ls=t; ps=[]
    for pi,(f,a,b) in enumerate(line):
        out=f"src/l{li}_{pi}.wav"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(max(0,a-PAD)),"-to",str(b+PAD),"-i",f,"-af",f"atempo={TEMPO}","-ar","44100","-ac","1",out],check=True)
        d=dur(out); clips.append((out,t)); ps.append(round(t,3)); t+=d+IG
    t-=IG; timing.append((round(ls,3),round(t,3))); phr.append(ps); t+=LG
total=t-LG+0.9
inp=sum([["-i",c] for c,_ in clips],[])
fc="".join(f"[{i}]adelay={int(st*1000)}[d{i}];" for i,(c,st) in enumerate(clips))
fc+="".join(f"[d{i}]" for i in range(len(clips)))+f"amix=inputs={len(clips)}:normalize=0,apad,atrim=0:{total:.3f},highpass=f=80,loudnorm=I=-15:TP=-1.5:LRA=9[out]"
subprocess.run(["ffmpeg","-y","-loglevel","error",*inp,"-filter_complex",fc,"-map","[out]","-ar","48000","voice.wav"],check=True)
json.dump({"timing":timing,"phrases":phr,"total":round(total,3)},open("timing.json","w"))
print(timing); print("total",round(total,2))
