# Three alternative message-pop flavours
import numpy as np, wave
SR=48000
def save(name,x,peak=0.7):
    x=x/np.max(np.abs(x))*peak; x=np.concatenate([x,np.zeros(int(SR*0.05))])
    w=wave.open(name,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
def sweep(fs,dur,decay,att=0.0015):
    t=np.arange(int(SR*dur))/SR
    f=np.interp(t,np.linspace(0,dur,len(fs)),fs)
    env=np.exp(-t/decay)*np.minimum(1,t/att)
    return env*np.sin(2*np.pi*np.cumsum(f)/SR)
# A 물방울 뽁: pitch jumps UP fast (bubble "bloop")
save('pop_A_bubble.wav', sweep([350,1300,1500],0.08,0.03))
# B 둥근 뽁: low, round, short drop (soft lip pop)
save('pop_B_round.wav', sweep([520,260,200],0.07,0.018,0.001))
# C 톡: very short wood-ish tick with tiny body
t=np.arange(int(SR*0.06))/SR
c=np.exp(-t/0.012)*(np.sin(2*np.pi*900*t)+0.5*np.sin(2*np.pi*1850*t))*np.minimum(1,t/0.0008)
save('pop_C_tok.wav', c)
# C2: same tok, pitched up ~4 semitones
c2=np.exp(-t/0.012)*(np.sin(2*np.pi*1135*t)+0.5*np.sin(2*np.pi*2330*t))*np.minimum(1,t/0.0008)
save('pop_C2_tok_high.wav', c2)
