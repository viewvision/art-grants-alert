import json, urllib.request, concurrent.futures as cf
V="5XgfKMHL4qnyg2mabE5t"
L=[("c1","[urgent] 잠깐만요! 이 건물, 사시면 안 될 것 같은데요!"),
   ("c2","[excited] 한번 보겠습니다~!"),
   ("c3","[gasps] [shocked] 잠깐만요! 이 건물, 기둥이 없어요!"),
   ("c4","[dramatic] 지금 이 지붕 무게를... 아무것도 안 받치고 있는 겁니다!"),
   ("c5","[firm] 크랙이나 누수의 원인을 봐야겠지만, 구조보강이 필요해 보입니다!")]
def run(a):
    n,t,k,st=a
    body={"text":t,"model_id":"eleven_v3","voice_settings":{"stability":st,"similarity_boost":0.9,"speed":1.1}}
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V}?output_format=mp3_44100_192",data=json.dumps(body).encode(),headers={"xi-api-key":"dummy","Content-Type":"application/json"})
    out=f"{n}_t{k}.mp3"; open(out,"wb").write(urllib.request.urlopen(r,timeout=300).read()); return out
jobs=[(n,t,k,(0.0 if k<3 else 0.5)) for n,t in L for k in (1,2,3)]
with cf.ThreadPoolExecutor(3) as ex:
    for o in ex.map(run,jobs): print(o)
