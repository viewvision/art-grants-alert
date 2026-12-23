# Edit a duplicate of ep15_s02 instead of rebuilding: retext, hide M05, extend, append new blocks
import sys,json; sys.path.insert(0,'.')
from chatgen import Gen, sfx, chunk
AV=1230; BOW=1729; POP=1672; N1='건물 안사신 분'; C='ep15_s02_v2'; END=22.5
OLD=['FEED','BG','TYPING_01','M01','M01_t','M01_ts','M01_name','M01_av','M02','M03','M03_t','M04','M04_t','M05','M05_t','M06','M06_t','M06_ts','M07','TYPING_08','M08','M08_t','M08_ts','M08_name','M08_av','M09','M09_t','M09_ext','M09_sub','M10','M10_t','M10_ext','M10_sub','M10_ts','TYPING_11','M11','M11_t','M11_ts','UI','CLOCK','INPUT_TEXT']
g=Gen(C)
g.names=[f'M{i:02d}' for i in range(1,12)]
g.scroll=['TYPING_01','M01','M02','M03','M04','M05','M06','M07','TYPING_08','M08','M09','M10','TYPING_11','M11']
P=[]
P.append(('text.set_content',dict(layer='M01_t',text='제가 이번에는 신축을 ㅎㅎ\r임대도 잘되고 건물도 멋졌으면\r좋겠어요!!\r아직 땅도 안샀눈~~데\r너무 빨리 연락했나요?')))
P.append(('text.set_content',dict(layer='M03_t',text='놉!')))
P.append(('text.set_content',dict(layer='M04_t',text='오히려 GOOD. 땅을 한번 볼까요?')))
P.append(('text.set_content',dict(layer='M06_t',text='사업계획부터 같이 GOGO')))
P.append(('text.set_content',dict(layer='M11_t',text='음. 딱봐도 땅1이 느좋.')))
P.append(('expression.set',dict(layer='M05',property=['Effects','h','Slider'],expression='-22')))
P.append(('layer.set_enabled',dict(layer='M05',enabled=False)))
P.append(('layer.set_enabled',dict(layer='M05_t',enabled=False)))
P.append(('layer.set_enabled',dict(layer='SFX_pop_04',enabled=False)))
for o,a in P: g.op(o,**a)
for n in OLD: g.op('layer.set_timing',layer=n,outPoint=END)
pops=[]
def M(*a,**k): g.msg(*a,**k); pops.append(a[2])
def Fi(*a): g.file(*a); pops.append(a[2])
M('R','먼저 기획업무 범위와 비용 췍 플리즈',12.1,'오후 7:58')
Fi('R','기획업무계약서.docx',12.8)
Fi('R','비용내역서.pdf',13.2)
g.typing(13.9,14.5)
M('L','헐 이렇게 자세하게 할수 있었네요^^^^\n그럼 기획부터 맡아주세요!!',14.5,'오후 8:01',head=N1,avatar_item=AV)
M('L','잘 부탁드립니다~~~',15.7,'오후 8:02')
g.img('L',BOW,16.3)
g.typing(20.2,20.7,'R')
M('R','ㅎㅎ 네. 구체적으로 살펴보고\n톡 드릴께요.',20.7,'오후 8:03')
names=json.dumps(g.scroll)
g.op('expression.set',layer='FEED',property=['Transform','Position'],expression=f'var p={names};var y=0;for(var i=0;i<p.length;i++){{var l=thisComp.layer(p[i]);if(time>=l.inPoint){{var n=Math.min(0,1750-l.effect("top")("Slider")-l.effect("h")("Slider"));y=ease(time,l.inPoint,l.inPoint+0.3,y,n);}}}}[0,y]')
g.op('expression.set',layer='CLOCK',property=['Text','Source Text'],expression='time<5.5?"7:52":time<7.6?"7:53":time<11.3?"7:55":time<14.5?"7:58":time<15.7?"8:01":time<20.7?"8:02":"8:03"')
T0,TS,T1=17.6,18.4,20.0
g.op('layer.create_solid',name='CT_DIM',color=[0,0,0])
g.op('layer.set_timing',layer='CT_DIM',startTime=0,inPoint=T0,outPoint=T1)
g.op('expression.set',layer='CT_DIM',property=['Transform','Opacity'],expression=f'linear(time,{T0},{T0+0.2},0,60)-linear(time,{T1-0.25},{T1},0,60)')
for nm,it,tin in [('CT_BASE',1731,T0),('CT_STAMP',1732,TS),('CT_LINES',1733,TS+0.05)]:
    g.op('layer.create_footage',sourceItemId=it,name=nm)
    g.op('layer.set_timing',layer=nm,startTime=0,inPoint=tin,outPoint=T1)
    g.op('property.set',layer=nm,property=['Transform','Position'],value=[618,920])
g.op('expression.set',layer='CT_BASE',property=['Transform','Scale'],expression=f'var t=time-inPoint; var s=t<0.12?ease(t,0,0.12,0,108):ease(t,0.12,0.22,108,100); var k=(time>={TS}&&time<{TS+0.1})?0.96:1; var o=linear(time,{T1-0.25},{T1},1,0); [s*o*k,s*o*k]')
for nm in ('CT_STAMP','CT_LINES'): g.op('layer.set_parent',layer=nm,parentLayer='CT_BASE',jump=False)
g.op('property.set',layer='CT_STAMP',property=['Transform','Anchor Point'],value=[425,581])
g.op('property.set',layer='CT_STAMP',property=['Transform','Position'],value=[425,581])
g.op('property.set',layer='CT_LINES',property=['Transform','Position'],value=[384,384])
g.op('expression.set',layer='CT_STAMP',property=['Transform','Scale'],expression='var t=time-inPoint; var s=t<0.08?linear(t,0,0.08,170,92):ease(t,0.08,0.16,92,100); [s,s]')
g.op('expression.set',layer='CT_LINES',property=['Transform','Opacity'],expression='Math.floor((time-inPoint)*8)%2==0?100:0')
for i,t in enumerate(pops): sfx(g,POP,t,f'SFX_pop_{10+i:02d}')
sfx(g,1721,16.3,'SFX_bow'); sfx(g,1737,TS,'SFX_stamp')
g.op('comp.set_layer_order',layers=['CT_LINES','CT_STAMP','CT_BASE','CT_DIM','CLOCK','INPUT_TEXT','UI'])
print(chunk(g.ops,'s02dup'),len(g.ops))
