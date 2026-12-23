"""Voxel world -> coloured quads. Data comes from MINERUST's terrain generator (seed "PZW152")."""
import numpy as np
from scipy import ndimage as ndi
SEA=62  # top water block; water surface drawn at 62.88
def load(path,W,H):
    a=np.fromfile(path,np.uint8).reshape(H,W,131328)
    f=lambda s:a[...,s:s+65536].reshape(H,W,16,16,256).transpose(1,2,0,3,4).reshape(W*16,H*16,256)
    V=f(0).copy(); M=f(65536).copy()
    B=a[...,131072:].reshape(H,W,16,16).transpose(1,3,0,2).reshape(W*16,H*16).copy()
    return V,M,B   # [x,z,y], [x,z,y], [x,z]
def hx(h): 
    c=np.array([int(h[i:i+2],16) for i in (0,2,4)])/255.
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
AIR=(0,31,32,37,38,39,40,6,106,175,83,59,141,142,50,51,55,63,64,68,69,70,71,72,77,65,66,27,28,30,85,101,102,107,111,78,104,105,115,127,131,132,143)
WATER=(8,9); LAVA=(10,11); LEAF=(18,161)
GRASS={0:'82b05a',1:'93bd5c',2:'c8bd6a',3:'8fae83',4:'6fa24a',5:'6f9c78',6:'71804a',7:'82b05a',11:'9db8a8',12:'a5bca9',13:'a5bca9',16:'93bd5c',18:'6fa24a',19:'6f9c78',20:'8fae83',21:'58a83a',22:'58a83a',23:'67b044',24:'82b05a',25:'8fae83',26:'9db8a8',27:'88b45c',28:'88b45c',29:'5f8f43',30:'9db8a8',31:'9db8a8',32:'7f9a5e',33:'7f9a5e',34:'86a67c',35:'bfb365',36:'bfb365',129:'9cc45a',131:'8fae83',132:'7bb552',133:'6f9c78',134:'71804a',155:'88b45c',156:'88b45c',157:'5f8f43',160:'7f9a5e',162:'86a67c',163:'bfb365'}
BASE={1:'918f8b',2:'6fa24a',3:'8f6a4a',4:'7f7e7b',5:'b48d58',7:'3d3c40',12:'ead9ab',13:'9d958e',14:'f2cf45',15:'d9ab8c',16:'3a3a3d',17:'6f5536',20:'cfe3e8',21:'3560d0',22:'2f58c0',24:'dcc894',35:'e8e8e8',41:'f5cf3e',42:'dedede',43:'9a9a97',44:'9a9a97',45:'9a5a4a',47:'a07a48',48:'6d7a62',49:'241c36',52:'2a3a48',53:'b48d58',54:'9a6b2e',56:'62e6de',58:'a0713c',60:'6e4c30',61:'7f7e7b',67:'7f7e7b',73:'dc3a30',79:'b2d6ee',80:'f6f9fc',81:'5f8f3a',82:'a9adb9',86:'e08a26',89:'ffd98a',97:'918f8b',98:'878683',99:'9b7456',100:'c43d34',103:'7fae3a',109:'878683',110:'8d7a86',129:'35d374',134:'6a4d2c',139:'7f7e7b',159:'c98f66',162:'4a3521',172:'a2614a',174:'94bdea'}
LEAFC={(18,0):'4c8a36',(18,1):'3f6f50',(18,2):'87ab4e',(18,3):'3f9a2e',(161,0):'8a9a45',(161,1):'3b6b2c'}
LOGC={(17,0):'6f5536',(17,1):'49331f',(17,2):'d9d6ca',(17,3):'6a5226',(162,0):'8a7f72',(162,1):'3f2d1c'}
def lut_member(ids): 
    t=np.zeros(256,bool); t[list(ids)]=True; return t
def colours(V,M,B,seed=152):
    """linear RGB per solid block, plus grass/snow top flags"""
    lut=np.zeros((256,3),np.float32); lut[:]=hx('9a7f66')
    for k,v in BASE.items(): lut[k]=hx(v)
    return lut
def noise2(shape,scale,rng,octs=3):
    out=np.zeros(shape,np.float32); amp=1.;tot=0
    for o in range(octs):
        n=(int(shape[0]/scale)+3,int(shape[1]/scale)+3); g=rng.normal(0,1,n)
        z=ndi.zoom(g,(shape[0]/(n[0]-2),shape[1]/(n[1]-2)),order=3)[:shape[0],:shape[1]]
        out+=amp*z; tot+=amp; amp*=.5; scale/=2
    return out/tot
def quads(V,M,B,caves=True,ymin=0,seed=152,wall_front=True):
    """returns dict name -> (verts[n,4,3], colour[n,3]); Blender axes: X=x, Y=-z, Z=y"""
    rng=np.random.default_rng(seed); nx,nz,ny=V.shape
    isair=lut_member(AIR); iswat=lut_member(WATER); islava=lut_member(LAVA); isleaf=lut_member(LEAF)
    V=V.copy(); 
    air=isair[V]; wat=iswat[V]; lava=islava[V]; leaf=isleaf[V]; solid=~(air|wat|lava)
    solid[:,:,:ymin]=False
    # snow cover: the block under a snow layer gets a white top
    snow=np.zeros_like(solid); snow[:,:,:-1]=(V[:,:,1:]==78)
    # only keep cavities connected with the outside (sky or the cut faces)
    P=np.ones((nx+2,nz+2,ny+2),bool); P[1:-1,1:-1,1:-1]=~solid; P[:,:,0]=False
    if ymin: P[:,:,:ymin+1]=False
    lab,n=ndi.label(P); keep=lab==lab[0,0,-1]; del lab
    open_=keep; 
    lut=colours(V,M,B)
    grassmap=np.zeros((256,3),np.float32); grassmap[:]=hx('82b05a')
    for k,v in GRASS.items(): grassmap[k]=hx(v)
    low=noise2((nx,nz),46,rng); low2=noise2((nx,nz),13,rng,2)
    out={}
    dirs=[(0,0,1),(0,0,-1),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)]  # x,z,y
    S={'solid':[],'leaf':[],'lava':[]}
    corners={(0,0,1):[(0,0,1),(0,1,1),(1,1,1),(1,0,1)],(0,0,-1):[(0,0,0),(1,0,0),(1,1,0),(0,1,0)],
             (1,0,0):[(1,0,0),(1,0,1),(1,1,1),(1,1,0)],(-1,0,0):[(0,0,0),(0,1,0),(0,1,1),(0,0,1)],
             (0,1,0):[(0,1,0),(1,1,0),(1,1,1),(0,1,1)],(0,-1,0):[(0,0,0),(0,0,1),(1,0,1),(1,0,0)]}
    jit=rng.normal(0,1,(nx,nz,ny)).astype(np.float32)
    for d in dirs:
        nb=open_[1+d[0]:nx+1+d[0],1+d[1]:nz+1+d[1],1+d[2]:ny+1+d[2]]
        for name,mk in (('solid',solid&~leaf),('leaf',leaf),('lava',lava)):
            if name=='lava':
                nbs=np.zeros_like(solid)
                q=np.pad(solid|lava,((1,1),(1,1),(1,1)))[1+d[0]:nx+1+d[0],1+d[1]:nz+1+d[1],1+d[2]:ny+1+d[2]]
                m=mk&nb&~q; m[:,:,:ymin]=False
            else: m=mk&nb
            if name=='leaf':   # inner faces between leaves are never exposed
                pass
            ix=np.argwhere(m)
            if not len(ix): continue
            x,z,y=ix.T; ids=V[x,z,y]; me=M[x,z,y]
            c=lut[ids].copy()
            g=ids==2
            if g.any():
                gc=grassmap[B[x[g],z[g]]]
                gc=gc*(1+.10*low[x[g],z[g]]+.05*low2[x[g],z[g]])[:,None]
                gc[:,0]*=1+.10*low2[x[g],z[g]]
                if d==(0,0,1): c[g]=gc
                elif d[2]==0: c[g]=gc*.55+hx('8f6a4a')*.35
                else: c[g]=hx('8f6a4a')
            for (i,mm),col in LEAFC.items():
                s=(ids==i)&((me&3)==mm)
                if s.any(): c[s]=hx(col)
            for (i,mm),col in LOGC.items():
                s=(ids==i)&((me&3)==mm)
                if s.any(): c[s]=hx(col)
            sn=snow[x,z,y]
            if d==(0,0,1): c[sn]=hx('f3f7fb')
            elif d[2]==0: c[sn]=c[sn]*.55+hx('f3f7fb')*.45
            j=jit[x,z,y]; amp=np.where(isleaf[ids],.10,np.where(np.isin(ids,[1,3,13,7]),.055,.03))
            c=c*(1+amp*j)[:,None]
            # painted sea floor: colour by depth, so shallows turn turquoise
            top=np.zeros((nx,nz),bool)
            vs=np.stack([np.stack([x+o[0],-(z+o[1]).astype(np.float32),y+o[2]],-1) for o in corners[d]],1).astype(np.float32)
            S[name].append((vs,np.clip(c,0,1).astype(np.float32),np.stack([x,z,y],-1),d))
    for k,v in S.items():
        if v: out[k]=(np.concatenate([a[0] for a in v]),np.concatenate([a[1] for a in v]),np.concatenate([a[2] for a in v]),np.concatenate([np.tile(a[3],(len(a[0]),1)) for a in v]))
    # water: top faces under air and side faces on the cut
    wt=[];wc=[]
    m=wat.copy(); m[:,:,:-1]&=~wat[:,:,1:]&~solid[:,:,1:]
    m&=open_[1:-1,1:-1,1:-1]
    out['water_top']=np.argwhere(m); out['wat']=wat
    return out,solid
