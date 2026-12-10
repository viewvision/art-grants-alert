import json, urllib.request, concurrent.futures as cf
A="5XgfKMHL4qnyg2mabE5t"; C="sf8Bpb1IU97NI9BHSMRf"
L=[("end_arch",A,"[surprised] 포기라뇨?? [excited] 제 생각엔 오히려 기회입니다!!",0.9,1.1),
   ("end_client",C,"[shocked] 네에?!?!?",0.75,1.0)]
def run(a):
    n,v,t,sim,sp,k,st=a
    body={"text":t,"model_id":"eleven_v3","voice_settings":{"stability":st,"similarity_boost":sim,"speed":sp}}
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_192",data=json.dumps(body).encode(),headers={"xi-api-key":"dummy","Content-Type":"application/json"})
    out=f"{n}_t{k}.mp3"; open(out,"wb").write(urllib.request.urlopen(r,timeout=300).read()); return out
jobs=[(n,v,t,sim,sp,k,(0.0 if k<3 else 0.5)) for n,v,t,sim,sp in L for k in (1,2,3)]
with cf.ThreadPoolExecutor(3) as ex:
    for o in ex.map(run,jobs): print(o)
