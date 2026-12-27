import json,sys,numpy as np,soundfile as sf,warnings,subprocess
warnings.filterwarnings('ignore')
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/kok/kokoro-v1.0.onnx','/home/claude/kok/voices-v1.0.bin')
L=[
[("पाँच हज़ार की शर्ट, फिर भी लुक सस्ता?","₹5,000 ki shirt, phir bhi look sasta?"),("गलती शर्ट की नहीं, इन पाँच आदतों की है।","Galti shirt ki nahi, in 5 aadaton ki hai")],
[("पहली, फ़िटिंग।","Pehli: fitting"),("शोल्डर सीम कंधे पर हो, नीचे नहीं।","Shoulder seam kandhe par ho, neeche nahi")],
[("दूसरी, बड़ा लोगो।","Doosri: bada logo"),("असली प्रीमियम चिल्लाता नहीं।","Asli premium chillata nahi"),("प्लेन ही क्लासी है।","Plain hi classy hai")],
[("तीसरी, गंदे जूते।","Teesri: gande joote"),("लोगों की नज़र जूतों पर ज़रूर जाती है।","Logon ki nazar jooton par zaroor jaati hai")],
[("चौथी, बेल्ट और जूतों का रंग।","Chauthi: belt aur jooton ka rang"),("फ़ॉर्मल लुक में दोनों मैच कीजिए।","Formal look mein dono match kijiye")],
[("पाँचवीं, सिलवटें।","Paanchvi: silvatein"),("आयरन नहीं, तो इम्प्रेशन नहीं।","Iron nahi, toh impression nahi")],
[("ये पाँच ठीक कीजिए,","Ye 5 theek kijiye,"),("और सिंपल शर्ट भी प्रीमियम लगेगी।","aur simple shirt bhi premium lagegi")],
[("सेव कीजिए, उस दोस्त को भेजिए,","SAVE kijiye, us dost ko bhejiye,"),("और ब्रांडवाले भैया को फ़ॉलो कीजिए।","aur Brandwale Bhaiya ko FOLLOW kijiye")],
]
SPEED=float(sys.argv[1]) if len(sys.argv)>1 else 1.15
def trim(x,sr):
    f=int(.01*sr);e=np.array([np.sqrt(np.mean(x[i:i+f]**2)) for i in range(0,len(x)-f,f)])
    on=np.where(e>.015*e.max())[0];return x[max(0,on[0]*f-int(.02*sr)):min(len(x),(on[-1]+1)*f+int(.05*sr))]
sr=24000;out=[np.zeros(int(.12*sr))];t=.12;T=[]
for li,l in enumerate(L):
    st=t;ph=[]
    for pi,(hi,cap) in enumerate(l):
        p=k.tokenizer.phonemize(hi,'hi').replace('r.','ɽ');assert 'ɽ' in k.tokenizer.vocab;x,_=k.create(p,voice='hm_psi',speed=SPEED,lang='hi',is_phonemes=True);x=trim(x,sr)
        n=int(.008*sr);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
        ph.append((round(t,3),round(t+len(x)/sr,3),cap));out.append(x);t+=len(x)/sr
        g=.13 if pi<len(l)-1 else .27
        out.append(np.zeros(int(g*sr)));t+=int(g*sr)/sr
        print(li,round(len(x)/sr,2),cap,'|',p, [c for c in p if c not in k.tokenizer.vocab])
    T.append(ph)
out.append(np.zeros(int(1.3*sr)));y=np.concatenate(out)
sf.write('raw.wav',y,sr);json.dump({'lines':T,'total':len(y)/sr},open('timing.json','w'),ensure_ascii=False)
print('TOTAL',len(y)/sr)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','raw.wav','-af','highpass=f=70,equalizer=f=140:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3.5:attack=4:release=70:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=6','-ar','48000','voice.wav'],check=True)
