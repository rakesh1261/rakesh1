import subprocess, json
segs=[(1.03,4.52),(5.16,7.86),(8.67,12.35),(13.01,17.90),(18.59,24.68),(25.43,28.89),(29.40,33.82)]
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
