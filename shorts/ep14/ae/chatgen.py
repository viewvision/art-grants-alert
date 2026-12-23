#!/usr/bin/env python3
"""Ep15 messenger scene -> list of ae_do batch ops (Artlist AE MCP).
Layout is expression-driven: bubble sizes follow text, stacking follows sizes,
pop + feed scroll follow each layer's inPoint. Editing text or sliding layers in AE just works."""
import json, sys

BG=[166/255,186/255,206/255]; YEL=[1,214/255,10/255,1]; WHITE=[1,1,1,1]; INK=[0.1,0.1,0.1]; GREY=[70/255,80/255,95/255]
PILL=[140/255,160/255,182/255,1]; HDR_BTN=[226/255,234/255,242/255,1]; RED=[230/255,60/255,60/255,1]
TOP0=320; GAP=22; HEAD=50; LIMIT=1750
POP=("var t=time-inPoint; var s;"
     "if(t<0){s=0;}else if(t<0.12){s=ease(t,0,0.12,0,108);}else{s=ease(t,0.12,0.22,108,100);}")

class Gen:
    def __init__(s,comp,fps=29.97):
        s.c=comp; s.ops=[]; s.names=[]; s.scroll=[]; s.fps=fps
    def op(s,o,**a):
        if o!='comp.create': a.setdefault('comp',s.c)
        def r(v):
            if isinstance(v,float): return round(v,4)
            if isinstance(v,list): return [r(x) for x in v]
            return v
        s.ops.append({"operation":o,"args":{k:r(v) for k,v in a.items()}})
    def text(s,name,txt,font='Pretendard-Medium',size=42,color=INK,just='left',leading=None,parent=None,pos=None,expr=None):
        s.op('layer.create_text',name=name,text=txt)
        st=dict(layer=name,font=font,fontSize=size,fillColor=color,applyStroke=False,justification=just)
        if leading: st.update(leading=leading,autoLeading=False)
        s.op('text.set_style',**st)
        if parent: s.op('layer.set_parent',layer=name,parentLayer=parent,jump=True)
        if pos is not None: s.op('property.set',layer=name,property=['Transform','Position'],value=pos)
        if expr: s.op('expression.set',layer=name,property=['Transform','Position'],expression=expr)
    def sliders(s,name,hexpr):
        s.op('effect.add',layer=name,matchName='ADBE Slider Control',name='top')
        s.op('effect.add',layer=name,matchName='ADBE Slider Control',name='h')
        prev=json.dumps(s.names)
        s.op('expression.set',layer=name,property=['Effects','top','Slider'],
             expression=f'var p={prev}; var t={TOP0}; for(var i=0;i<p.length;i++){{var l=thisComp.layer(p[i]); t+=l.effect("h")("Slider")+{GAP};}} t')
        s.op('expression.set',layer=name,property=['Effects','h','Slider'],expression=hexpr)
    def timing(s,name,t_in,t_out=None):
        a=dict(layer=name,startTime=0,inPoint=t_in)
        if t_out is not None: a['outPoint']=t_out
        s.op('layer.set_timing',**a)
    def popscale(s,name,base=100):
        k='' if base==100 else f'*{base/100}'
        s.op('expression.set',layer=name,property=['Transform','Scale'],expression=POP+f' [s{k},s{k}]')

    # ---------- chrome
    def setup(s,title,clock,dur,note=None):
        s.op('comp.create',name=s.c,width=1080,height=1920,fps=s.fps,duration=dur,bgColor=BG)
        s.op('layer.create_solid',name='BG',color=BG)
        s.op('layer.create_null',name='FEED')
        s.op('property.set',layer='FEED',property=['Transform','Anchor Point'],value=[0,0,0])
        s.title=title; s.clock=clock; s.note=note
    def ui_comp(s,name,title):
        """reusable header+input comp (transparent)"""
        c0=s.c; s.c=name
        s.op('comp.create',name=name,width=1080,height=1920,fps=s.fps,duration=600,bgColor=BG)
        s.op('layer.create_shape',name='HEADER')
        s.op('property.set',layer='HEADER',property=['Transform','Position'],value=[0,0])
        grp=[('hdr_bg',[1080,292],[540,146],0,BG+[1]),('back',[110,110],[95,205],55,HDR_BTN),('pill',[210,110],[935,205],55,HDR_BTN),('batt',[80,32],[940,78],12,INK+[1])]
        for i,(n,sz,p,r,col) in enumerate(grp,1):
            s.op('shape.add_group',layer='HEADER',name=n); s.op('shape.add_rect',layer='HEADER',groupIndex=i,size=sz,position=p,roundness=r); s.op('shape.add_fill',layer='HEADER',groupIndex=i,color=col)
        gi=len(grp)
        for j,hh in enumerate([14,22,30,38]):
            gi+=1; s.op('shape.add_group',layer='HEADER',name=f'sig{j}'); s.op('shape.add_rect',layer='HEADER',groupIndex=gi,size=[10,hh],position=[805+j*16,92-hh/2],roundness=3); s.op('shape.add_fill',layer='HEADER',groupIndex=gi,color=INK+[1])
        for n,v in [('chev',[[108,178],[80,205],[108,232]]),('m1',[[960,186],[1002,186]]),('m2',[[960,205],[1002,205]]),('m3',[[960,224],[1002,224]]),('mag_h',[[900,215],[915,230]])]:
            gi+=1; s.op('shape.add_group',layer='HEADER',name=n); s.op('shape.add_path',layer='HEADER',groupIndex=gi,vertices=v,closed=False); s.op('shape.add_stroke',layer='HEADER',groupIndex=gi,color=INK+[1],width=7)
        gi+=1; s.op('shape.add_group',layer='HEADER',name='mag'); s.op('shape.add_ellipse',layer='HEADER',groupIndex=gi,size=[36,36])
        s.op('property.set',layer='HEADER',property=['Contents','mag','Transform','Position'],value=[886,201])
        s.op('shape.add_stroke',layer='HEADER',groupIndex=gi,color=INK+[1],width=6)
        s.text('TITLE',title,font='Pretendard-Bold',size=50,just='center',pos=[540,223])
        s.op('layer.create_shape',name='INPUT')
        s.op('property.set',layer='INPUT',property=['Transform','Position'],value=[0,0])
        for i,(n,sz,p,r,col) in enumerate([('in_bg',[1080,150],[540,1847],0,BG+[1]),('in_pill',[980,90],[540,1845],45,[236/255,241/255,246/255,1]),('plus',[72,66],[102,1845],33,WHITE)],1):
            s.op('shape.add_group',layer='INPUT',name=n); s.op('shape.add_rect',layer='INPUT',groupIndex=i,size=sz,position=p,roundness=r); s.op('shape.add_fill',layer='INPUT',groupIndex=i,color=col)
        s.text('PLUS','+',size=56,just='center',pos=[102,1865])
        s.c=c0
    def chrome(s,ui_item):
        s.op('layer.create_footage',sourceItemId=ui_item,name='UI')
        s.text('CLOCK',s.clock,font='Pretendard-SemiBold',size=44,pos=[110,92])
        s.text('INPUT_TEXT','메시지 입력',font='Pretendard-Regular',size=40,color=[150/255,158/255,168/255],pos=[170,1859])
        names=json.dumps(s.scroll)
        s.op('expression.set',layer='FEED',property=['Transform','Position'],expression=
             f'var p={names};var y=0;for(var i=0;i<p.length;i++){{var l=thisComp.layer(p[i]);if(time>=l.inPoint){{var n=Math.min(0,{LIMIT}-l.effect("top")("Slider")-l.effect("h")("Slider"));y=ease(time,l.inPoint,l.inPoint+0.3,y,n);}}}}[0,y]')
        order=['CLOCK','INPUT_TEXT','UI']
        if s.note:
            txt,t0,t1=s.note
            s.op('layer.create_shape',name='NOTE_BG'); s.op('shape.add_group',layer='NOTE_BG',name='bg')
            s.op('shape.add_rect',layer='NOTE_BG',groupIndex=1,size=[300,112],roundness=28); s.op('shape.add_fill',layer='NOTE_BG',groupIndex=1,color=RED)
            s.text('NOTE',txt,font='Pretendard-Bold',size=54,color=[1,1,1],just='center')
            s.op('expression.set',layer='NOTE_BG',property=['Contents','bg','Contents','Rectangle Path 1','Size'],expression='var r=thisComp.layer("NOTE").sourceRectAtTime(time,false);[r.width+96,112]')
            s.op('property.set',layer='NOTE_BG',property=['Transform','Anchor Point'],value=[0,0])
            s.op('property.set',layer='NOTE_BG',property=['Transform','Position'],value=[540,1710])
            s.op('layer.set_parent',layer='NOTE',parentLayer='NOTE_BG',jump=True)
            s.op('property.set',layer='NOTE',property=['Transform','Position'],value=[0,19])
            s.timing('NOTE_BG',t0,t1); s.timing('NOTE',t0,t1); s.popscale('NOTE_BG')
            order=['NOTE','NOTE_BG']+order
        s.op('comp.set_layer_order',layers=order)

    # ---------- blocks
    def _name(s): return f'M{len(s.names)+1:02d}'
    def pill(s,txt,t):
        n=s._name(); tn=n+'_t'
        s.op('layer.create_shape',name=n); s.op('shape.add_group',layer=n,name='bubble')
        s.op('shape.add_rect',layer=n,groupIndex=1,size=[300,60],roundness=30); s.op('shape.add_fill',layer=n,groupIndex=1,color=PILL)
        s.text(tn,txt,font='Pretendard-Medium',size=32,color=[1,1,1],just='center')
        s.op('expression.set',layer=n,property=['Contents','bubble','Contents','Rectangle Path 1','Size'],expression=f'var r=thisComp.layer("{tn}").sourceRectAtTime(time,false); [r.width+60,60]')
        s.op('expression.set',layer=n,property=['Contents','bubble','Contents','Rectangle Path 1','Position'],expression='[0,30]')
        s.op('property.set',layer=n,property=['Transform','Anchor Point'],value=[0,0])
        s.sliders(n,'60')
        s.op('layer.set_parent',layer=n,parentLayer='FEED',jump=True)
        s.op('expression.set',layer=n,property=['Transform','Position'],expression='[540, effect("top")("Slider")]')
        s.op('layer.set_parent',layer=tn,parentLayer=n,jump=True)
        s.op('property.set',layer=tn,property=['Transform','Position'],value=[0,41])
        s.timing(n,t); s.timing(tn,t); s.popscale(n); s.names.append(n); s.scroll.append(n); return n
    def msg(s,side,txt,t,ts='',head=None,avatar_item=None):
        n=s._name(); tn=n+'_t'; L=(side=='L'); hd=HEAD if (L and head) else 0
        s.op('layer.create_shape',name=n); s.op('shape.add_group',layer=n,name='bubble')
        s.op('shape.add_rect',layer=n,groupIndex=1,size=[300,100],roundness=40); s.op('shape.add_fill',layer=n,groupIndex=1,color=WHITE if L else YEL)
        s.text(tn,txt.replace('\n','\r'),leading=56)
        s.op('expression.set',layer=n,property=['Contents','bubble','Contents','Rectangle Path 1','Size'],expression=f'var r=thisComp.layer("{tn}").sourceRectAtTime(time,false); [r.width+60, r.height+44]')
        s.op('expression.set',layer=n,property=['Contents','bubble','Contents','Rectangle Path 1','Position'],expression='var s=thisProperty.propertyGroup(1).size; [s[0]/2, s[1]/2]')
        SZ='content("bubble").content("Rectangle Path 1").size'
        if L: s.op('property.set',layer=n,property=['Transform','Anchor Point'],value=[0,0])
        else: s.op('expression.set',layer=n,property=['Transform','Anchor Point'],expression=f'[{SZ}[0],0]')
        s.sliders(n,f'{SZ}[1]+{hd}')
        s.op('layer.set_parent',layer=n,parentLayer='FEED',jump=True)
        s.op('expression.set',layer=n,property=['Transform','Position'],expression=(f'[150, effect("top")("Slider")+{hd}]' if L else '[1040, effect("top")("Slider")]'))
        s.op('layer.set_parent',layer=tn,parentLayer=n,jump=True)
        s.op('expression.set',layer=tn,property=['Transform','Position'],expression='var r=sourceRectAtTime(time,false); [30-r.left, 22-r.top]')
        kids=[tn]
        if ts:
            sn=n+'_ts'; s.text(sn,ts,font='Pretendard-Regular',size=28,color=GREY,just='left' if L else 'right',parent=n,
                expr=(f'var s=thisLayer.parent.{SZ}; [s[0]+14, s[1]-8]' if L else f'var s=thisLayer.parent.{SZ}; [-14, s[1]-8]'))
            kids.append(sn)
        if L and head:
            nn=n+'_name'; s.text(nn,head,font='Pretendard-Medium',size=32,parent=n,pos=[0,-14]); kids.append(nn)
            if avatar_item:
                an=n+'_av'; s.op('layer.create_footage',sourceItemId=avatar_item,name=an)
                s.op('layer.set_parent',layer=an,parentLayer=n,jump=True)
                s.op('property.set',layer=an,property=['Transform','Scale'],value=[50,50]); s.op('property.set',layer=an,property=['Transform','Position'],value=[-72,-2])
                kids.append(an)
        s.timing(n,t)
        for k in kids: s.timing(k,t)
        s.popscale(n); s.names.append(n); s.scroll.append(n); return n
    def img(s,side,item,t,size=420,swap=None):
        """swap=[(item,t)] : same-slot motion change"""
        n=s._name(); L=(side=='L')
        s.op('layer.create_footage',sourceItemId=item,name=n)
        s.op('property.set',layer=n,property=['Transform','Anchor Point'],value=[0 if L else 840,0])
        s.sliders(n,str(size))
        s.op('layer.set_parent',layer=n,parentLayer='FEED',jump=True)
        s.op('expression.set',layer=n,property=['Transform','Position'],expression=(f'[150, effect("top")("Slider")]' if L else '[1040, effect("top")("Slider")]'))
        s.timing(n,t, swap[0][1] if swap else None); s.popscale(n,base=size/840*100); s.names.append(n); s.scroll.append(n)
        for k,(it,ts_) in enumerate(swap or []):
            sn=f'{n}_swap{k+1}'; s.op('layer.create_footage',sourceItemId=it,name=sn)
            s.op('property.set',layer=sn,property=['Transform','Anchor Point'],value=[0 if L else 840,0])
            s.op('layer.set_parent',layer=sn,parentLayer='FEED',jump=True)
            s.op('expression.set',layer=sn,property=['Transform','Position'],expression=f'thisComp.layer("{n}").transform.position')
            nxt=swap[k+1][1] if k+1<len(swap) else None
            s.timing(sn,ts_,nxt)
            b=size/840
            s.op('expression.set',layer=sn,property=['Transform','Scale'],expression=f'var t=time-inPoint; var s=100; if(t<0.08){{s=ease(t,0,0.08,92,106);}}else{{s=ease(t,0.08,0.2,106,100);}} [s*{b},s*{b}]')
        return n
    def file(s,side,fname,t,ts=''):
        n=s._name(); L=(side=='L'); ext=fname.split('.')[-1].upper()
        col={'ZIP':[70/255,80/255,95/255,1],'PPT':[210/255,90/255,50/255,1],'PDF':[200/255,50/255,50/255,1],'JPG':[60/255,140/255,90/255,1],'DOCX':[40/255,90/255,180/255,1]}.get(ext,[70/255,80/255,95/255,1])
        s.op('layer.create_shape',name=n)
        s.op('shape.add_group',layer=n,name='icon'); s.op('shape.add_rect',layer=n,groupIndex=1,size=[76,76],position=[62,60],roundness=18); s.op('shape.add_fill',layer=n,groupIndex=1,color=col)
        s.op('shape.add_group',layer=n,name='bubble'); s.op('shape.add_rect',layer=n,groupIndex=2,size=[580,120],position=[290,60],roundness=36); s.op('shape.add_fill',layer=n,groupIndex=2,color=WHITE if L else YEL)
        s.op('property.set',layer=n,property=['Transform','Anchor Point'],value=[0 if L else 580,0])
        s.sliders(n,'120')
        s.op('layer.set_parent',layer=n,parentLayer='FEED',jump=True)
        s.op('expression.set',layer=n,property=['Transform','Position'],expression=(f'[150, effect("top")("Slider")]' if L else '[1040, effect("top")("Slider")]'))
        kids=[]
        for kn,txt,f_,sz,colr,pos,j in [(n+'_ext',ext,'Pretendard-Bold',24,[1,1,1],[62,69],'center'),(n+'_t',fname,'Pretendard-SemiBold',36,INK,[122,62],'left'),(n+'_sub','파일 · 저장','Pretendard-Regular',26,GREY,[122,102],'left')]:
            s.text(kn,txt,font=f_,size=sz,color=colr,just=j,parent=n,pos=pos); kids.append(kn)
        if ts:
            sn=n+'_ts'; s.text(sn,ts,font='Pretendard-Regular',size=28,color=GREY,just='left' if L else 'right',parent=n,pos=[594,112] if L else [-14,112]); kids.append(sn)
        s.timing(n,t)
        for k in kids: s.timing(k,t)
        s.popscale(n); s.names.append(n); s.scroll.append(n); return n
    def typing(s,t0,t1,side='L'):
        """typing '…' shown at the NEXT block's slot from t0 to t1 (call right before that block)"""
        n=f'TYPING_{len(s.names)+1:02d}'; L=(side=='L')
        s.op('layer.create_shape',name=n)
        for i in range(3):
            s.op('shape.add_group',layer=n,name=f'dot{i}'); s.op('shape.add_ellipse',layer=n,groupIndex=1+i,size=[16,16]); s.op('shape.add_fill',layer=n,groupIndex=1+i,color=[120/255,128/255,140/255,1])
            s.op('expression.set',layer=n,property=['Contents',f'dot{i}','Transform','Position'],expression=f'[48+{i}*32, 42-Math.max(0,Math.sin((time*2.2-{i}*0.18)*Math.PI*2))*8]')
        s.op('shape.add_group',layer=n,name='bubble')
        s.op('shape.add_rect',layer=n,groupIndex=4,size=[160,84],position=[80,42],roundness=42); s.op('shape.add_fill',layer=n,groupIndex=4,color=WHITE if L else YEL)
        s.op('property.set',layer=n,property=['Transform','Anchor Point'],value=[0 if L else 160,0])
        s.op('effect.add',layer=n,matchName='ADBE Slider Control',name='top'); s.op('effect.add',layer=n,matchName='ADBE Slider Control',name='h')
        prev=json.dumps(s.names)
        s.op('expression.set',layer=n,property=['Effects','top','Slider'],expression=f'var p={prev}; var t={TOP0}; for(var i=0;i<p.length;i++){{var l=thisComp.layer(p[i]); t+=l.effect("h")("Slider")+{GAP};}} t')
        s.op('effect.set_property',layer=n,effectIndex=2,property=['Slider'],value=84)
        s.op('layer.set_parent',layer=n,parentLayer='FEED',jump=True)
        s.op('expression.set',layer=n,property=['Transform','Position'],expression=(f'[150, effect("top")("Slider")]' if L else '[1040, effect("top")("Slider")]'))
        s.timing(n,t0,t1); s.popscale(n)
        s.scroll.append(n)
    def finish(s,ui_item):
        s.chrome(ui_item)
        # typing layers also drive scroll
        return s.ops

def sfx(g,item,t,name,vol=None):
    g.op('layer.create_footage',sourceItemId=item,name=name)
    g.op('layer.set_timing',layer=name,startTime=t)
    if vol is not None: g.op('property.set',layer=name,property=['Audio','Audio Levels'],value=[vol,vol])
def chunk(ops,prefix,lim=12500):
    ch=[];cur=[]
    for o in ops:
        cur.append(o)
        if len(json.dumps(cur,ensure_ascii=False).encode())>lim: ch.append(cur[:-1]); cur=[o]
    ch.append(cur)
    for i,x in enumerate(ch): json.dump(x,open(f'{prefix}_c{i}.json','w'),ensure_ascii=False,separators=(',',':'))
    return [len(x) for x in ch]
def dump(ops,path): json.dump(ops,open(path,'w'),ensure_ascii=False)
