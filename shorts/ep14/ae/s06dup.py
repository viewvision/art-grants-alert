import json
C=1970; S=1.8; END=13.8; N3='땅 사도 될 것 같은 건축주'
ops=[]
def op(o,**a): a['comp']=C; ops.append({'operation':o,'args':a})
def top(n,prev): op('expression.set',layer=n,property=['Effects','top','Slider'],expression=f'var p={json.dumps(prev)}; var t=320; for(var i=0;i<p.length;i++){{var l=thisComp.layer(p[i]); t+=l.effect("h")("Slider")+22;}} t')
ops.append({'operation':'text.set_content','args':{'comp':2020,'layer':'TITLE','text':N3}})
op('comp.set_props',props={'duration':END})
op('layer.replace_source',layer='UI',item=2020)
KIDS={'M02':['_t','_ts'],'M03':['_t','_ext','_sub'],'M04':['_t','_ext','_sub'],'M05':['_t','_ts'],'M06':['_t','_ts','_name','_av'],'M07':[],'M08':['_t','_ts'],'M09':['_t','_ts','_name','_av']}
NEW={'M02':2.3,'M06':3.3,'M03':4.2,'M04':4.7,'M05':5.4,'M07':7.2,'M08':8.3,'M09':9.7}
for m,t in NEW.items():
    for k in ['']+KIDS[m]: op('layer.set_timing',layer=m+k,inPoint=t+S,outPoint=END)
op('layer.set_timing',layer='TYPING_06',inPoint=2.7+S,outPoint=3.3+S)
op('layer.set_timing',layer='TYPING_09',inPoint=9.1+S,outPoint=9.7+S)
op('layer.set_timing',layer='TYPED',shift=S)
for n in ['BG','FEED','M01','M01_t','CLOCK','INPUT_TEXT']: op('layer.set_timing',layer=n,outPoint=END)
order=['M01','M02','M06','M03','M04','M05','M07','M08','M09']
for i,m in enumerate(order[2:],2): top(m,order[:i])
top('TYPING_06',['M01','M02']); top('TYPING_09',order[:8])
feed=['M01','M02','TYPING_06','M06','M03','M04','M05','M07','M08','TYPING_09','M09']
op('expression.set',layer='FEED',property=['Transform','Position'],expression=f'var p={json.dumps(feed)};var y=0;for(var i=0;i<p.length;i++){{var l=thisComp.layer(p[i]);if(time>=l.inPoint){{var n=Math.min(0,1750-l.effect("top")("Slider")-l.effect("h")("Slider"));y=ease(time,l.inPoint,l.inPoint+0.3,y,n);}}}}[0,y]')
op('expression.set',layer='CLOCK',property=['Text','Source Text'],expression='time<4.1?"9:02":time<5.1?"9:03":time<7.2?"9:04":time<10.1?"9:05":time<11.5?"9:06":"9:07"')
for l,t in [('M06_name',N3),('M09_name',N3),('M06_ts','오전 9:04'),('M05_ts','오전 9:05'),('M03_t','예상사업수지2차.pdf'),('M04_t','공간계획.pdf'),
            ('M05_t','의원·학원 면적은 이렇궁저렇궁.\r공사비랑 대출, 공실까지 반영했어요.'),
            ('M09_t','우와 이렇게 까지…전 생각도 못했는데.\r간판달면 밤티 날줄 알았는데…\r프필 바꿔야지.')]:
    op('text.set_content',layer=l,text=t)
# room-name note + laugh copied from s03s04_v2
for n in ['NOTE_BG','NOTE','SFX_laugh']:
    ops.append({'operation':'layer.copy_to_comp','args':{'comp':1841,'layer':n,'targetComp':C}})
op('layer.set_parent',layer='NOTE',parentLayer='NOTE_BG',jump=True)
op('text.set_content',layer='NOTE',text='대화방 이름 변경: '+N3)
for n in ['NOTE','NOTE_BG']: op('layer.set_timing',layer=n,shift=-0.2,outPoint=S)
op('layer.set_timing',layer='SFX_laugh',startTime=0.22)
for i,t in enumerate([2.3,3.3,4.2,4.7,5.4,7.2,8.3,9.7]):
    op('layer.create_footage',sourceItemId=1672,name=f'SFX_pop_{i+1:02d}'); op('layer.set_timing',layer=f'SFX_pop_{i+1:02d}',startTime=t+S)
op('comp.set_layer_order',layers=['NOTE','NOTE_BG','TYPED','CLOCK','INPUT_TEXT','UI'])
json.dump(ops,open('ae/s06dup.json','w'),ensure_ascii=False); print(len(ops))
