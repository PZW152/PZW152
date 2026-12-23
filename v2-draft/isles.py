"""Six letter-shaped islands: P Z W 1 5 2, drawn from centre lines."""
import numpy as np
from scipy import ndimage as ndi
from world import SEA, noise2
def arc(cx,cy,rx,ry,a0,a1,n=40):
    t=np.radians(np.linspace(a0,a1,n)); return [(cx+rx*np.cos(q),cy+ry*np.sin(q)) for q in t]
# unit glyphs: x in 0..w, y 0 (top) .. 1 (bottom); w relative to cap height
GL={'P':(.56,[[(0,1),(0,0),(.26,0)]+arc(.26,.29,.30,.29,-90,90)+[(0,.58)]]),
    'Z':(.60,[[(0,0),(.60,0),(0,1),(.60,1)]]),
    'W':(.98,[[(0,0),(.235,1),(.49,.20),(.745,1),(.98,0)]]),
    '1':(.46,[[(.0,.20),(.25,0),(.25,1)],[(0,1),(.48,1)]]),
    '5':(.56,[[(.52,0),(.06,0),(.03,.44)]+arc(.24,.68,.32,.32,-128,128)+[(0.0,.93)]]),
    '2':(.56,[arc(.27,.29,.29,.29,-168,18)+[(.50,.47),(0,1),(.58,1)]])}
def dist_poly(pts,X,Y):
    d=np.full(X.shape,1e9,np.float32)
    for (x0,y0),(x1,y1) in zip(pts[:-1],pts[1:]):
        vx,vy=x1-x0,y1-y0; L=vx*vx+vy*vy
        t=np.clip(((X-x0)*vx+(Y-y0)*vy)/max(L,1e-9),0,1)
        d=np.minimum(d,np.hypot(X-x0-t*vx,Y-y0-t*vy))
    return d
def layout(text,cap,capx,gap,ox,oz):
    """cap: letter height in blocks (north-south), capx: width scale; ox,oz: top-left of centre lines"""
    out=[];x=ox
    for ch in text:
        w,st=GL[ch]; out.append((ch,[[(x+px*capx,oz+py*cap) for px,py in s] for s in st],x,x+w*capx)); x+=w*capx+gap
    return out,x-gap
def oak(rng,kind):
    """leaf/log voxels relative to the trunk foot, after the shape of small trees"""
    h=int(rng.integers(4,7)); logs=[(0,0,i) for i in range(h)]; leaves=[]
    for y in range(h-3,h+1):
        r=2 if y<h-1 else 1
        for dx in range(-r,r+1):
            for dz in range(-r,r+1):
                if abs(dx)==r and abs(dz)==r and (rng.random()<.55 or y==h): continue
                leaves.append((dx,dz,y))
    return logs,leaves
def build(V,M,B,text='PZW152',cap=74,capx=66,gap=22,ox=60,oz=170,r=8.5,seed=152,lamp_step=8.5,trees=True,path=True,clear=3.6,pw=1.15,birch_p=.36,skip=.24):
    rng=np.random.default_rng(seed); nx,nz,ny=V.shape
    X,Z=np.meshgrid(np.arange(nx)+.5,np.arange(nz)+.5,indexing='ij'); X=X.astype(np.float32);Z=Z.astype(np.float32)
    letters,xe=layout(text,cap,capx,gap,ox,oz)
    D=np.full((nx,nz),1e9,np.float32); W=np.zeros((nx,nz),int)-1
    for i,(ch,sts,_,_) in enumerate(letters):
        d=np.minimum.reduce([dist_poly(s,X,Z) for s in sts]); W=np.where(d<D,i,W); D=np.minimum(D,d)
    wob=noise2((nx,nz),9,rng,2)*1.15
    inn=r+wob-D                       # >0 inside, blocks from the shore
    solid=~np.isin(V,[0,8,9,31,37,38,175,83,78,106,111,18,161,17,162])
    floor=np.where(solid.any(2),ny-1-np.argmax(solid[:,:,::-1],2),0)
    foot=noise2((nx,nz),7,rng,2)
    hill=noise2((nx,nz),24,rng,2)
    # shape: shallow shelf outside, beach, then a low plateau
    out=np.clip(-inn,0,None); shelf=62-1.1-out*.36-np.clip(out-7,0,None)*.75+foot*.5
    land=np.where(inn>0,62+np.where(inn>2.2,1,0)+np.where(inn>3.6,1,0)+np.where((inn>5.0)&(hill>.15),1,0)+np.where((inn>6.4)&(hill>.75),1,0),shelf)
    newf=np.where(inn>0,land,np.minimum(np.maximum(floor,shelf),np.where(floor>=SEA,floor,SEA-1))).round().astype(int)
    touch=(out<34)&(newf>floor)|(inn>0)
    ys=np.arange(ny)
    for x,z in np.argwhere(touch):
        f=newf[x,z]; f0=floor[x,z]
        V[x,z,min(f0,f):]=0; M[x,z,min(f0,f):]=0
        lo=min(f0,f)
        V[x,z,lo:f+1]=12 if (inn[x,z]<3.0) else 3
        if inn[x,z]>=3.0: V[x,z,f]=2; V[x,z,f-1:f]=3
        elif inn[x,z]<=0 and foot[x,z]>.9: V[x,z,f]=13
        if f<SEA: V[x,z,f+1:SEA+1]=9
        B[x,z]=4 if inn[x,z]>0 else B[x,z]
    gy=newf
    # paths and lamps follow the centre lines
    lamps=[]; keep=np.zeros((nx,nz),bool)
    pth=(D<pw)&(inn>3)
    if path:
        for x,z in np.argwhere(pth): V[x,z,gy[x,z]]=208
    for i,(ch,sts,_,_) in enumerate(letters):
        for s in sts:
            p=np.array(s); seg=np.hypot(*np.diff(p,axis=0).T); cum=np.r_[0,seg.cumsum()]; n=max(2,int(round(cum[-1]/lamp_step))+1)
            for t in np.linspace(0,cum[-1],n):
                x=np.interp(t,cum,p[:,0]); z=np.interp(t,cum,p[:,1]); xi,zi=int(x),int(z)
                if all((xi-a)**2+(zi-b)**2>22 for a,b,_,_ in lamps): lamps.append((xi,zi,int(gy[xi,zi]),i))
    for a,b,_,_ in lamps: keep|=(X-a-.5)**2+(Z-b-.5)**2<2.3**2
    ntree=0
    if trees:
        cand=np.argwhere((inn>3.2)&(D>clear)&~keep); rng.shuffle(cand); pts=[]
        for x,z in cand:
            if all((x-a)**2+(z-b)**2>=rng.uniform(9,22) for a,b in pts): pts.append((x,z))
        for x,z in pts:
            if rng.random()<skip: continue
            k=rng.random(); logs,leaves=oak(rng,k); g=gy[x,z]; ntree+=1
            birch=k<birch_p
            for dx,dz,dy in leaves:
                q=(x+dx,z+dz,g+1+dy)
                if 0<=q[0]<nx and 0<=q[1]<nz and V[q]==0: V[q]=18; M[q]=2 if birch else 0
            for dx,dz,dy in logs: V[x+dx,z+dz,g+1+dy]=17; M[x+dx,z+dz,g+1+dy]=2 if birch else 0
        for a,b,g,_ in lamps:   # clear leaves around lamps
            x0,x1,z0,z1=a-1,a+2,b-1,b+2; s=V[x0:x1,z0:z1,g+1:g+14]; s[np.isin(s,[17,18])]=0
    fl=np.argwhere((inn>3.2)&~pth&(rng.random((nx,nz))<.035))
    return dict(letters=letters,xend=xe,lamps=np.array(lamps),inn=inn,ground=gy,trees=ntree)
