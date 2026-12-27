"""Bake light per vertex with Cycles, then write the GLB. usage: bake.py scene.pkl out.glb samples"""
import bpy,numpy as np,pickle,sys,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import Glb,lap
src,out,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]);t0=time.time()
D=pickle.load(open(src,'rb'));L=D.pop('_lights',None);fire=D.pop('_fire',None)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_denoising=False;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=3;S.cycles.sample_clamp_indirect=4
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
cv=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]]
O={}
def mat(name,col,emit=None,vc=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1;b.inputs['Base Color'].default_value=(*col,1)
    if vc:
        a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='col';nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
    if emit is not None:b.inputs['Emission Color'].default_value=(*emit[0],1);b.inputs['Emission Strength'].default_value=emit[1]
    return m
alb={'rock':.55,'stone':.7,'soil':.5,'quilt':.5,'cloth':.7,'wood':.35,'clay':.6,'leaf':.7,'mush':.8}
for k,o in D.items():
    me=bpy.data.meshes.new(k);v=cv(o['v']);f=o['f'];me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    c=me.color_attributes.new('col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[np.clip(o['c']*alb.get(k,.6),0,.9),np.ones(len(v))].astype(np.float32).ravel())
    me.color_attributes.new('bake','FLOAT_COLOR','POINT');me.color_attributes.active_color=me.color_attributes['bake']
    ob=bpy.data.objects.new(k,me);S.collection.objects.link(ob);O[k]=ob
    e=None
    if k=='crystal':e=((.10,.55,1.),9.)
    if k=='honey':e=((1,.45,.05),.5)
    me.materials.append(mat(k,(.5,)*3,e,vc=k not in('crystal','honey','glass')))
O['glass'].hide_render=True if 'glass' in O else None
# coloured glow of every mushroom from its own vertex colour
if 'mush' in O:
    nt=O['mush'].data.materials[0].node_tree;a=[n for n in nt.nodes if n.type=='VERTEX_COLOR'][0];b=nt.nodes['Principled BSDF'];nt.links.new(a.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=2.2
def light(name,typ,loc,E,col,size,rot=None):
    l=bpy.data.lights.new(name,typ);l.energy=E;l.color=col
    if typ=='AREA':l.size=size
    else:l.shadow_soft_size=size
    o=bpy.data.objects.new(name,l);o.location=(loc[0],-loc[2],loc[1]);S.collection.objects.link(o)
    if rot:o.rotation_euler=rot
    return o
fl=light('fire','POINT',fire+[0,.42,0],120,(1,.46,.14),.16);
sky=light('front','AREA',(0,2.4,6.2),26,(.42,.36,1.),3.2,(1.25,0,0));back=light('back','POINT',(-.3,2.2,-1.7),16,(.16,.30,1.),.5)
def bake(kind,filt,cool):
    fl.hide_render=cool;sky.hide_render=back.hide_render=not cool
    for k in('crystal','mush','honey'):
        if k in O:O[k].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=({'crystal':9.,'mush':2.2,'honey':.4}[k] if cool else 0)
    R={}
    for k,ob in O.items():
        if k in('glass',):continue
        for x in O.values():x.select_set(False)
        ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.object.bake(type=kind,pass_filter=filt,target='VERTEX_COLORS')if filt else bpy.ops.object.bake(type=kind,target='VERTEX_COLORS')
        a=np.empty(len(D[k]['v'])*4,np.float32);ob.data.color_attributes['bake'].data.foreach_get('color',a);R[k]=lap(D[k]['f'],len(D[k]['v']),a.reshape(-1,4)[:,:3].astype(float),3)
    print(kind,cool,round(time.time()-t0,1),flush=True);return R
A=bake('DIFFUSE',{'DIRECT','INDIRECT'},True);B=bake('DIFFUSE',{'INDIRECT'},False)
w.light_settings.distance=.8;S.cycles.samples=max(16,spp//2);AO=bake('AO',None,True)
g=Glb()
for k,o in D.items():
    n=len(o['v']);z=np.zeros((n,3));a=A.get(k,z);b=B.get(k,z);ao=AO[k][:,0] if k in AO else np.ones(n)
    print(k,'cool',a.mean(0).round(3),'fire',b.mean(0).round(3),'ao',ao.mean().round(2))
    enc=lambda x:np.sqrt(np.clip(x/4,0,1))
    g.add(k,o['v'],o['f'],o['n'],C=np.clip(o['c'],0,1),FL=o['c']*0,F=o['fur'],uv=o['uv'],extra=o['x'] if k in('crystal','mush','honey') else None)
    at=g.mesh[-1]['primitives'][0]['attributes']
    u=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)
    at['_BAKEA']=g._a(np.c_[u(enc(a)),u(ao)],5121,'VEC4',True);at['_BAKEB']=g._a(np.c_[u(enc(b)),u(ao)],5121,'VEC4',True)
g.save(out);print(len(g.b)//1024,'KB',round(time.time()-t0,1))
