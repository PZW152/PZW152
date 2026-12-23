"""grade.py in.exr out.png '{json}' : linear render -> display, with bloom and alpha"""
import sys, json, numpy as np, OpenEXR
from PIL import Image
from scipy import ndimage as ndi
def read(f):
    ch=OpenEXR.File(f).channels(); k=[c for c in ch]; a=ch['RGBA'].pixels if 'RGBA' in ch else np.stack([ch[c].pixels for c in 'RGBA'],-1); return np.asarray(a,np.float32)
def curve(x,toe=.022,w=6.0):
    # filmic shoulder (Hable form) normalised to white point w
    A,B,C,D,E,F=.22,.30,.10,.20,.01,.30; h=lambda v:((v*(A*v+C*B)+D*E)/(v*(A*v+B)+D*F))-E/F
    return np.clip(h(x*2.0)/h(w*2.0),0,1)
def grade(a,ev=0.,sat=1.08,con=1.06,w=5.0,bloom=0.,br=(6,22,70),thr=1.2,wb=(1,1,1),keep_hue=.35,black=0.):
    rgb,al=a[...,:3].copy(),np.clip(a[...,3:],0,1); rgb*=2**ev; rgb*=np.array(wb,np.float32); rgb=np.nan_to_num(rgb)
    if bloom:
        hi=np.clip(rgb-thr,0,14); H=rgb.shape[1]/1760.; g=sum(ndi.gaussian_filter(hi,(r*H,r*H,0),truncate=3) *k for r,k in zip(br,(.55,.30,.15))); rgb=rgb+g*bloom
        al=np.maximum(al,np.clip((g*bloom).max(-1,keepdims=True)*1.6,0,1))
    un=rgb/np.maximum(al,1e-4); un=np.where(al>1e-4,un,0)
    pc=curve(un,w=w); L=un@np.array([.2126,.7152,.0722],np.float32); lm=curve(L,w=w)[...,None]; hp=un/np.maximum(L[...,None],1e-6)*lm
    m=hp.max(-1,keepdims=True); hp=np.where(m>1,lm+(hp-lm)*((1-lm)/np.maximum(m-lm,1e-6)),hp)
    c=pc*(1-keep_hue)+np.clip(hp,0,1)*keep_hue
    g=c@np.array([.2126,.7152,.0722],np.float32); c=g[...,None]+(c-g[...,None])*sat; c=np.clip(c,0,1)
    s=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055); s=np.clip((s-.5)*con+.5-black,0,1)
    return np.concatenate([s,al],-1)
def save(x,f): Image.fromarray((np.clip(x,0,1)*255+.5).astype(np.uint8),'RGBA').save(f)
def over(x,bg):
    b=np.array([int(bg[i:i+2],16) for i in (1,3,5)])/255.; y=x[...,:3]*x[...,3:]+b*(1-x[...,3:]); return Image.fromarray((np.clip(y,0,1)*255+.5).astype(np.uint8))
def sky(h,w,hor=.52,top='#3f86cf',mid='#8dbde8',low='#d9e8f3'):
    c=[np.array([int(q[i:i+2],16) for i in (1,3,5)])/255. for q in (top,mid,low)]; y=np.linspace(0,1,h)[:,None]/hor; t=np.clip(y,0,1)
    g=np.where(t<.55,c[0]+(c[1]-c[0])*(t/.55),c[1]+(c[2]-c[1])*((t-.55)/.45)); return np.repeat(g[:,None],w,1)
def oversky(x,**k):
    b=sky(x.shape[0],x.shape[1],**k); y=x[...,:3]*x[...,3:]+b*(1-x[...,3:]); return Image.fromarray((np.clip(y,0,1)*255+.5).astype(np.uint8))
if __name__=='__main__':
    p=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}; bg=p.pop('bg',None); x=grade(read(sys.argv[1]),**p); save(x,sys.argv[2])
    if bg and bg.startswith('sky'): oversky(x,**({'hor':float(bg[3:])} if len(bg)>3 else {})).save(sys.argv[2].replace('.png','_bg.png'))
    elif bg: over(x,bg).save(sys.argv[2].replace('.png','_bg.png'))
