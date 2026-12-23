import json
C=1908; END=20.5; G=3.0
ops=[]
def op(o,**a): a['comp']=C; ops.append({'operation':o,'args':a})
op('comp.set_props',props={'duration':END})
# shift existing layers by G
T={'VO_3_expert':(9.3,9.3,13.78),'VO_1_expert':(0.4,0.4,1.68),'WHO1':(0,0.4,3),'SUB1':(0,0.4,3),'WHO2':(-0.5,3.3,9),'SUB2':(-0.5,3.3,9),
   'WHO3':(1.5,9.3,14.2),'SUB3':(1.5,9.3,14.2),'THINK':(3,14.3,17.5),'SHARE':(-0.5,3.4,9),'LABEL_EXP_A':(0,0,3),'LABEL_ARCH':(-0.5,3,9),
   'LABEL_EXP_B':(1.5,9,17.5),'PIP_ARCH_A':(0,0,3),'PIP_EXP':(-0.5,3,9),'PIP_ARCH_B':(1.5,9,17.5),'BIG_EXP_A':(0,0,3),'BIG_ARCH':(-0.5,3,9),'BIG_EXP_B':(1.5,9,17.5)}
# greeting duplicates first (from un-shifted sources)
for src,new in [('PIP_EXP','G_PIP_EXP'),('LABEL_ARCH','G_LABEL_ARCH'),('WHO2','G_WHO'),('SUB2','G_SUB')]:
    op('layer.duplicate',layer=src,newName=new)
for n,(s,i,o) in T.items():
    if o>=17.5: op('layer.set_timing',layer=n,shift=G,outPoint=END)
    else: op('layer.set_timing',layer=n,shift=G)
for n in ['TIMER','CHROME']: op('layer.set_timing',layer=n,outPoint=END)
op('layer.set_props',layer='BIG_ARCH 2',props={'name':'G_BIG_ARCH'})
for n in ['G_BIG_ARCH','G_PIP_EXP','G_LABEL_ARCH','G_WHO','G_SUB']:
    op('layer.set_timing',layer=n,shift=-G,outPoint=3)
op('text.set_content',layer='G_SUB',text='안녕하세요. 오랜만 입니다.')
for n in ['WHO1','WHO3']: op('text.set_content',layer=n,text='최수집')
op('text.set_content',layer='SUB2',text='지금 의원하고 학원으로 계획 중인데\r요즘 어느 정도 면적이 수요가 있나요?')
op('layer.replace_source',layer='SHARE',item=1905)
op('layer.replace_source',layer='CHROME',item=1903)
for n in ['LABEL_EXP_A','LABEL_EXP_B']: op('layer.replace_source',layer=n,item=1904)
op('layer.replace_source',layer='VO_2_arch',item=1902)
op('layer.set_timing',layer='VO_2_arch',startTime=6.3)
op('layer.create_footage',sourceItemId=1735,name='VO_0_arch'); op('layer.set_timing',layer='VO_0_arch',startTime=0.3)
# s05-4 share card: blank base + blinking red "면적표 수정 중…"
for it,n in [(1906,'EDIT_CARD'),(1907,'EDIT_SUB')]:
    op('layer.create_footage',sourceItemId=it,name=n)
    op('property.set',layer=n,property=['Transform','Position'],value=[730,970])
    op('layer.set_timing',layer=n,startTime=17.3,inPoint=17.3,outPoint=END)
op('expression.set',layer='EDIT_SUB',property=['Transform','Opacity'],expression='Math.floor((time-inPoint)*3)%2==0?100:0')
op('comp.set_layer_order',layers=['EDIT_SUB','EDIT_CARD','THINK'])
json.dump(ops,open('ae/s05dup.json','w'),ensure_ascii=False)
print(len(ops))
