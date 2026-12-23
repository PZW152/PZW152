"""r3d.py '{json}' : renders an npz scene with Cycles"""
import bpy, sys, json, math, time, numpy as np
from mathutils import Vector
P=dict(npz='',out='',mode='day',w=1760,h=960,pct=50,spp=48,pitch=48,yaw=0,lens=62,dist=900,tx=None,ty=None,tz=40,sun_el=38,sun_az=305,sun=4.2,sky=.85,amb='',view='AgX',look='None',exposure=0.,shadow=0,exr=0,ortho=0,lava=14.,lamp=60.,groups=0,seed=0,bump=.35,shift_y=0.,moon=.5,nightsky=.12,sunangle=1.6,den=1,dof=0.,crop=None,wrough=.07,threads=4,gloss=1.0,seaglow=.32,fill=0.,fill_el=12,vig=0,cam=None,at=None,haze=0.,haze_col=(.62,.74,.88),haze_max=.96,haze0=0.,castmat='stone',cut=None,clouds=0,cloud_y=128,cloud_cov=.34,cloud_seed=7,cloud_r=1500,depthtint=0)
P.update(json.loads(sys.argv[-1])); t0=time.time()
Z=dict(np.load(P['npz'])); nx,nz,ny,y0=Z['dim']
if P['cut']:
    x0_,x1_,z0_,z1_=P['cut']
    for k in [q for q in Z if q.endswith('_v')]:
        c_=Z[k].mean(1); g_=(c_[:,0]>x0_)&(c_[:,0]<x1_)&(-c_[:,1]>z0_)&(-c_[:,1]<z1_); Z[k]=Z[k][g_]
        if k[:-1]+'c' in Z: Z[k[:-1]+'c']=Z[k[:-1]+'c'][g_]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(name):
    m=bpy.data.materials.new(name); 
    if not m.use_nodes: m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); return m,nt,o
def attr(nt): 
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; return a
def mesh(name,v,c,m,lg=None):
    n=len(v); me=bpy.data.meshes.new(name); me.vertices.add(n*4); me.vertices.foreach_set('co',v.reshape(-1).astype(np.float32))
    me.loops.add(n*4); me.loops.foreach_set('vertex_index',np.arange(n*4,dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype=np.int32))
    if c is not None:
        a=me.attributes.new('Col','FLOAT_COLOR','FACE'); q=np.ones((n,4),np.float32); q[:,:3]=c; a.data.foreach_set('color',q.reshape(-1))
    me.update(calc_edges=True); me.materials.append(m); ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob)
    if lg: ob.lightgroup=lg
    return ob
day=P['mode']=='day'
# materials
m,nt,o=mat('solid'); b=nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(attr(nt).outputs['Color'],b.inputs['Color']); nt.links.new(b.outputs[0],o.inputs['Surface']); Ms=m
m,nt,o=mat('sea'); b=nt.nodes.new('ShaderNodeBsdfDiffuse'); e=nt.nodes.new('ShaderNodeEmission'); ad=nt.nodes.new('ShaderNodeAddShader'); a=attr(nt); e.inputs['Strength'].default_value=P['seaglow']
for q in (b,e): nt.links.new(a.outputs['Color'],q.inputs['Color'])
nt.links.new(b.outputs[0],ad.inputs[0]); nt.links.new(e.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],o.inputs['Surface']); Mf=m
m,nt,o=mat('leaf'); b=nt.nodes.new('ShaderNodeBsdfDiffuse'); tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.22; a=attr(nt)
for q in (b,tr): nt.links.new(a.outputs['Color'],q.inputs['Color'])
nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs['Surface']); Ml=m
m,nt,o=mat('lava'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value=P['lava']
tc=nt.nodes.new('ShaderNodeTexCoord'); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.17; ns.inputs['Detail'].default_value=3.; nt.links.new(tc.outputs['Object'],ns.inputs['Vector'])
rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(ns.outputs[0],rp.inputs[0]); q=rp.color_ramp; q.elements[0].position=.36; q.elements[0].color=(.62,.055,.004,1); q.elements[1].position=.66; q.elements[1].color=(1,.42,.055,1); nt.links.new(rp.outputs[0],e.inputs['Color'])
nt.links.new(e.outputs[0],o.inputs['Surface']); Mv=m
m,nt,o=mat('wtop'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); gl=nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=P['wrough']; gl.inputs['Color'].default_value=(P['gloss'],)*3+(1,)
fr=nt.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value=1.33; mx=nt.nodes.new('ShaderNodeMixShader')
nx_=nt.nodes.new('ShaderNodeTexNoise'); nx_.inputs['Scale'].default_value=.16; nx_.inputs['Detail'].default_value=4.; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,2.2,1)
nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],nx_.inputs['Vector']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=P['bump']; bp.inputs['Distance'].default_value=2.0
nt.links.new(nx_.outputs[0],bp.inputs['Height'])
for q in (gl,fr): nt.links.new(bp.outputs[0],q.inputs['Normal'])
nt.links.new(fr.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(gl.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs['Surface']); Mw=m
m,nt,o=mat('wside'); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.18; nt.links.new(attr(nt).outputs['Color'],b.inputs['Base Color']); nt.links.new(b.outputs[0],o.inputs['Surface']); Md=m
if P['castmat']=='stone': Mc=Ms
else:
    m,nt,o=mat('cast'); g=nt.nodes.new('ShaderNodeNewGeometry'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],sx.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=4; mr.inputs['From Max'].default_value=58; nt.links.new(sx.outputs['Z'],mr.inputs[0])
    rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(mr.outputs[0],rp.inputs[0]); q=rp.color_ramp
    b=nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(rp.outputs[0],b.inputs['Base Color']); nt.links.new(b.outputs[0],o.inputs['Surface'])
    if P['castmat']=='metal': q.elements[0].color=(.80,.30,.10,1); q.elements[1].color=(.92,.62,.34,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.34
    if P['castmat']=='silver': q.elements[0].color=(.62,.60,.60,1); q.elements[1].color=(.88,.88,.87,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.36
    if P['castmat']=='clay': q.elements[0].color=(.50,.10,.035,1); q.elements[1].color=(.86,.70,.50,1); b.inputs['Roughness'].default_value=.8
    Mc=m
def hazed(m):
    if not P['haze']: return
    nt=m.node_tree; o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=o.inputs['Surface'].links[0].from_socket
    cd_=nt.nodes.new('ShaderNodeCameraData'); lp=nt.nodes.new('ShaderNodeLightPath')
    def mth(op,a,b=None):
        n=nt.nodes.new('ShaderNodeMath'); n.operation=op
        for i,q in enumerate((a,b)):
            if q is None: continue
            if isinstance(q,(int,float)): n.inputs[i].default_value=q
            else: nt.links.new(q,n.inputs[i])
        return n.outputs[0]
    dd=mth('MAXIMUM',mth('SUBTRACT',cd_.outputs['View Distance'],float(P['haze0'])),0.)
    f=mth('MULTIPLY',mth('SUBTRACT',1.,mth('EXPONENT',mth('MULTIPLY',dd,-1./P['haze']))),P['haze_max']); f=mth('MULTIPLY',f,lp.outputs['Is Camera Ray'])
    e=nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value=tuple(P['haze_col'])+(1,); mx=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(f,mx.inputs[0]); nt.links.new(src,mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs['Surface'])
for q in (Ms,Mf,Ml,Mv,Mw,Md): hazed(q)
for k,mm in (('solid',Ms),('cast',Mc),('sea',Mf),('leaf',Ml),('lava',Mv)):
    if k+'_v' in Z: mesh(k,Z[k+'_v'],Z[k+'_c'],mm,{'lava':'lava','sea':'sky'}.get(k) if P['groups'] else None)
if len(Z['wtop_v']): mesh('wtop',Z['wtop_v'],None,Mw)
if 'wside_v' in Z and len(Z['wside_v']): mesh('wside',Z['wside_v'],Z['wside_c'],Md)
if P['clouds']:
    import world as W_
    r_=np.random.default_rng(int(P['cloud_seed'])); n_=int(P['cloud_r']*2/12); f_=W_.noise2((n_,n_),9,r_,3); k_=f_>np.quantile(f_,1-P['cloud_cov']); ix=np.argwhere(k_); ox_=(P['cam'] or [nx/2,nz/2])[0]-P['cloud_r']; oz_=(P['cam'] or [nx/2,nz/2])[1]-P['cloud_r']
    X_,Y_,H_=ox_+ix[:,0]*12.,-(oz_+ix[:,1]*12.),float(P['cloud_y']); pk=np.pad(k_,1); qs=[]
    def fc(sel,cs): qs.append(np.stack([np.stack([X_[sel]+a*12,Y_[sel]-b*12,np.full(sel.sum(),H_+c*4)],-1) for a,b,c in cs],1))
    al_=np.ones(len(ix),bool); fc(al_,[(0,0,0),(1,0,0),(1,1,0),(0,1,0)]); fc(al_,[(0,0,1),(0,1,1),(1,1,1),(1,0,1)])
    for (dx,dz),cs in {(1,0):[(1,0,0),(1,0,1),(1,1,1),(1,1,0)],(-1,0):[(0,0,0),(0,1,0),(0,1,1),(0,0,1)],(0,1):[(0,1,0),(1,1,0),(1,1,1),(0,1,1)],(0,-1):[(0,0,0),(0,0,1),(1,0,1),(1,0,0)]}.items(): fc(~pk[ix[:,0]+1+dx,ix[:,1]+1+dz],cs)
    m,nt,o=mat('cloud'); b=nt.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs['Color'].default_value=(.95,.95,.96,1); e=nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(.80,.87,.97,1); e.inputs['Strength'].default_value=.55; ad=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(b.outputs[0],ad.inputs[0]); nt.links.new(e.outputs[0],ad.inputs[1])
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.86; nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(ad.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs['Surface']); hazed(m); mesh('clouds',np.concatenate(qs).astype(np.float32),None,m)
# lamps: a dark post with a glowing block on top
def boxes(cx,cy,cz,sx,sy,sz):
    n=len(cx); s=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],np.float32)*.5*np.array([sx,sy,sz])
    c=np.stack([cx,cy,cz],-1)[:,None]+s[None]; f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return c[:,np.array(f)].reshape(-1,4,3).astype(np.float32)
if 'lamps' in Z and len(Z['lamps']):
    L=Z['lamps'].astype(np.float32); x,y,g=L[:,0]+.5,-(L[:,1]+.5),L[:,2]+1
    v=boxes(x,y,g+1.3,.34,.34,2.6); mesh('posts',v,np.tile([[.05,.03,.018]],(len(v),1)),Ms)
    for i in range(int(L[:,3].max())+1):
        s=L[:,3]==i; v=boxes(x[s],y[s],g[s]+3.1,1.15,1.15,1.15)
        m,nt,o=mat(f'lamp{i}')
        if day: b=nt.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs['Color'].default_value=(.95,.80,.45,1)
        else: b=nt.nodes.new('ShaderNodeEmission'); b.inputs['Color'].default_value=(1,.56,.20,1); b.inputs['Strength'].default_value=P['lamp']
        nt.links.new(b.outputs[0],o.inputs['Surface']); mesh(f'lamp{i}',v,None,m,f'L{i}' if P['groups'] else None)
# light
wd=bpy.data.worlds.new('w'); sc.world=wd
if not wd.use_nodes: wd.use_nodes=True
nt=wd.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputWorld'); bg=nt.nodes.new('ShaderNodeBackground'); nt.links.new(bg.outputs[0],o.inputs['Surface'])
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs['Color'])
r=rp.color_ramp
if day: r.elements[0].color=(.80,.84,.88,1); r.elements[0].position=0; r.elements[1].color=(.24,.46,.88,1); r.elements[1].position=.75; bg.inputs['Strength'].default_value=P['sky']
else: r.elements[0].color=(.13,.20,.42,1); r.elements[1].color=(.05,.10,.30,1); bg.inputs['Strength'].default_value=P['nightsky']
sl=bpy.data.lights.new('sun','SUN'); sl.energy=P['sun'] if day else P['moon']; sl.angle=math.radians(P['sunangle']); sl.color=(1,.90,.76) if day else (.55,.70,1)
so=bpy.data.objects.new('sun',sl); sc.collection.objects.link(so)
az,el=math.radians(P['sun_az']),math.radians(P['sun_el']) # azimuth clockwise from north
d=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); so.rotation_euler=d.to_track_quat('Z','Y').to_euler()
if P['fill']:
    fl=bpy.data.lights.new('fill','SUN'); fl.energy=P['fill']; fl.angle=math.radians(60); fl.color=(1,.97,.93) if day else (.6,.72,1); fo_=bpy.data.objects.new('fill',fl); sc.collection.objects.link(fo_)
    yy=math.radians(P['yaw']); ee=math.radians(P['fill_el']); dd=Vector((math.sin(yy)*math.cos(ee),-math.cos(yy)*math.cos(ee),math.sin(ee))); fo_.rotation_euler=dd.to_track_quat('Z','Y').to_euler()
if P['groups']: so.lightgroup='sky'; wd.lightgroup='sky'
if P['shadow']:
    me=bpy.data.meshes.new('floor'); s=4000; me.from_pydata([(-s,-s,y0-.5),(s,-s,y0-.5),(s,s,y0-.5),(-s,s,y0-.5)],[],[(0,1,2,3)]); fo=bpy.data.objects.new('floor',me); sc.collection.objects.link(fo); fo.is_shadow_catcher=True
# camera
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
tx=nx/2 if P['tx'] is None else P['tx']; ty=nz/2 if P['ty'] is None else P['ty']
T=Vector((tx,-ty,P['tz'])); p,yw=math.radians(P['pitch']),math.radians(P['yaw'])
cd=Vector((math.sin(yw)*math.cos(p),-math.cos(yw)*math.cos(p),math.sin(p))); co.location=T+cd*P['dist']; co.rotation_euler=cd.to_track_quat('Z','Y').to_euler()
if P['cam']:
    a_=Vector((P['cam'][0],-P['cam'][1],P['cam'][2])); b_=Vector((P['at'][0],-P['at'][1],P['at'][2])); co.location=a_; co.rotation_euler=(a_-b_).to_track_quat('Z','Y').to_euler()
cam.lens=P['lens']; cam.clip_end=20000; cam.shift_y=P['shift_y']
if P['ortho']: cam.type='ORTHO'; cam.ortho_scale=P['ortho']
if P['dof']: cam.dof.use_dof=True; cam.dof.focus_distance=P['dist']; cam.dof.aperture_fstop=P['dof']
# engine
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=P['spp']; c.use_adaptive_sampling=True; c.adaptive_threshold=.012; c.seed=P['seed']
c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=2; c.transparent_max_bounces=12; c.transmission_bounces=2; c.sample_clamp_indirect=8 if day else 5; c.caustics_reflective=False; c.caustics_refractive=False
c.use_denoising=bool(P['den']); 
if P['den']: c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'
sc.render.film_transparent=True; sc.render.resolution_x=P['w']; sc.render.resolution_y=P['h']; sc.render.resolution_percentage=P['pct']; sc.render.use_persistent_data=False
sc.render.threads_mode='FIXED'; sc.render.threads=P['threads']
try: sc.view_settings.view_transform=P['view']
except Exception as e: print('view',e)
if P['look']!='None':
    try: sc.view_settings.look=P['look']
    except Exception as e: print('look',e)
sc.view_settings.exposure=P['exposure']
im=sc.render.image_settings
if P['exr']: im.file_format='OPEN_EXR'; im.color_depth='32'; im.color_mode='RGBA'
else: im.file_format='PNG'; im.color_mode='RGBA'
sc.render.filepath=P['out']; print('built',round(time.time()-t0,1)); t1=time.time(); bpy.ops.render.render(write_still=True); print('rendered',round(time.time()-t1,1))
