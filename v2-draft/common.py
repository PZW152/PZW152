import numpy as np, world as w
def pack(V,M,B,yoff=0,ymin=0,out=None,sides=False):
    """mesh a volume whose layer 0 is world height yoff; writes an npz for r3d.py"""
    w.BASE[208]='d8c08a'; Q,_=w.quads(V,M,B,ymin=ymin); wat=Q.pop('wat'); nx,nz,ny=V.shape; sv={}; up=np.array([0,0,yoff],np.float32)
    deep,mid,shal=w.hx('1c68ab'),w.hx('2a9fcb'),w.hx('63d8d2')
    for k in ('solid','leaf','lava'):
        if k not in Q: continue
        v,c,cell,d=Q[k]; v=v+up
        if k=='solid':
            n=cell+d; ok=((n>=0)&(n<np.array([nx,nz,ny]))).all(1); uw=np.zeros(len(c),bool); uw[ok]=wat[n[ok,0],n[ok,1],n[ok,2]]
            dep=np.clip(62.9-(cell[uw,2]+yoff+.5+.5*d[uw,2]),0,None)[:,None]; a,b=np.exp(-dep/3.2),np.exp(-dep/11); k0=np.exp(-dep/2.6)*.75
            c[uw]=c[uw]*k0*np.array([.86,1,.97])+(shal*a+mid*(b-a).clip(0)+deep*(1-np.maximum(a,b)))*(1-k0)
            sv['sea_v'],sv['sea_c']=v[uw],c[uw].astype(np.float32); v,c=v[~uw],c[~uw]
        sv[k+'_v'],sv[k+'_c']=v.astype(np.float32),c.astype(np.float32)
    wt=Q['water_top'].astype(np.float32); sh=np.array([(0,0),(0,1),(1,1),(1,0)],np.float32)
    sv['wtop_v']=(np.stack([np.stack([wt[:,0]+a,-(wt[:,1]+b),wt[:,2]+.88],-1) for a,b in sh],1)+up).astype(np.float32)
    sv['dim']=np.array([nx,nz,ny+yoff,yoff+ymin])
    if out: np.savez(out,**sv); print(out.split('/')[-1],{k:len(v) for k,v in sv.items() if k.endswith('_v')})
    return sv
