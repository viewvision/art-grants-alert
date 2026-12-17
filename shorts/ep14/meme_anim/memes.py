import sys, os
from fx import *
SHEET='/tmp/claude-0/-home-user-art-grants-alert/27368d57-c81f-564a-93e3-2f7181252701/scratchpad/'
def sheet(name,bg):
    c=Image.new('RGB',(4*420,2*420))
    for i,b in enumerate(bg[:8]): c.paste(b,((i%4)*420,(i//4)*420))
    c.save(SHEET+f'fx_{name}.png')

def aha():
    im=load('jm_arch_aha_f'); a=arr(im)
    aura=(a[...,0]>235)&(a[...,1]>140)&(a[...,1]<205)&(a[...,2]<160)&(a[...,3]>200)
    AUR=sprite(im,with_rim(im,aura))
    dark=a[...,:3].sum(2)<250
    bc=(512,120); dist=np.hypot(xx-bc[0],yy-bc[1])
    rays=dark&(dist>78)&(dist<190)&(yy<260)&(xx>380)&(xx<650)
    gray=(a[...,:3].max(2)-a[...,:3].min(2)<30)&(a[...,:3].sum(2)>200)&(a[...,:3].sum(2)<640)&(a[...,3]>100)
    side=gray&(box((30,320,120,480))|box((550,240,620,400)))
    side=ndimage.binary_dilation(side,iterations=2)&(a[...,3]>60)&~(a[...,:3].min(2)>235)
    base,RAY=remove(im,rays); base,SIDE=remove(base,side)
    base,AUR=peel_bg(base,aura)
    glow=Image.new('RGBA',(S,S)); g=ImageDraw.Draw(glow)
    for r,al in [(95,60),(75,90)]: g.ellipse((bc[0]-r,bc[1]-r-10,bc[0]+r,bc[1]+r-10),fill=(255,240,120,al))
    fr=[]
    for k in range(8):
        on=k%2==0
        b=base
        for (cx,cy) in [(262,293),(350,288)]: b=disc(b,cx,cy,27,s=1.18 if on else 1.0)
        L=[wave(T(AUR,s=1+0.025*(k%3),c=(512,1000)),k*1.3,4), b]
        if on: L.insert(1,glow)
        L.append(T(RAY,s=1.14 if on else 1.0,c=bc))
        if k%4<2: L.append(SIDE)
        fr.append(stack(L))
    sheet('aha',save('aha',fr))

def fire():
    im=load('jm_arch_fire'); a=arr(im)
    flame=(a[...,0]>200)&(a[...,1]<170)&(a[...,2]<90)&(a[...,3]>200)
    yel=(a[...,0]>215)&(a[...,1]>175)&(a[...,2]<70)
    body=ndimage.binary_opening(yel,iterations=4)
    lab,n=ndimage.label(body); sz=ndimage.sum(body,lab,range(1,n+1)); body=lab==1+int(np.argmax(sz))
    near=ndimage.binary_dilation(body,iterations=14)
    dark=(a[...,:3].sum(2)<220)&(a[...,3]>150)
    lines=dark&~near
    lab,n=ndimage.label(lines); sz=ndimage.sum(lines,lab,range(1,n+1)); lines=np.isin(lab,[i+1 for i,v in enumerate(sz) if v>150])
    lines=ndimage.binary_dilation(lines,iterations=1)&(a[...,:3].sum(2)<500)
    base,LN=remove(im,lines,10); base=strip_rim(base); FL=sprite(im,flame&~white(a))
    fr=[]
    for k in range(8):
        b=base
        for (cx,cy) in [(270,268),(345,268)]: b=disc(b,cx,cy,22,s=[1.0,1.15,1.05,1.2][k%4])
        L=[T(FL,s=1+0.02*(k%2),sy=1+[0.0,0.05,0.02,0.06][k%4],c=(512,960)), wave(b,k*1.3,amp=0) if False else b]
        L.append(T(LN,s=1.035 if k%2 else 1.0,c=(512,560)))
        fr.append(strip_rim(stack(L)))
    # flame flicker drawn behind: alpha composite flame grown under base
    sheet('fire',save('fire',fr))

def sweat():
    im=load('jm_arch_sweat_f'); a=arr(im)
    aura=(a[...,2]>215)&(a[...,0]<215)&(a[...,1]>190)&(a[...,3]>200)
    drops=[]; dm=np.zeros((S,S),bool)
    for b in [(40,370,128,440),(138,452,204,540),(172,278,222,362),(352,468,412,562),(518,512,578,594)]:
        bx=box(b); dk=(a[...,:3].sum(2)<250)&bx
        f=ndimage.binary_fill_holes(ndimage.binary_closing(dk,iterations=2))&bx
        f=ndimage.binary_dilation(f,iterations=2)&bx
        drops.append(sprite(im,with_rim(im,f,6))); dm|=with_rim(im,f,6)
    yel=(a[...,0]>215)&(a[...,1]>175)&(a[...,2]<70)
    near=ndimage.binary_dilation(ndimage.binary_opening(yel,iterations=4),iterations=12)
    lines=(a[...,:3].sum(2)<220)&(a[...,3]>150)&~near&~ndimage.binary_dilation(dm,iterations=8)
    lab,n=ndimage.label(lines); sz=ndimage.sum(lines,lab,range(1,n+1)); lines=np.isin(lab,[i+1 for i,v in enumerate(sz) if v>150])
    lines=ndimage.binary_dilation(lines,iterations=1)&(a[...,:3].sum(2)<500)
    base,LN=remove(im,lines,10); base=inpaint(base,dm); AU=sprite(im,with_rim(im,aura))
    fr=[]
    for k in range(8):
        b=base
        for (cx,cy) in [(258,250),(392,256)]: b=disc(b,cx,cy,22,dy=[0,4,8,4][k%4])
        L=[T(AU,s=1+0.025*(k%2),c=(512,1000)), b]
        for j,d in enumerate(drops):
            st=(k+j*2)%4; L.append(T(d,dy=st*12))
        if k%2==0: L.append(LN)
        else: L.append(T(LN,s=1.04,c=(512,512)))
        fr.append(stack(L))
    sheet('sweat',save('sweat',fr))

def clap():
    im=load('jm_client_clap'); a=arr(im); lab,n,main=components(im)
    base=sprite(im,lab==main); decos=[]
    for k in range(1,n+1):
        if k==main: continue
        m=lab==k; ys,xs=np.where(m)
        if len(xs)<40: continue
        col=a[m][:,:3].mean(0); kind='heart' if col[0]>col[1]+40 else ('spark' if col[1]>150 and col[2]<150 else 'line')
        decos.append((sprite(im,m),(xs.mean(),ys.mean()),kind))
    fr=[]
    for k in range(8):
        L=[base]
        for j,(sp,c,kind) in enumerate(decos):
            ph=(k+j)%4
            if kind=='heart': L.append(T(sp,dy=-[0,6,12,6][ph],s=[1,1.08,1.12,1.04][ph],c=c))
            elif kind=='spark': L.append(T(sp,s=[0.6,1.0,1.3,1.0][ph],c=c))
            else:
                if (k+j)%2==0: L.append(sp)
        fr.append(stack(L))
    sheet('clap',save('clap',fr))

def run():
    im=load('jm_client_run'); a=arr(im); lab,n,main=components(im)
    base=sprite(im,lab==main); decos=[]
    for k in range(1,n+1):
        if k==main: continue
        m=lab==k; ys,xs=np.where(m)
        if len(xs)<40: continue
        col=a[m][:,:3].mean(0); kind='dust' if col.mean()>150 else 'line'
        decos.append((sprite(im,m),(xs.mean(),ys.mean()),kind))
    fr=[]
    for k in range(8):
        L=[]
        for j,(sp,c,kind) in enumerate(decos):
            ph=(k+j)%4
            if kind=='dust': L.append(T(sp,dx=[0,10,20,30][ph],s=[0.8,1.0,1.15,1.25][ph],c=c))
            else: L.append(T(sp,dx=[0,14][k%2]))
        L.append(base)
        fr.append(stack(L))
    sheet('run',save('run',fr))

def shy():
    im=load('jj_client_shy_cat'); a=arr(im)
    hearts=[]; hm=np.zeros((S,S),bool)
    for b in [(100,160,150,210),(452,205,510,265),(500,150,545,195),(100,280,150,330)]:
        bx=box(b); col=(a[...,0]>200)&(a[...,1]<170)&bx; dk=(a[...,:3].sum(2)<250)&bx
        f=ndimage.binary_fill_holes(ndimage.binary_closing(col|dk,iterations=2))&bx
        f=ndimage.binary_dilation(f,iterations=2)&bx
        ys,xs=np.where(f); hearts.append((sprite(im,f),(xs.mean(),ys.mean()))); hm|=f
    tl=np.zeros((S,S),bool)
    for b in [(478,330,525,385),(570,362,612,405)]:
        bx=box(b); tl|=(a[...,:3].sum(2)<300)&bx
    tl=ndimage.binary_dilation(tl,iterations=1)&(a[...,:3].sum(2)<550)
    base=inpaint(im,hm|tl); TL=sprite(im,tl)
    fr=[]
    for k in range(8):
        L=[base]
        for j,(sp,c) in enumerate(hearts):
            ph=(k+j)%4; L.append(T(sp,dy=-[0,8,14,8][ph],s=[1,1.1,1.16,1.06][ph],c=c))
        if k%2==0: L.append(TL)
        else: L.append(T(TL,dx=6,dy=-4))
        fr.append(stack(L))
    sheet('shy',save('shy',fr))

SEP=os.path.join(D,'..','gen','sep')
def aha2():
    im=load('jm_arch_aha_f'); a=arr(im)
    auraC=(a[...,0]>235)&(a[...,1]>140)&(a[...,1]<205)&(a[...,2]<160)&(a[...,3]>200)
    col=(252,188,108)
    AUR=solid(f'{SEP}/aha_aura.png',col)
    CH=cut_white(f'{SEP}/aha_char.png')
    chm=np.array(CH)[...,3]>0
    bx=box((255,0,395,150))
    dark=(a[...,:3].sum(2)<300)&bx
    hull=ndimage.binary_fill_holes(ndimage.binary_closing(dark&box((285,20,360,145)),iterations=3))
    bulb=(hull|dark)&~auraC&(a[...,3]>100)&~chm
    bulb=ndimage.binary_dilation(bulb,iterations=1)&(a[...,3]>100)&~auraC&(~white(a)|hull)
    BULB=sprite(im,hull&(a[...,3]>100)); RAY=sprite(im,bulb&~hull)
    gray=(a[...,:3].max(2)-a[...,:3].min(2)<30)&(a[...,:3].sum(2)>150)&(a[...,:3].sum(2)<650)&(a[...,3]>100)
    side=gray&(box((25,320,125,485))|box((545,235,625,405)))&~chm
    SIDE=sprite(im,side)
    bc=(512,120)
    glow=Image.new('RGBA',(S,S)); g=ImageDraw.Draw(glow)
    for r,al in [(100,70),(80,110)]: g.ellipse((bc[0]-r,bc[1]-r-8,bc[0]+r,bc[1]+r-8),fill=(255,244,150,al))
    fr=[]
    for k in range(8):
        on=k%2==0
        c=CH
        for (cx,cy) in [(262,293),(350,288)]: c=disc(c,cx,cy,27,s=1.18 if on else 1.0)
        L=[wave(T(AUR,s=1+0.02*(k%3),c=(512,1000)),k*1.3,4)]
        if k%4<2: L.append(SIDE)
        else: L.append(T(SIDE,s=1.04,c=(512,560)))
        L.append(c)
        if on: L.append(glow)
        L+= [T(RAY,s=1.15 if on else 1.0,c=bc), BULB]
        fr.append(outline(stack(L)))
    sheet('aha',save('aha',fr))

def sweat2():
    im=load('jm_arch_sweat_f'); a=arr(im)
    auraC=(a[...,2]>215)&(a[...,0]<215)&(a[...,1]>190)&(a[...,3]>200)
    col=(177,224,243)
    AU=solid(f'{SEP}/sweat_aura.png',col)
    CH=cut_white(f'{SEP}/sweat_char.png'); chm=np.array(CH)[...,3]>0
    drops=[]; dm=np.zeros((S,S),bool)
    for b in [(40,370,128,440),(138,452,204,540),(172,278,222,362),(352,468,412,562),(518,512,578,594)]:
        bx=box(b); dk=(a[...,:3].sum(2)<250)&bx
        f=ndimage.binary_fill_holes(ndimage.binary_closing(dk,iterations=2))&bx
        drops.append(sprite(im,f)); dm|=f
    near=ndimage.binary_dilation(chm,iterations=6)
    lines=(a[...,:3].sum(2)<220)&(a[...,3]>150)&~near&~ndimage.binary_dilation(dm,iterations=8)
    lab,n=ndimage.label(lines); sz=ndimage.sum(lines,lab,range(1,n+1)); lines=np.isin(lab,[i+1 for i,v in enumerate(sz) if v>150])
    LN=sprite(im,ndimage.binary_dilation(lines,iterations=1)&(a[...,:3].sum(2)<450))
    fr=[]
    for k in range(8):
        c=CH
        for (cx,cy) in [(258,250),(392,256)]: c=disc(c,cx,cy,22,dy=[0,4,8,4][k%4])
        L=[wave(T(AU,s=1+0.02*(k%2),c=(512,1000)),k*1.3,4)]
        L.append(LN if k%2==0 else T(LN,s=1.04,c=(512,512)))
        L.append(c)
        for j,d in enumerate(drops):
            st=(k+j*2)%4; L.append(T(d,dy=st*12))
        fr.append(outline(stack(L)))
    sheet('sweat',save('sweat',fr))

for n in sys.argv[1:]: globals()[n](); print(n)
