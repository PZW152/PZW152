import numpy as np, world as w
a=np.memmap('vol/big.bin',np.uint8,'r').reshape(46,54,131328); X0,Z0=236*16,-202*16
C=np.zeros((46*4,54*4),np.float32); Wd=C.copy(); T=C.copy(); L=C.copy()
air=np.zeros(256,bool); air[list(w.AIR)]=True; hardair=air.copy(); hardair[[8,9,18,161,17,162]]=True
for j in range(46):
    for i in range(54):
        b=np.array(a[j,i,:65536]).reshape(16,16,256); top=255-np.argmax(~hardair[b][:,:,::-1],2); y=np.arange(256)
        u=(air[b]&(y<np.minimum(top[...,None]-4,62))).sum(2); wo=(np.isin(b,[5,85])&(y<56)).sum(2); la=(np.isin(b,[10,11])&(y<40)).sum(2)
        for M,q in ((C,u),(Wd,wo),(T,np.maximum(top,62)),(L,la)): M[j*4:j*4+4,i*4:i*4+4]=q.reshape(4,4,4,4).mean((1,3)).T
from scipy import ndimage as ndi
R=18; yy,xx=np.mgrid[-R:R+1,-R:R+1]; K=(yy**2+xx**2<=R*R).astype(float); f=lambda q:ndi.convolve(q,K/K.sum(),mode='constant')
c,wd,l=f(C),f(Wd),f(L); tv=np.sqrt(np.maximum(f(T**2)-f(T)**2,0)); land=f((T>62.5).astype(float))
sc=c/3.0+np.minimum(wd*9,2.2)+np.minimum(tv/9,1.4)+np.minimum(l,1.0)*.8+land*.8
sc[:R]=sc[-R:]=0; sc[:,:R]=sc[:,-R:]=0; got=[]
for i in np.argsort(sc.ravel())[::-1]:
    j,k=np.unravel_index(i,sc.shape)
    if all(abs(j-a_)+abs(k-b_)>14 for a_,b_ in got): got.append((j,k)); print(f'score {sc[j,k]:.2f} cave {c[j,k]:.1f} wood {wd[j,k]:.2f} lava {l[j,k]:.2f} relief {tv[j,k]:.1f} land {land[j,k]:.2f}  world x {X0+k*4} z {Z0+j*4}')
    if len(got)>=8: break
