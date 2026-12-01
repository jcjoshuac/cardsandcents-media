import numpy as np, wave
sr=44100; bpm=84; beat=60/bpm; bar=4*beat; total=34.0
t=np.arange(int(sr*total))/sr; out=np.zeros_like(t)
def note(f): return 440*2**((f-69)/12)
chords=[[48,55,64,71],[45,52,60,67],[41,48,57,64],[43,50,59,65]]  # Cmaj7 Am7 Fmaj7 G7
def add(freq,start,dur,amp,kind='pad'):
    i0=int(start*sr); n=int(dur*sr); 
    if i0>=len(out): return
    n=min(n,len(out)-i0); tt=np.arange(n)/sr
    if kind=='pad':
        w=(np.sin(2*np.pi*freq*tt)+0.3*np.sin(2*np.pi*freq*2*tt+0.3))*np.minimum(1,tt/0.6)*np.minimum(1,(dur-tt)/0.8)
    else:
        w=np.sin(2*np.pi*freq*tt)*np.exp(-tt*4.5)+0.2*np.sin(2*np.pi*freq*3*tt)*np.exp(-tt*9)
    out[i0:i0+n]+=amp*w
k=0; s=0.0
while s<total:
    ch=chords[k%4]
    for m in ch: add(note(m),s,bar+0.6,0.05)
    add(note(ch[0]-12),s,bar,0.09)
    arp=[ch[1]+12,ch[2]+12,ch[3]+12,ch[2]+12,ch[1]+12,ch[3]+12,ch[2]+12,ch[3]+12]
    for j,m in enumerate(arp): add(note(m),s+j*beat/2,beat*1.5,0.045,'pluck')
    for j in range(4):  # soft kick + hat
        i0=int((s+j*beat)*sr); n=int(0.25*sr)
        if i0+n<len(out):
            tt=np.arange(n)/sr
            if j%2==0: out[i0:i0+n]+=0.22*np.sin(2*np.pi*(55+60*np.exp(-tt*30))*tt)*np.exp(-tt*12)
            h=int((s+j*beat+beat/2)*sr); hn=int(0.05*sr)
            if h+hn<len(out): out[h:h+hn]+=0.02*np.random.randn(hn)*np.exp(-np.arange(hn)/sr*80)
    s+=bar; k+=1
fade=int(2*sr); out[-fade:]*=np.linspace(1,0,fade); out[:int(0.3*sr)]*=np.linspace(0,1,int(0.3*sr))
out=out/np.max(np.abs(out))*0.6
d=(out*32767).astype(np.int16); st=np.column_stack([d,d]).ravel()
with wave.open('music.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())
