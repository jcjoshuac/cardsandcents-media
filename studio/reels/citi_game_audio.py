import numpy as np, wave
from citi_game import INTRO, ROUND, ROUNDS, TOTAL
sr=44100; n=int(sr*TOTAL); out=np.zeros(n); rng=np.random.default_rng(1)
def put(sig,t,amp):
    i=int(t*sr); m=min(len(sig),n-i)
    if m>0: out[i:i+m]+=amp*sig[:m]
def tone(f,d,decay): tt=np.arange(int(sr*d))/sr; return np.sin(2*np.pi*f*tt)*np.exp(-tt*decay)
note=lambda m:440*2**((m-69)/12)
# music bed: 112 bpm, bouncy minor-ish loop
bpm=112; beat=60/bpm; prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
t=0;k=0
while t<TOTAL:
    ch=prog[k%4]
    for b in range(4):
        tb=t+b*beat
        kick=np.sin(2*np.pi*(50+70*np.exp(-np.arange(int(.2*sr))/sr*35))*np.arange(int(.2*sr))/sr)*np.exp(-np.arange(int(.2*sr))/sr*14)
        put(kick,tb,.30)
        hat=rng.standard_normal(int(.04*sr))*np.exp(-np.arange(int(.04*sr))/sr*90); put(hat,tb+beat/2,.05)
        if b%2==1: put(rng.standard_normal(int(.12*sr))*np.exp(-np.arange(int(.12*sr))/sr*30),tb,.09)
        put(tone(note(ch[0]-24),beat*.9,3),tb,.18)
        for j,m in enumerate([ch[0]+12,ch[2]+12,ch[1]+12,ch[2]+12]):
            put(tone(note(m),beat*.6,9)+.3*tone(note(m)*2,beat*.6,14),tb+j*beat/4,.05)
    t+=4*beat;k+=1
out*= .55
# sfx
for r,(_,_,_,is4,_) in enumerate(ROUNDS):
    t0=INTRO+r*ROUND
    sw=rng.standard_normal(int(.35*sr)); env=np.sin(np.linspace(0,np.pi,len(sw))); put(np.convolve(sw*env,np.ones(30)/30,'same'),t0,.25)
    for s in (0.4,1.4,2.4): put(tone(1800 if s<2.4 else 2200,.06,60),t0+s,.35)
    put(tone(note(76),.6,5)+tone(note(79),.6,5)+tone(note(84),.6,4),t0+3.4,.22)
to=INTRO+ROUND*len(ROUNDS)
for j,m in enumerate([72,76,79,84]): put(tone(note(m),.7,4),to+j*.09,.2)
fade=int(1.5*sr); out[-fade:]*=np.linspace(1,0,fade)
out=out/np.max(np.abs(out))*.85
d=(out*32767).astype(np.int16)
with wave.open('game_audio.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(np.column_stack([d,d]).ravel().tobytes())
