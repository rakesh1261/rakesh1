# Ep 4: joins Kokoro phrase clips (tts.py). Usage: audio.py voice tempo
import subprocess, json, sys, glob
voice, TEMPO = sys.argv[1], float(sys.argv[2])
IG=0.09; LG=0.24
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
t=0.2; clips=[]; timing=[]; phr=[]
for li in range(7):
    ls=t; ps=[]
    for f in sorted(glob.glob(f"src/{voice}/l{li}_*.wav")):
        out=f.replace("src/","src/x_").replace("/l","_l")
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f,"-af",f"volume=0.7,atempo={TEMPO}","-ar","44100","-ac","1",out],check=True)
        clips.append((out,t)); ps.append(round(t,3)); t+=dur(out)+IG
    t-=IG; timing.append((round(ls,3),round(t,3))); phr.append(ps); t+=LG
total=t-LG+0.9
inp=sum([["-i",c] for c,_ in clips],[])
fc="".join(f"[{i}]adelay={int(st*1000)}[d{i}];" for i,(c,st) in enumerate(clips))
fc+="".join(f"[d{i}]" for i in range(len(clips)))+f"amix=inputs={len(clips)}:normalize=0,apad,atrim=0:{total:.3f},highpass=f=80,loudnorm=I=-15:TP=-1.5:LRA=9[out]"
subprocess.run(["ffmpeg","-y","-loglevel","error",*inp,"-filter_complex",fc,"-map","[out]","-ar","48000","voice.wav"],check=True)
json.dump({"timing":timing,"phrases":phr,"total":round(total,3)},open("timing.json","w"))
print(timing); print("total",round(total,2))
