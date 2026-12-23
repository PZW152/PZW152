"""cast.py out cx cz radius [seed]: crust of the surface + every cave below it, cast as a solid. Coordinates are world blocks."""
import sys, numpy as np, time
import world as w
from scipy import ndimage as ndi
out,cx,cz,R=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); X0,Z0,CW,CH=236*16,-202*16,54,46
t=time.time(); src='vol/big.bin'; DOME=float(sys.argv[5]) if len(sys.argv)>5 else .6
a=np.memmap(src,np.uint8,'r').reshape(CH,CW,131328)
gx0,gz0=(cx-R-4-X0),(cz-R-4-Z0); n=2*R+8
c0,c1,r0,r1=gx0//16,(gx0+n)//16+1,gz0//16,(gz0+n)//16+1
s=a[r0:r1,c0:c1]; h,wd=s.shape[:2]
f=lambda o:np.array(s[...,o:o+65536]).reshape(h,wd,16,16,256).transpose(1,2,0,3,4).reshape(wd*16,h*16,256)
V,M=f(0),f(65536); B=np.array(s[...,131072:]).reshape(h,wd,16,16).transpose(1,3,0,2).reshape(wd*16,h*16)
ox,oz=gx0-c0*16,gz0-r0*16; V,M,B=[q[ox:ox+n,oz:oz+n].copy() for q in (V,M,B)]
nx,nz,ny=V.shape; rng=np.random.default_rng(3)
X,Z=np.meshgrid(np.arange(nx)-nx/2+.5,np.arange(nz)-nz/2+.5,indexing='ij'); ang=np.arctan2(Z,X); rad=np.hypot(X,Z)
edge=R*(1-.05+.05*np.sin(3*ang+1.1)+.035*np.sin(5*ang+.4)+.02*np.sin(9*ang)); ins=rad<edge
soft=np.isin(V,list(w.AIR)+[18,161,17,162]); wat=np.isin(V,[8,9]); hard=~soft&~wat&~np.isin(V,[10,11,99,100])
top=ny-1-np.argmax(hard[:,:,::-1],2); y=np.arange(ny)[None,None]
# crust: a few blocks of ground, thinner towards the rim; keep trees and water above it
yb=np.minimum(58-9*(1-np.clip(rad/edge,0,1)**2.2)*DOME+2.2*w.noise2((nx,nz),11,rng,2),top-2.2); yb=np.round(yb).astype(int); crust=(y>yb[...,None])&ins[...,None]
airy=np.isin(V,list(w.AIR)+[10,11]); cave=airy&(y<=yb[...,None])&ins[...,None]
lab,k=ndi.label(cave,np.ones((3,3,3))); sz=np.bincount(lab.ravel()); sz[0]=0; keep=sz>=60; cave&=keep[lab]
wood=np.isin(V,[5,85])&(y<=yb[...,None])&ins[...,None]&ndi.binary_dilation(cave,iterations=1); cast=cave|wood
print('caves',int(cave.sum()),'pieces',int(keep.sum()),'wood',int(wood.sum()),'lava',int((np.isin(V,[10,11])&cave).sum()),'surface y',int(top[ins].min()),int(top[ins].max()))
np.savez_compressed(out+'.vox.npz',V=V,M=M,B=B,crust=crust,cast=cast,ins=ins)
# surface part through the usual mesher
Vs=np.where(crust,V,0).astype(np.uint8); Vs[np.isin(Vs,[10,11])&(y<50)]=0
Q,_=w.quads(Vs,M,B); watm=Q.pop('wat'); sv={}
deep,mid,shal=w.hx('1f6fb0'),w.hx('35a6cf'),w.hx('6fdcd8')
for kk in ('solid','leaf','lava'):
    if kk not in Q: continue
    v,c,cell,d=Q[kk]
    if kk=='solid':
        q=cell+d; ok=((q>=0)&(q<np.array([nx,nz,ny]))).all(1); uw=np.zeros(len(c),bool); uw[ok]=watm[q[ok,0],q[ok,1],q[ok,2]]
        dep=np.clip(62.9-(cell[uw,2]+.5+.5*d[uw,2]),0,None)[:,None]; k0=np.exp(-dep/2.6)*.7; aa,bb=np.exp(-dep/3.2),np.exp(-dep/11)
        c[uw]=c[uw]*k0+(shal*aa+mid*(bb-aa).clip(0)+deep*(1-np.maximum(aa,bb)))*(1-k0); sv['sea_v'],sv['sea_c']=v[uw],c[uw].astype(np.float32); v,c=v[~uw],c[~uw]
    sv[kk+'_v'],sv[kk+'_c']=v,c.astype(np.float32)
wt=Q['water_top'].astype(np.float32); sh=np.array([(0,0),(0,1),(1,1),(1,0)],np.float32)
sv['wtop_v']=np.stack([np.stack([wt[:,0]+a_,-(wt[:,1]+b_),wt[:,2]+.88],-1) for a_,b_ in sh],1).astype(np.float32)
# water walls on the rim
corners={(1,0,0):[(1,0,0),(1,0,1),(1,1,1),(1,1,0)],(-1,0,0):[(0,0,0),(0,1,0),(0,1,1),(0,0,1)],(0,1,0):[(0,1,0),(1,1,0),(1,1,1),(0,1,1)],(0,-1,0):[(0,0,0),(0,0,1),(1,0,1),(1,0,0)],(0,0,1):[(0,0,1),(0,1,1),(1,1,1),(1,0,1)],(0,0,-1):[(0,0,0),(1,0,0),(1,1,0),(0,1,0)]}
pv=[];pc=[]; full=np.pad((Vs>0),1)
wc=np.pad(watm&crust,1)
for d,cs in corners.items():
    if d==(0,0,1): continue
    nb=full[1+d[0]:nx+1+d[0],1+d[1]:nz+1+d[1],1+d[2]:ny+1+d[2]]; ix=np.argwhere(watm&crust&~nb)
    if len(ix): pv.append(np.stack([np.stack([ix[:,0]+o[0],-(ix[:,1]+o[1]).astype(float),ix[:,2]+o[2]*.9],-1) for o in cs],1)); pc.append(np.tile(w.hx('3f9fd0'),(len(ix),1)))
sv['wside_v']=np.concatenate(pv).astype(np.float32) if pv else np.zeros((0,4,3),np.float32); sv['wside_c']=np.concatenate(pc).astype(np.float32) if pc else np.zeros((0,3),np.float32)
# the cast: outer skin of the hollow space, coloured by the block that forms the cave wall there
lut=w.colours(V,M,B); jit=rng.normal(0,1,V.shape).astype(np.float32); P=np.pad(cast,1); cv=[];cc=[];lv=[];lc=[]; LV=np.isin(V,[10,11])&cave
for d,cs in corners.items():
    nb=P[1+d[0]:nx+1+d[0],1+d[1]:nz+1+d[1],1+d[2]:ny+1+d[2]]; m=cast&~nb
    ix=np.argwhere(m); q=np.clip(ix+d,0,np.array([nx,nz,ny])-1); wall=V[q[:,0],q[:,1],q[:,2]]; own=V[ix[:,0],ix[:,1],ix[:,2]]
    vs=np.stack([np.stack([ix[:,0]+o[0],-(ix[:,1]+o[1]).astype(float),ix[:,2]+o[2]],-1) for o in cs],1).astype(np.float32)
    c=lut[wall].copy(); isw=np.isin(own,[5,85]); c[isw]=w.hx('b98a4e'); bad=np.isin(wall,list(w.AIR)+[8,9,10,11]); c[bad]=w.hx('918f8b')
    c*=(1+.05*jit[ix[:,0],ix[:,1],ix[:,2]])[:,None]; L=LV[ix[:,0],ix[:,1],ix[:,2]]
    cv.append(vs[~L]);cc.append(c[~L]);lv.append(vs[L]);lc.append(c[L])
sv['cast_v'],sv['cast_c']=np.concatenate(cv),np.clip(np.concatenate(cc),0,1).astype(np.float32); l=np.concatenate(lv); 
sv['lava_v']=np.concatenate([sv['lava_v'],l]) if 'lava_v' in sv else l; sv['lava_c']=np.zeros((len(sv['lava_v']),3),np.float32)
sv['dim']=np.array([nx,nz,ny,0]); np.savez(out,**sv); print({k:len(v) for k,v in sv.items() if k.endswith('_v')},round(time.time()-t,1),'s')
