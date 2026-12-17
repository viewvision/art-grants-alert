# "Who?" and "Aha!" built from the same 'tok' timbre as the message pop (pop_C_tok)
import numpy as np, wave
SR=48000
def save(name,x,peak=0.7):
    x=x/np.max(np.abs(x))*peak; x=np.concatenate([x,np.zeros(int(SR*0.05))])
    w=wave.open(name,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
def tok(f,decay=0.012,dur=0.06,glide=1.0):
    t=np.arange(int(SR*dur))/SR
    fr=f*glide**(t/dur)
    ph=2*np.pi*np.cumsum(fr)/SR
    return np.exp(-t/decay)*(np.sin(ph)+0.5*np.sin(ph*2.055))*np.minimum(1,t/0.0008)
def seq(*items):
    n=int(SR*max(s+len(x)/SR for s,x in items)); o=np.zeros(n)
    for s,x in items: i=int(SR*s); o[i:i+len(x)]+=x
    return o
# 누구?: "톡 . 토옥?" second note higher and gliding up, a bit longer
save('sfx_who_tok.wav', seq((0,tok(900)), (0.15,tok(1010,0.035,0.16,1.25))))
# 아하!: quick rising "톡톡톡" into a brighter, longer final tok
save('sfx_aha_tok.wav', seq((0,tok(900)*0.7),(0.07,tok(1135)*0.8),(0.14,tok(1350)*0.9),(0.21,tok(1800,0.06,0.3))))
