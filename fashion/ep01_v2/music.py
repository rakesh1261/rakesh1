# Original synthesized track, 120 bpm, A minor; drop at 4.0 s. Plus sfx. No samples.
import numpy as np,soundfile as sf
SR=48000;D=25.0;N=int(D*SR);rng=np.random.default_rng(11);B=.5
hz=lambda m:440*2**((m-69)/12)
drum=np.zeros(N);mus=np.zeros((N,2));fx=np.zeros((N,2))
def add(buf,t,x,g=1,pan=0):
    s=int(t*SR)
    if s>=N or s<0:return
    x=x[:N-s]*g
    if buf.ndim==1:buf[s:s+len(x)]+=x
    else:buf[s:s+len(x),0]+=x*(1-max(0,pan));buf[s:s+len(x),1]+=x*(1+min(0,pan))
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);g=np.ones(len(f))
    if hi:g/=np.sqrt(1+(f/hi)**6)
    if lo:g*=1/np.sqrt(1+(lo/np.maximum(f,1))**6)
    return np.fft.irfft(F*g,len(x))
t=T(.32);kick=np.tanh(2.2*np.exp(-t*11)*np.sin(2*np.pi*np.cumsum(48+130*np.exp(-t*38))/SR))+.25*np.exp(-t*300)*rng.standard_normal(len(t))
t=T(.22);cl=filt(rng.standard_normal(len(t)),900,7000)*(np.exp(-t*24)+.7*np.exp(-((t-.012)/.004)**2)+.6*np.exp(-((t-.026)/.004)**2))
def hat(d):t=T(d);return filt(rng.standard_normal(len(t)),7500)*np.exp(-t*(5/d))
def saw(f,d,hi):
    t=T(d);x=np.zeros(len(t))
    for det in(-.006,0,.006):
        for k in range(1,int(min(hi*2.5,12000)/f)+1):x+=np.sin(2*np.pi*f*(1+det)*k*t+k)/k/np.sqrt(1+(k*f/hi)**4)
    return x/3
roots=[45,41,48,43]                      # Am F C G
ch={45:(57,60,64,67),41:(57,60,65,69),48:(55,60,64,67),43:(55,59,62,67)}
drop,brk,end=4.0,None,24.0
for b in range(int(D/B)):
    t0=b*B;on=drop<=t0<end;r=roots[int(max(0,t0)/2)%4]
    if on:
        add(drum,t0,kick,.95)
        if b%2:add(drum,t0,cl,.42)
        if (b%8)==6:add(drum,t0+.375,kick,.6)
    elif t0<3.0 and b%4==0:add(drum,t0,kick,.6)
    for q in range(4):
        if on or t0>=2:add(mus,t0+q*.125+(.012 if q%2 else 0),hat(.05 if q!=2 else .11),.10*(1 if q==2 else .55),.35 if q%2 else -.35)
    # syncopated bass
    if on:
        for off,ln,o in((0,.2,0),(.25,.2,12),(.375,.11,0)) if b%2==0 else ((.125,.2,0),(.375,.11,10)):
            tt=T(ln);x=np.tanh(1.6*saw(hz(r-12+o),ln,520))*np.minimum(1,tt/.004)*np.minimum(1,(ln-tt)/.02);add(mus,t0+off,x,.34)
    # stab chords on off-beats
    if t0<end:
        for off in((.25,) if on else ((0,) if b%2==0 else ())):
            tt=T(.24);x=sum(saw(hz(m),.24,2600 if on else 1100) for m in ch[r])*np.exp(-tt*11);add(mus,t0+off,x,.10 if on else .12,.15);add(mus,t0+off+.1875,x,.035,-.6)
    # hook melody
    if on:
        mel=[76,None,79,76,81,None,79,72,76,None,74,72,74,76,None,72];m=mel[(b*2)%16]
        for j in(0,1):
            m=mel[(b*2+j)%16]
            if m:tt=T(.3);x=(np.sin(2*np.pi*hz(m)*tt)+.4*np.sin(4*np.pi*hz(m)*tt)+.15*np.sin(6*np.pi*hz(m)*tt))*np.exp(-tt*10)*np.minimum(1,tt/.003);add(mus,t0+j*.25,x,.13,-.25);add(mus,t0+j*.25+.375,x,.045,.7)
# sidechain pump
p=np.ones(N);ta=np.arange(N)/SR;m=(ta>=drop)&(ta<end);p[m]=1-.55*np.exp(-((ta[m])%B)*9);mus*=p[:,None]
# sfx
def whoosh(d=.38):
    t=T(d);n=rng.standard_normal(len(t));a=filt(n,300,1500);b=filt(n,1800,9000);u=t/d;return (a*(1-u)+b*u)*np.sin(np.pi*u**1.6)**2
t=T(2.0);u=t/2;ris=filt(rng.standard_normal(len(t)),1500,9000)*u**3+.25*np.sin(2*np.pi*np.cumsum(220+900*u**2)/SR)*u**3;add(fx,2.0,ris*np.minimum(1,(2-t)/.03),.22)
t=T(.7);boom=np.tanh(2.5*np.exp(-t*6)*np.sin(2*np.pi*np.cumsum(42+110*np.exp(-t*22))/SR))+.35*filt(rng.standard_normal(len(t)),200,3500)*np.exp(-t*18)
add(fx,1.76,boom,.8);add(fx,4.0,boom,.55)
t=T(1.4);cr=filt(rng.standard_normal(len(t)),4000)*np.exp(-t*3.2)
for x in(4.0,19.0,24.0):add(fx,x,cr,.16)
def ding(m):t=T(.5);return (np.sin(2*np.pi*hz(m)*t)+.5*np.sin(2*np.pi*hz(m+12)*t))*np.exp(-t*9)
for i in range(5):
    s=4+3*i
    if i:add(fx,s-.16,whoosh(),.30,.3)
    add(fx,s+1.38,whoosh(),.34,-.3);add(fx,s+1.75,ding(84),.13);add(fx,s+1.83,ding(88),.13)
add(fx,18.84,whoosh(),.3);add(fx,21.34,whoosh(),.3)
for i in range(5):add(fx,19.8+i*.17,ding(76+[0,3,5,8,12][i]),.10)
mus=mus/np.abs(mus).max()
bed=.62*mus+.62*(drum/np.abs(drum).max())[:,None];f=np.ones(N);f[-int(.7*SR):]=np.linspace(1,0,int(.7*SR));
sf.write('bed.wav',np.tanh(bed*f[:,None])*.8,SR);sf.write('fx.wav',np.tanh(fx*1.1)*.9,SR)
