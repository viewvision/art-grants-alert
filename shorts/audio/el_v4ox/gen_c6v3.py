import json, urllib.request, concurrent.futures as cf
V="5XgfKMHL4qnyg2mabE5t"
L=[("c6v3","[worried] 구조보강부터 해야 하는데... [dramatic] 배보다 배꼽이 더 클 수 있습니다! ... ")]
def run(a):
    n,t,k,st=a
    body={"text":t,"model_id":"eleven_v3","voice_settings":{"stability":st,"similarity_boost":0.9,"speed":1.1}}
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V}?output_format=mp3_44100_192",data=json.dumps(body).encode(),headers={"xi-api-key":"dummy","Content-Type":"application/json"})
    out=f"{n}_t{k}.mp3"; open(out,"wb").write(urllib.request.urlopen(r,timeout=300).read()); return out
jobs=[(n,t,k,(0.0 if k<3 else 0.5)) for n,t in L for k in (1,2,3)]
with cf.ThreadPoolExecutor(3) as ex:
    for o in ex.map(run,jobs): print(o)
