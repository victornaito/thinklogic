import numpy as np, wave
SR=44100; DUR=50.0
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def add(sig,t,g=1.0,pan=0.0):
    i=int(t*SR); 
    if i>=N: return
    s=sig[:N-i]*g
    L[i:i+len(s)]+=s*(1-max(pan,0)); R[i:i+len(s)]+=s*(1+min(pan,0))
def env(n,a=0.005,d=None):
    t=np.arange(n)/SR; d=d or n/SR
    return np.minimum(t/a,1)*np.exp(-t/(d/4))
def tone(f,d,wave_='sin',a=0.005):
    n=int(d*SR); t=np.arange(n)/SR
    ph=2*np.pi*f*t
    x=np.sin(ph) if wave_=='sin' else (2*((f*t)%1)-1 if wave_=='saw' else np.sign(np.sin(ph)))
    return x*env(n,a,d)
def lp(x,k):
    return np.convolve(x,np.ones(k)/k,mode='same')
def noise(d): return rng.standard_normal(int(d*SR))
def whoosh(d=0.35):
    n=int(d*SR); x=noise(d); t=np.linspace(0,1,n)
    x=x-lp(x,40)  # highpass-ish
    return lp(x,6)*np.sin(np.pi*t)**1.5*1.5
def pop():
    a=tone(520,0.12,'sin',0.002); b=tone(1040,0.06,'sin',0.001)*0.3
    a[:len(b)]+=b
    return a
def tick(): return tone(1800,0.03,'sin',0.001)
def tock(): return tone(1200,0.03,'sin',0.001)
def ding():
    a=tone(1318,0.7,'sin',0.002)
    for f,g,d in((1976,0.5,0.6),(2637,0.3,0.5)):
        b=tone(f,d,'sin',0.002)*g; a[:len(b)]+=b
    return a*0.6
def buzz(): return tone(110,0.25,'saw',0.005)*0.5
def boom():
    d=0.9;n=int(d*SR);t=np.arange(n)/SR
    f=90*np.exp(-t*4)+35
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4)*1.6+lp(noise(d),30)*np.exp(-t*8)*0.5
def riser(d=2.0):
    n=int(d*SR);t=np.linspace(0,1,n)
    x=noise(d); x=lp(x,12)*t**2*0.9
    f=200+800*t**2
    return x+np.sin(2*np.pi*np.cumsum(f)/SR)*t**2*0.25
def fanfare():
    out=np.zeros(int(1.4*SR))
    for i,f in enumerate([523,659,784,1047]):
        s=tone(f,0.5,'sq',0.005)*0.25; out[int(i*0.12*SR):int(i*0.12*SR)+len(s)]+=s[:len(out)-int(i*.12*SR)]
    return out
# ---------- música ----------
BPM=104; beat=60/BPM
roots=[55,55,65.4,49]  # A1 A1 C2 G1 por compasso
arp=[[220,261.6,329.6,261.6],[220,261.6,329.6,261.6],[261.6,329.6,392,329.6],[196,246.9,293.7,246.9]]
t=0.0; bar=0
while t<DUR:
    r=roots[bar%4]
    for b in range(4):
        tt=t+b*beat
        if tt>=DUR: break
        k=int(0.22*SR); kk=np.arange(k)/SR
        kick=np.sin(2*np.pi*np.cumsum(120*np.exp(-kk*25)+45)/SR)*np.exp(-kk*14)
        add(kick,tt,0.55)
        add(tone(r,beat*0.9,'saw',0.01)*0.12,tt)
        hh=noise(0.05); hh=(hh-lp(hh,8))*np.exp(-np.arange(len(hh))/SR*70)
        add(hh,tt+beat/2,0.12,0.2)
        for h in range(2):
            add(tone(arp[bar%4][(b*2+h)%4]*2,beat/2,'sq',0.003)*0.05,tt+h*beat/2,1,-0.3)
        if b in(1,3):
            sn=noise(0.12); sn=(sn-lp(sn,6))*np.exp(-np.arange(len(sn))/SR*35)
            add(sn,tt,0.28)
    t+=4*beat; bar+=1
# ---------- SFX ----------
add(boom(),0.0,0.9)
for t0 in (0.05,1.0,2.0): add(whoosh(),t0,0.5)
add(whoosh(0.5),3.0,0.5)
for i in range(11): add(tick(),3.4+i*0.045,0.35)   # contagem 0->55
add(boom(),4.3,0.8)
add(whoosh(),5.6,0.4)
Q=[8.0,14.5,21.0,29.5,36.0]; right=[1,1,1,1,1]
for q in Q:
    add(pop(),q,0.5)
    for j,c in enumerate((1.2,1.6,2.0)):
        add(whoosh(0.25),q+c,0.35); add(pop(),q+c+0.15,0.35)
    for j in range(4):  # tick-tock
        add(tick(),q+3.0+j*0.5,0.5); add(tock(),q+3.25+j*0.5,0.4)
    add(ding(),q+5.0,0.55)
    add(buzz(),q+5.0,0.3); add(whoosh(0.3),q+5.5,0.3)
add(riser(2.0),27.5,0.8); add(boom(),29.45,0.5)
add(whoosh(),42.5,0.5)
add(fanfare(),44.5,0.7); add(ding(),46.5,0.4)
# master
M=np.stack([L,R],1)
# sidechain-ish fade in/out
f=np.ones(N); f[:int(.05*SR)]=np.linspace(0,1,int(.05*SR)); f[-int(1.5*SR):]=np.linspace(1,0,int(1.5*SR))
M*=f[:,None]
M/=np.max(np.abs(M))*1.15
pcm=(M*32767).astype(np.int16)
with wave.open('public/trilha.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
print('ok')
