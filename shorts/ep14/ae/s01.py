import sys,json; sys.path.insert(0,'.')
from chatgen import Gen
AV=1230; SCR=1223; AHA=1224
g=Gen('ep15_s01'); g.setup('건물 안사신 분','7:50',8.0,note=('대화방 이름: 건물 안사신 분',2.6,4.0))
g.pill('2026년 12월 16일 수요일',0.0)
g.typing(0.3,1.0)
g.msg('L','안녕.. 하세요? 건축사님',1.0,'오후 7:49',head='건물 안사신 분',avatar_item=AV)
g.msg('L','그때 건물 사는거 포기한..ㅎㅎ',1.8,'오후 7:49')
g.msg('R','누구?',4.2,'오후 7:50')
g.img('R',SCR,4.7,swap=[(AHA,6.2)])
g.msg('R','아 ㅎㅎ 그때 그..',6.7,'오후 7:51')
ops=g.finish(1253); json.dump(ops,open('s01_ops.json','w'),ensure_ascii=False); print(len(ops))
