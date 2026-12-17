import sys,json; sys.path.insert(0,'.')
from chatgen import Gen, dump
AV=1230; AVX=1231; RUN=1229; UI2=1396; N2='곧 땅 사실분'; EXT=int(sys.argv[1]) if len(sys.argv)>1 else 0
g=Gen('ep15_s06'); g.setup(N2,'9:02',12.0)
g.pill('2026년 12월 27일 일요일',0.0)
g.msg('R','하이염.',2.3,'오전 9:03')
g.file('R','사업성검토2차.pdf',2.9)
g.file('R','기본계획.pdf',3.4)
g.msg('R','의원·학원 면적은 이렇궁저렇궁.\n공사비랑 대출, 공실까지 넣었어요.',4.1,'오전 9:03')
g.typing(5.3,5.9)
g.msg('L','안녕하세요 건축사님~\n건축사님 연락만 기다리고 있었잖아요.',5.9,'오전 9:05',head=N2,avatar_item=AV)
g.img('R',EXT,7.2)
g.msg('R','외관은 이렇궁저렇궁 간판은 이렇게 달고.',8.3,'오전 9:06')
g.typing(9.1,9.7)
g.msg('L','간판달면 밥티 날줄 알았는데…\n프필 바꿔야지.',9.7,'오전 9:07',head=N2,avatar_item=AV)
ops=g.finish(UI2)
c=g.c
ops+=[{'operation':'layer.create_text','args':{'comp':c,'name':'TYPED','text':'똑.'}},
 {'operation':'text.set_style','args':{'comp':c,'layer':'TYPED','font':'Pretendard-Regular','fontSize':40,'fillColor':[0.1,0.1,0.1],'applyStroke':False,'justification':'left'}},
 {'operation':'property.set','args':{'comp':c,'layer':'TYPED','property':['Transform','Position'],'value':[170,1859]}},
 {'operation':'expression.set','args':{'comp':c,'layer':'TYPED','property':['Text','Source Text'],'expression':'var t=time; var s=\"\"; if(t>=0.5&&t<0.8)s=\"똑\"; else if(t>=0.8&&t<1.5)s=\"똑.\"; else if(t>=1.5&&t<1.75)s=\"똑\"; var cur=(t>0.3&&t<2.1&&Math.floor(t*3)%2==0)?\"|\":\"\"; s+cur'}},
 {'operation':'layer.set_timing','args':{'comp':c,'layer':'TYPED','startTime':0,'inPoint':0,'outPoint':2.2}},
 {'operation':'expression.set','args':{'comp':c,'layer':'INPUT_TEXT','property':['Transform','Opacity'],'expression':'(time>=0.3&&time<2.1)?0:100'}},
 {'operation':'comp.set_layer_order','args':{'comp':c,'layers':['TYPED','INPUT_TEXT']}}]
n=0; ch=[]; cur=[]
for o in ops:
    cur.append(o)
    if len(json.dumps(cur,ensure_ascii=False).encode())>12500: ch.append(cur[:-1]); cur=[o]
ch.append(cur)
for i,x in enumerate(ch): dump(x,f's06_c{i}.json')
print([len(x) for x in ch])
# s06b
g=Gen('ep15_s06b'); g.setup(N2,'9:08',4.5)
g.pill('곧 땅 사실분님이 프로필 사진을 변경했습니다',0.2)
g.msg('L','저 그럼 땅사러 GO~~~',0.9,'오전 9:08',head=N2,avatar_item=AVX)
g.img('L',RUN,1.9)
dump(g.finish(UI2),'s06b_c0.json'); print(len(g.ops))
