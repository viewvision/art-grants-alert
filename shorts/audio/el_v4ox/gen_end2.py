import json, urllib.request, concurrent.futures as cf
A="5XgfKMHL4qnyg2mabE5t"; C="sf8Bpb1IU97NI9BHSMRf"
L=[("end2_arch",A,"[confident] 건물은 겉만 보고 살 수 없습니다... [firmly] 속까지 꼼꼼히 살펴야 합니다! ... ",0.9,1.1),
   ("end2_client",C,"[curious] 근데요, 건축사님... [playful] 제가 땅을 하나 보고 있는데... ",0.75,1.0)]
def run(a):
    n,v,t,sim,sp,k,st=a
    body={"text":t,"model_id":"eleven_v3","voice_settings":{"stability":st,"similarity_boost":sim,"speed":sp}}
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_192",data=json.dumps(body).encode(),headers={"xi-api-key":"dummy","Content-Type":"application/json"})
    out=f"{n}_t{k}.mp3"; open(out,"wb").write(urllib.request.urlopen(r,timeout=300).read()); return out
jobs=[(n,v,t,sim,sp,k,(0.0 if k<3 else 0.5)) for n,v,t,sim,sp in L for k in (1,2,3)]
with cf.ThreadPoolExecutor(3) as ex:
    for o in ex.map(run,jobs): print(o)
