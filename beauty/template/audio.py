import subprocess, json
segs=[(1.37,5.09),(5.53,8.02),(8.61,14.24),(14.79,19.44),(20.40,25.67),(26.52,31.35),(31.93,37.48)]
pad=0.06; gap=0.28; tempo=1.15
parts=[];t=0.25;timing=[]
for i,(a,b) in enumerate(segs):
    a-=pad;b+=pad
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(a),"-to",str(b),"-i","src/raw.wav","-af",f"atempo={tempo}","-ar","44100","-ac","1",f"src/s{i}.wav"],check=True)
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"src/s{i}.wav"]))
    timing.append((round(t,3),round(t+d,3))); t+=d+gap
total=t-gap+0.9
# build concat with silences
inputs=[];flt=[];n=0
for i in range(len(segs)):
    inputs+=["-i",f"src/s{i}.wav"]
fc="".join(f"[{i}]adelay={int(timing[i][0]*1000)}[d{i}];" for i in range(len(segs)))
fc+="".join(f"[d{i}]" for i in range(len(segs)))+f"amix=inputs={len(segs)}:normalize=0,apad,atrim=0:{total:.3f},highpass=f=80,loudnorm=I=-15:TP=-1.5:LRA=9[out]"
subprocess.run(["ffmpeg","-y","-loglevel","error",*inputs,"-filter_complex",fc,"-map","[out]","-ar","48000","voice.wav"],check=True)
json.dump({"timing":timing,"total":total},open("timing.json","w"))
print(timing,total)
