# Ep 3: TTSForFree Swara audio in 2 parts (p1 = lines 1-3, p2 = lines 4-7).
# Splits each part into voice lines at its longest silences, speeds 1.15x, tightens pauses.
import subprocess, json, re
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
def speech(f):
    out=subprocess.run(["ffmpeg","-i",f,"-af","silencedetect=noise=-35dB:d=0.25","-f","null","-"],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",out)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",out)]
    D=dur(f); sil=list(zip(st,en+[D]*(len(st)-len(en))))
    # speech spans between silences
    spans=[];prev=0.0
    for a,b in sil:
        if a-prev>0.05: spans.append([prev,a])
        prev=b
    if D-prev>0.05: spans.append([prev,D])
    return spans
def group(spans,n):
    gaps=sorted(range(len(spans)-1),key=lambda i:spans[i+1][0]-spans[i][1],reverse=True)[:n-1]
    cuts=sorted(gaps);out=[];s=0
    for c in cuts: out.append((spans[s][0],spans[c][1])); s=c+1
    out.append((spans[s][0],spans[-1][1])); return out
segs=[]
for f,n in [("src/p1.mp3",3),("src/p2.mp3",4)]:
    for a,b in group(speech(f),n): segs.append((f,a,b))
pad=0.06; gap=0.28; tempo=1.15
t=0.25;timing=[]
for i,(f,a,b) in enumerate(segs):
    a=max(0,a-pad);b+=pad
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(a),"-to",str(b),"-i",f,"-af",f"atempo={tempo}","-ar","44100","-ac","1",f"src/s{i}.wav"],check=True)
    d=dur(f"src/s{i}.wav"); timing.append((round(t,3),round(t+d,3))); t+=d+gap
total=t-gap+0.9
inputs=sum([["-i",f"src/s{i}.wav"] for i in range(len(segs))],[])
fc="".join(f"[{i}]adelay={int(timing[i][0]*1000)}[d{i}];" for i in range(len(segs)))
fc+="".join(f"[d{i}]" for i in range(len(segs)))+f"amix=inputs={len(segs)}:normalize=0,apad,atrim=0:{total:.3f},highpass=f=80,loudnorm=I=-15:TP=-1.5:LRA=9[out]"
subprocess.run(["ffmpeg","-y","-loglevel","error",*inputs,"-filter_complex",fc,"-map","[out]","-ar","48000","voice.wav"],check=True)
json.dump({"timing":timing,"total":total},open("timing.json","w"))
print([round(b-a,2) for f,a,b in segs]); print(timing,total)
