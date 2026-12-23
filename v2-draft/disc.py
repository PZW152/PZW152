"""top view of the 3,725 chunks around the islands (view distance 32 + 2 buffer)"""
import numpy as np, world as w, isles, time
t=time.time(); CX,CZ=256,-173; W=69; Y0,Y1=30,150
a=np.memmap('vol/disc.bin',np.uint8,'r').reshape(W,W,131328)
V=np.zeros((W*16,W*16,Y1),np.uint8); M=np.zeros_like(V); B=np.zeros((W*16,W*16),np.uint8)
for j in range(W):
    for i in range(W):
        b=np.asarray(a[j,i]); V[i*16:i*16+16,j*16:j*16+16]=b[:65536].reshape(16,16,256)[:,:,:Y1]; M[i*16:i*16+16,j*16:j*16+16]=b[65536:131072].reshape(16,16,256)[:,:,:Y1]; B[i*16:i*16+16,j*16:j*16+16]=b[131072:].reshape(16,16).T
# put the six islands at the same world position as in the header (volume s10 origin 239,-188; crop 40,44; ox 60, oz 172)
x0=239*16+40-222*16; z0=-188*16+44+207*16
sub=slice(x0,x0+496),slice(z0,z0+283); info=isles.build(V[sub],M[sub],B[sub],ox=60.,oz=172.,r=9.2)
cx=(CX-222)*16+8-x0; cz=(CZ+207)*16+8-z0; print('player chunk centre in header coords',cx,cz,'letters x',info['letters'][0][2],info['xend'])
np.savez('vol/discV.npz',V=V[:,:,Y0:],M=M[:,:,Y0:],B=B,lamps=info['lamps']); print('volume',V.shape,round(time.time()-t,1))
import common; sv=common.pack(V[:,:,Y0:],M[:,:,Y0:],B,yoff=Y0,ymin=1)
L=info['lamps'].copy(); L[:,0]+=x0; L[:,1]+=z0; sv['lamps']=L; np.savez('disc.npz',**sv); print({k:len(v) for k,v in sv.items()},round(time.time()-t,1),'s')
