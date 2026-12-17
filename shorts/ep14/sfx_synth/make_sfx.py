# Synthesized UI sounds (no recorded noise): message pop, "who?" rising boops, "aha!" ding
import numpy as np, wave
SR=48000
def tone(f0,f1,dur,decay,harm=0.15,curve='exp'):
    t=np.arange(int(SR*dur))/SR
    f=f0*(f1/f0)**(t/dur) if curve=='exp' else f0+(f1-f0)*t/dur
    ph=2*np.pi*np.cumsum(f)/SR
    env=np.exp(-t/decay)*np.minimum(1,t/0.002)
    return env*(np.sin(ph)+harm*np.sin(2*ph))
def pad(x,s): return np.concatenate([np.zeros(int(SR*s)),x])
def mix(*xs):
    n=max(len(x) for x in xs); o=np.zeros(n)
    for x in xs: o[:len(x)]+=x
    return o
def save(name,x,peak=0.7):
    x=x/np.max(np.abs(x))*peak
    x=np.concatenate([x,np.zeros(int(SR*0.05))])
    w=wave.open(name,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
# 뽁: quick downward pitch drop, short body
save('sfx_pop_synth.wav', tone(1100,380,0.09,0.025,0.1))
# 누구?: two soft boops, second higher and rising (question)
save('sfx_who_synth.wav', mix(tone(520,560,0.12,0.05,0.1), pad(tone(620,980,0.22,0.09,0.1,'lin'),0.16)))
# 아하!: tiny up-blip then bright bell ding
bell=tone(1568,1568,0.6,0.18,0.0)+0.35*tone(3136,3136,0.6,0.08,0.0)+0.2*tone(4704,4704,0.6,0.05,0.0)
save('sfx_aha_synth.wav', mix(tone(700,1400,0.06,0.03,0.1)*0.6, pad(bell,0.05)))
