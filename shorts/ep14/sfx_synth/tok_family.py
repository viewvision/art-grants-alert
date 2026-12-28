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
rng=np.random.default_rng(7)
# 식은땀: slow falling "톡.. 톡.. 토옥↘"
save('sfx_sweat_tok.wav', seq((0,tok(1350)),(0.18,tok(1135)),(0.36,tok(900,0.05,0.25,0.7))))
# 주먹불끈: fast rising burst "다다다닥↗" ending on a strong tok
save('sfx_fire_tok.wav', seq(*[(i*0.045,tok(700*1.12**i)*(0.6+0.05*i)) for i in range(7)],(0.33,tok(1900,0.05,0.25)*1.1)))
# 물개박수: pitter-patter cluster of toks (clapping rhythm), ~1.1s
claps=[(i*0.11+rng.uniform(-0.01,0.01), tok(rng.uniform(1000,1300),0.01)*rng.uniform(0.7,1.0)) for i in range(10)]
save('sfx_clap_tok.wav', seq(*claps))
# 질주: rapid alternating toks with a downward glide at the end "다다다다-슝"
save('sfx_run_tok.wav', seq(*[(i*0.035,tok(1200 if i%2 else 1000)*0.8) for i in range(8)],(0.3,tok(1600,0.06,0.25,0.5))))
# 수줍음: soft high twinkle "또롱 또롱"
save('sfx_shy_tok.wav', seq((0,tok(1600,0.03)*0.6),(0.09,tok(2000,0.03)*0.6),(0.3,tok(1700,0.03)*0.5),(0.39,tok(2150,0.05,0.2)*0.5)), peak=0.5)
# 웃음 포인트 (ㅋㅋㅋ): bouncy laugh-cadence toks, high then tumbling down
lp=[1700,1900,1600,1800,1500,1650,1350]
save('sfx_laugh_tok.wav', seq(*[(i*0.075+(0.02 if i%2 else 0), tok(f,0.018)*(1-0.06*i)) for i,f in enumerate(lp)]))
# 계약서 도장 "쾅!": low thump + tok sparkle
t=np.arange(int(SR*0.35))/SR
thump=np.exp(-t/0.07)*np.sin(2*np.pi*(120*np.exp(-t/0.08)+55)*t)*np.minimum(1,t/0.001)
save('sfx_stamp_tok.wav', seq((0,thump*1.2),(0.02,tok(520,0.02)*0.6),(0.12,tok(1800,0.04,0.2)*0.4)))
# CHECK! 루프 (0.9초): beat마다 오르는 톡 4개, 루프 길이 정확히 맞춤
L=int(SR*0.9); out=np.zeros(L)
for i,f in enumerate([1000,1190,1340,1590]):
    x=tok(f,0.02,0.1)*0.9; s=int(i*0.225*SR); out[s:s+len(x)]+=x[:L-s]
save('sfx_check_loop_tok.wav', out)
# 엄지척 "띠링✦": confident low tok then bright two-note sparkle
save('sfx_thumb_tok.wav', seq((0,tok(800,0.02)*0.9),(0.1,tok(1600,0.03)*0.7),(0.16,tok(2400,0.06,0.35)*0.6),(0.24,tok(3200,0.05,0.3)*0.4)), peak=0.6)
