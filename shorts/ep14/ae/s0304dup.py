import sys,json; sys.path.insert(0,'.')
from chatgen import Gen, sfx
C=1841; END=17.5; N2='곧 땅사실 건축주'
g=Gen(C); g.names=[f'M{i:02d}' for i in range(1,8)]
g.op('comp.set_props',props={'duration':END})
g.op('layer.set_props',layer='M08',name='M10')
for l,t in [('NOTE','대화방 이름 변경: '+N2),('M04_name',N2),('M07_name',N2),
            ('M06_t','역시 땅1 여기가 낫겠어요.\r아파트랑 학교가 가깝고 블라블라…\r의원과 학원 중심으로 계획해보죠.'),
            ('M07_t','꺄악~ 건축사님 (엄지척)\r건축사님은 전에나 지금이나\r참 믿음이가네요 호호')]:
    g.op('text.set_content',layer=l,text=t)
for n in ['BG','FEED','M01','M01_t','CLOCK','INPUT_TEXT']+[n for n in ['M02','M02_t','M02_ts','M03','M03_t','M03_ext','M03_sub','M04','M04_t','M04_ts','M04_name','M04_av','M05','M06','M06_t','M06_ts','M07','M07_t','M07_ts','M07_name','M07_av','M10']]:
    g.op('layer.set_timing',layer=n,outPoint=END)
n9=g.msg('R','임대전문가와도 검토 해볼께요.',12.0,'오전 10:17')
n10=g.img('L',1730,12.7)
g.op('expression.set',layer='M10',property=['Effects','top','Slider'],expression='var p=["M01","M02","M03","M04","M05","M06","M07","M08","M09"]; var t=320; for(var i=0;i<p.length;i++){var l=thisComp.layer(p[i]); t+=l.effect("h")("Slider")+22;} t')
g.op('layer.set_timing',layer='M10',startTime=15.0,inPoint=15.0,outPoint=END)
g.op('layer.set_timing',layer='SFX_clap',startTime=15.0)
sc=["M01","M02","M03","TYPING_04","M04","M05","TYPING_06","M06","TYPING_07","M07","M08","M09","M10"]
g.op('expression.set',layer='FEED',property=['Transform','Position'],expression=f'var p={json.dumps(sc)};var y=0;for(var i=0;i<p.length;i++){{var l=thisComp.layer(p[i]);if(time>=l.inPoint){{var n=Math.min(0,1750-l.effect("top")("Slider")-l.effect("h")("Slider"));y=ease(time,l.inPoint,l.inPoint+0.3,y,n);}}}}[0,y]')
g.op('expression.set',layer='CLOCK',property=['Text','Source Text'],expression='time<4.4?"10:12":time<7.2?"10:13":time<10.6?"10:15":time<12?"10:16":"10:17"')
for n in [n9,n9+'_t',n9+'_ts',n10]: g.op('layer.set_timing',layer=n,outPoint=END)
sfx(g,1672,12.0,'SFX_pop_06'); sfx(g,1738,12.7,'SFX_check_a'); sfx(g,1738,13.6,'SFX_check_b')
g.op('comp.set_layer_order',layers=['NOTE','NOTE_BG','CLOCK','INPUT_TEXT','UI'])
json.dump(g.ops,open('s0304dup.json','w'),ensure_ascii=False,separators=(',',':')); print(len(g.ops), len(json.dumps(g.ops,ensure_ascii=False)))
