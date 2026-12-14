import json, urllib.request, concurrent.futures as cf
A="5XgfKMHL4qnyg2mabE5t"
T="[confident, upbeat] 건물은 겉만 보고 살 수 없습니다. [warmly, firm] 속까지 꼼꼼히 살펴야 합니다! [pause] ... "
jobs=[(k,st) for k,st in ((1,0.5),(2,0.5),(3,0.65),(4,0.65))]
def run(a):
    k,st=a
    body={"text":T,"model_id":"eleven_v3","voice_settings":{"stability":st,"similarity_boost":0.9,"speed":1.08}}
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{A}?output_format=mp3_44100_192",data=json.dumps(body).encode(),headers={"xi-api-key":"dummy","Content-Type":"application/json"})
    out=f"end4_arch_t{k}.mp3"; open(out,"wb").write(urllib.request.urlopen(r,timeout=300).read()); return out
with cf.ThreadPoolExecutor(4) as ex:
    for o in ex.map(run,jobs): print(o)
