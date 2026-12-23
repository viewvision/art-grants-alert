# 인사 짤: 몸 고정, 하트·반짝이가 번갈아 반짝/둥실, 인사 모션선 깜박
from fx import *
im=load('jc_client_bow'); lab,n,main=components(im)
base=sprite(im,lab==main); decos=[]
for i in range(1,n+1):
    if i==main: continue
    m=lab==i; ys,xs=np.where(m)
    if len(ys)<40: continue
    decos.append((sprite(im,m),(xs.mean(),ys.mean())))
fr=[]
for k in range(8):
    L=[base]
    for j,(sp,c) in enumerate(decos):
        ph=(k+j)%4; L.append(T(sp,dy=-[0,8,14,8][ph],s=[1,1.12,1.2,1.08][ph],c=c))
    fr.append(stack(L))
save('bow',fr)
print(n,len(decos))
