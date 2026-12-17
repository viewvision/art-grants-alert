import sys,json; sys.path.insert(0,'.')
from chatgen import Gen
AV=1230; SWEAT=1225; THUMB=1228; UI2=1396; N2='곧 땅 사실분'
g=Gen('ep15_s03s04'); g.setup(N2,'10:12',14.0,note=('대화방 이름 변경: 곧 땅 사실분',0.4,2.4))
g.pill('2026년 12월 20일 일요일',0.0)
g.msg('R','똑똑',2.5,'오전 10:12')
g.file('R','사업성검토.ppt',3.1)
g.typing(3.8,4.4)
g.msg('L','똑똑??;;;\n건축사님 연식이 ㅋㅋㅋ',4.4,'오전 10:13',head=N2,avatar_item=AV)
g.img('R',SWEAT,5.6)
g.typing(6.6,7.2,'R')
g.msg('R','역시 땅1 여기가 낫겠어요.\n아파트랑 학교가 가깝고 블라블라…\n의원과 학원 중심으로 계획해보죠.\n근방의 부동산하는 지인과도\n시장성검토 해볼께요.',7.2,'오전 10:15')
g.typing(10.0,10.6)
g.msg('L','꺄악~ 건축사님\n건축사님은 전에나 지금이나\n참 믿음이가네요 호호',10.6,'오전 10:16',head=N2,avatar_item=AV)
g.img('L',THUMB,11.8)
ops=g.finish(UI2)
chunks=[];cur=[];size=0
for o in ops:
    s=len(json.dumps(o,ensure_ascii=False,separators=(',',':')))
    if size+s>12500 and cur: chunks.append(cur);cur=[];size=0
    cur.append(o);size+=s
chunks.append(cur)
for i,c in enumerate(chunks): json.dump(c,open(f's0304_c{i}.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(ops),[len(c) for c in chunks])
