"""mk.py site outfile x0 x1 z0 z1 ymin ymax [isles k=v ...] -> npz of quads"""
import sys, numpy as np, time
sys.path.insert(0,'.')
import world as w, isles
t=time.time()
site,out,x0,x1,z0,z1,y0,y1=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:9])
kv=dict(a.split('=') for a in sys.argv[9:]); do=kv.pop('isles','1')!='0'
V,M,B=w.load(f'./vol/{site}.bin',int(kv.pop('cw',36)),int(kv.pop('ch',22)))
V,M,B=V[x0:x1,z0:z1,:y1].copy(),M[x0:x1,z0:z1,:y1].copy(),B[x0:x1,z0:z1].copy()
info=None
if do: info=isles.build(V,M,B,**{k:(v if k=='text' else float(v)) for k,v in kv.items()}); print('letters end',info['xend'],'lamps',len(info['lamps']),'trees',info['trees'])
w.BASE[208]='d8c08a'
Q,solid=w.quads(V,M,B,ymin=y0)
wat=Q.pop('wat'); nx,nz,ny=V.shape
sv={}
deep=w.hx('1c68ab'); mid=w.hx('2a9fcb'); shal=w.hx('63d8d2')
for k in ('solid','leaf','lava'):
    if k not in Q: continue
    v,c,cell,d=Q[k]
    if k=='solid':
        n=cell+d; ok=(n[:,0]>=0)&(n[:,0]<nx)&(n[:,1]>=0)&(n[:,1]<nz)&(n[:,2]>=0)&(n[:,2]<ny)
        uw=np.zeros(len(c),bool); uw[ok]=wat[n[ok,0],n[ok,1],n[ok,2]]
        dep=np.clip(62.9-(cell[uw,2]+.5+.5*d[uw,2]),0,None)
        a=np.exp(-dep/3.2)[:,None]; b=np.exp(-dep/11)[:,None]
        body=shal*a+mid*(b-a).clip(0)+deep*(1-np.maximum(a,b))
        k0=np.exp(-dep/2.6)[:,None]*.75
        c[uw]=c[uw]*k0*np.array([.86,1,.97])+body*(1-k0)
        sv['sea_v']=v[uw]; sv['sea_c']=c[uw].astype(np.float32); v=v[~uw]; c=c[~uw]; print('sea',int(uw.sum()))
    if k=='solid':  # STRATA: rock on the cut faces and in caves gets warmer and darker with depth
        yq=v[:,:,2].mean(1); g=np.clip((52-yq)/46,0,1)[:,None]; st=(np.ptp(v[:,:,2],1)>0)|(yq<56); g=g*st[:,None]
        c=c*(1-.42*g)*(1+g*np.array([.10,-.03,-.10]))
    sv[k+'_v']=v; sv[k+'_c']=c.astype(np.float32); print(k,len(v))
wt=Q['water_top'].astype(np.float32); sh=np.array([(0,0),(0,1),(1,1),(1,0)],np.float32)
tv=np.stack([np.stack([wt[:,0]+a,-(wt[:,1]+b),wt[:,2]+.88],-1) for a,b in sh],1)
sv['wtop_v']=tv.astype(np.float32); print('water',len(tv))
sides=[]; sc=[]
top_y=np.where(wat.any(2),ny-1-np.argmax(wat[:,:,::-1],2),-1)
def side(mask,mkq):
    ix=np.argwhere(mask)
    if len(ix): sides.append(mkq(ix.astype(np.float32))); 
def hts(i,y): return None
for name,plane in (('f',nz-1),('b',0)):
    ix=np.argwhere(wat[:,plane,:]).astype(np.float32); Y=-(plane+1.) if name=='f' else 0.
    h=np.where(top_y[ix[:,0].astype(int),plane]==ix[:,1],.88,1.)
    q=[(0,0),(1,0),(1,1),(0,1)]
    sides.append(np.stack([np.stack([ix[:,0]+a,np.full(len(ix),Y),ix[:,1]+b*h],-1) for a,b in (q if name=='f' else q[::-1])],1))
for name,plane in (('r',nx-1),('l',0)):
    ix=np.argwhere(wat[plane,:,:]).astype(np.float32); Xp=nx if name=='r' else 0.
    h=np.where(top_y[plane,ix[:,0].astype(int)]==ix[:,1],.88,1.)
    q=[(1,0),(0,0),(0,1),(1,1)]
    sides.append(np.stack([np.stack([np.full(len(ix),Xp),-(ix[:,0]+a),ix[:,1]+b*h],-1) for a,b in (q if name=='r' else q[::-1])],1))
s=np.concatenate(sides); dep=(62.9-s[:,:,2].mean(1)).clip(0)[:,None]
a=np.exp(-dep/4); b=np.exp(-dep/15); cc=w.hx('8fdcdf')*a+w.hx('3a9fc4')*(b-a).clip(0)+w.hx('17538c')*(1-np.maximum(a,b))
sv['wside_v']=s.astype(np.float32); sv['wside_c']=cc.astype(np.float32)
if info is not None: sv['lamps']=info['lamps']
sv['dim']=np.array([nx,nz,ny,y0])
np.savez(out,**sv); print('done',round(time.time()-t,1),'s')
