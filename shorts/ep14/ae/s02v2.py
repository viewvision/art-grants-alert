import sys,json; sys.path.insert(0,'.')
from chatgen import Gen, sfx, chunk
AV=1230; SHY=1671; FIST=1665; BOW=1729; POP=1672
N1='건물 안사신 분'; C='ep15_s02_v2'
g=Gen(C); g.setup(N1,'7:52',21.0)
pops=[]
def M(*a,**k): n=g.msg(*a,**k); pops.append(a[2]); return n
def Fi(*a): n=g.file(*a); pops.append(a[2]); return n
g.typing(0.2,1.0)
M('L','제가 이번에는 신축을 ㅎㅎ\n임대도 잘되고 건물도 멋졌으면\n좋겠어요!!\n아직 땅도 안샀눈~~데\n너무 빨리 연락했나요?',1.0,'오후 7:52',head=N1,avatar_item=AV)
g.img('L',SHY,2.6)
M('R','놉!',4.0)
M('R','오히려 GOOD. 땅을 한번 볼까요?',4.5)
M('R','사업계획부터 같이 GOGO',5.0,'오후 7:53')
g.img('R',FIST,5.7)
g.typing(7.0,7.6)
M('L','호호 역시 건축사님과는 말이\n통할거라고 생각했어요.\n후보지는 두군데에요.',7.6,'오후 7:55',head=N1,avatar_item=AV)
Fi('L','땅1.zip',8.6)
Fi('L','땅2.zip',9.0,'오후 7:55')
g.typing(9.6,10.2,'R')
M('R','음. 딱봐도 땅1이 느좋.',10.2)
M('R','먼저 기획업무 범위와 비용 췍 플리즈',10.9,'오후 7:58')
Fi('R','기획업무계약서.docx',11.6)
Fi('R','비용내역서.pdf',12.0)
g.typing(12.7,13.3)
M('L','헐 이렇게 자세하게 할수 있었네요^^^^\n그럼 기획부터 맡아주세요!!',13.3,'오후 8:01',head=N1,avatar_item=AV)
M('L','잘 부탁드립니다~~~',14.5,'오후 8:02')
g.img('L',BOW,15.1)
g.typing(19.0,19.5,'R')
M('R','ㅎㅎ 네. 구체적으로 살펴보고\n톡 드릴께요.',19.5,'오후 8:03')
ops=g.finish(1253)
# clock follows story time
ops.append({'operation':'expression.set','args':{'comp':C,'layer':'CLOCK','property':['Text','Source Text'],'expression':'time<5?"7:52":time<7.6?"7:53":time<10.2?"7:55":time<13.3?"7:58":time<14.5?"8:01":time<19.5?"8:02":"8:03"'}})
# contract pixel insert over dimmed chat (16.4 ~ 18.8)
T0,TS,T1=16.4,17.2,18.8
ops+=[{'operation':'layer.create_solid','args':{'comp':C,'name':'CT_DIM','color':[0,0,0]}},
 {'operation':'layer.set_timing','args':{'comp':C,'layer':'CT_DIM','startTime':0,'inPoint':T0,'outPoint':T1}},
 {'operation':'expression.set','args':{'comp':C,'layer':'CT_DIM','property':['Transform','Opacity'],'expression':f'linear(time,{T0},{T0}+0.2,0,60)-linear(time,{T1}-0.25,{T1},0,60)'}}]
POPC=f'var t=time-inPoint; var s=t<0.12?ease(t,0,0.12,0,108):ease(t,0.12,0.22,108,100); var o=linear(time,{T1}-0.25,{T1},1,0); [s*o,s*o]'
for nm,it,tin in [('CT_BASE',1731,T0),('CT_STAMP',1732,TS),('CT_LINES',1733,TS+0.05)]:
    ops+=[{'operation':'layer.create_footage','args':{'comp':C,'sourceItemId':it,'name':nm}},
      {'operation':'layer.set_timing','args':{'comp':C,'layer':nm,'startTime':0,'inPoint':tin,'outPoint':T1}},
      {'operation':'property.set','args':{'comp':C,'layer':nm,'property':['Transform','Position'],'value':[540+78,960-40]}}]
    if nm!='CT_BASE': ops.append({'operation':'layer.set_parent','args':{'comp':C,'layer':nm,'parentLayer':'CT_BASE','jump':False}})
ops.append({'operation':'property.set','args':{'comp':C,'layer':'CT_STAMP','property':['Transform','Position'],'value':[384,384]}})
ops.append({'operation':'property.set','args':{'comp':C,'layer':'CT_LINES','property':['Transform','Position'],'value':[384,384]}})
ops.append({'operation':'expression.set','args':{'comp':C,'layer':'CT_BASE','property':['Transform','Scale'],'expression':POPC.replace('var o=','var k=time>='+str(TS)+'&&time<'+str(TS)+'+0.1?0.96:1; var o=').replace('[s*o,s*o]','[s*o*k,s*o*k]')}})
# stamp slams down from 160% with no anticipation, lines blink
ops.append({'operation':'expression.set','args':{'comp':C,'layer':'CT_STAMP','property':['Transform','Scale'],'expression':'var t=time-inPoint; var s=t<0.08?linear(t,0,0.08,170,92):ease(t,0.08,0.16,92,100); [s,s]'}})
ops.append({'operation':'property.set','args':{'comp':C,'layer':'CT_STAMP','property':['Transform','Anchor Point'],'value':[425,581]}})
ops.append({'operation':'property.set','args':{'comp':C,'layer':'CT_STAMP','property':['Transform','Position'],'value':[425,581]}})
ops.append({'operation':'expression.set','args':{'comp':C,'layer':'CT_LINES','property':['Transform','Opacity'],'expression':'Math.floor((time-inPoint)*8)%2==0?100:0'}})
ops.append({'operation':'comp.set_layer_order','args':{'comp':C,'layers':['CT_LINES','CT_STAMP','CT_BASE','CT_DIM','CLOCK']}})
for i,t in enumerate(pops): sfx(g,POP,t,f'SFX_pop_{i+1:02d}')
sfx(g,1721,2.6,'SFX_shy'); sfx(g,1718,5.7,'SFX_fire'); sfx(g,1721,15.1,'SFX_bow'); sfx(g,1737,TS,'SFX_stamp')
print(chunk(ops,'s02v2'), len(ops))
