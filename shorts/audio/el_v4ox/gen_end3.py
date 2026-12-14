import json, urllib.request, concurrent.futures as cf
A="5XgfKMHL4qnyg2mabE5t"; C="sf8Bpb1IU97NI9BHSMRf"
AT="[excited] 건물은 겉만 보고 살 수 없습니다! [energetic] 속까지 꼼꼼히 살펴야 합니다!! [pause] ... "
CT="[curious] 근데요, 건축사님... [cute, playful] 제가 땅을 하나 보고 있는데요~... [pause] ... "
jobs=[("end3_arch",A,AT,0.9,1.12,k,st) for k,st in ((1,0.3),(2,0.3),(3,0.5),(4,0.5))]+[("end3_client",C,CT,0.75,1.0,k,st) for k,st in ((1,0.3),(2,0.3),(3,0.5))]
def run(a):
    n,v,t,sim,sp,k,st=a
    body={"text":t,"model_id":"eleven_v3","voice_settings":{"stability":st,"similarity_boost":sim,"speed":sp}}
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_192",data=json.dumps(body).encode(),headers={"xi-api-key":"dummy","Content-Type":"application/json"})
    out=f"{n}_t{k}.mp3"; open(out,"wb").write(urllib.request.urlopen(r,timeout=300).read()); return out
with cf.ThreadPoolExecutor(4) as ex:
    for o in ex.map(run,jobs): print(o)
