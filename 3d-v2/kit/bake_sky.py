"""Bake for open-air homes: sky light + sun glow (A), bounce of the lantern (B), AO. usage: bake_sky.py scene.pkl out.glb samples"""
import bpy,numpy as np,pickle,sys,time,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import Glb,lap
src,out,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]);t0=time.time();D=pickle.load(open(src,'rb'));LN=D.pop('_lantern');KD=D.pop('_kind')
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_denoising=False;S.cycles.max_bounces=3;S.cycles.diffuse_bounces=2;S.cycles.sample_clamp_indirect=4
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground')
# world: gradient by height, warm at the horizon on the glow side
tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');mr=nt.nodes.new('ShaderNodeMapRange');rp=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(tc.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs['Z'],mr.inputs['Value']);mr.inputs['From Min'].default_value=-1;nt.links.new(mr.outputs[0],rp.inputs[0]);nt.links.new(rp.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=1
G={'nest':[(0,(.16,.13,.12)),(.47,(.45,.26,.16)),(.53,(1.0,.50,.24)),(.63,(.62,.28,.36)),(.8,(.30,.20,.50)),(1,(.18,.16,.44))],'reeds':[(0,(.02,.04,.06)),(.47,(.05,.10,.15)),(.53,(.12,.20,.32)),(.7,(.09,.15,.30)),(1,(.06,.10,.24))]}[KD]
e=rp.color_ramp.elements;e[0].position=G[0][0];e[0].color=(*G[0][1],1);e[1].position=1;e[1].color=(*G[-1][1],1)
for p,c in G[1:-1]:x=e.new(p);x.color=(*c,1)
cv=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]];O={}
SK={'glass'}
for k,o in D.items():
    if k in SK:continue
    me=bpy.data.meshes.new(k);v=cv(o['v']);f=o['f'];me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));me.update();me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    c=me.color_attributes.new('col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[np.clip(o['c']*.8,0,.9),np.ones(len(v))].astype(np.float32).ravel());me.color_attributes.new('bake','FLOAT_COLOR','POINT');me.color_attributes.active_color=me.color_attributes['bake']
    ob=bpy.data.objects.new(k,me);S.collection.objects.link(ob);O[k]=ob;m=bpy.data.materials.new(k);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1;a=m.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='col';m.node_tree.links.new(a.outputs['Color'],b.inputs['Base Color']);me.materials.append(m)
def light(typ,E,col,size,loc=(0,0,0),rot=None):
    l=bpy.data.lights.new('l',typ);l.energy=E;l.color=col
    if typ=='SUN':l.angle=size
    else:l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l);o.location=(loc[0],-loc[2],loc[1]);S.collection.objects.link(o)
    if rot:
        from mathutils import Vector
        d=Vector((-rot[0],rot[2],-rot[1]));o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    return o
fl=light('POINT',55,(1,.52,.18),.12,LN)
sun=light('SUN',{'nest':1.1,'reeds':1.0}[KD],{'nest':(1,.45,.2),'reeds':(.55,.7,1)}[KD],.35,rot={'nest':(-.55,.22,-1),'reeds':(.45,.5,-1)}[KD])
def bake(kind,filt,sky):
    fl.hide_render=sky;sun.hide_render=not sky;bg.inputs['Strength'].default_value=1 if sky else 0;R={}
    for k,ob in O.items():
        if k in('river','window'):continue
        for x in O.values():x.select_set(False)
        ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.object.bake(type=kind,pass_filter=filt,target='VERTEX_COLORS')if filt else bpy.ops.object.bake(type=kind,target='VERTEX_COLORS')
        a=np.empty(len(D[k]['v'])*4,np.float32);ob.data.color_attributes['bake'].data.foreach_get('color',a);R[k]=lap(D[k]['f'],len(D[k]['v']),a.reshape(-1,4)[:,:3].astype(float),2)
    print(kind,sky,round(time.time()-t0,1),flush=True);return R
A=bake('DIFFUSE',{'DIRECT','INDIRECT'},True);B=bake('DIFFUSE',{'INDIRECT'},False);w.light_settings.distance=.6;AO=bake('AO',None,True)
g=Glb();enc=lambda x:np.sqrt(np.clip(x/4,0,1));u=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)
for k,o in D.items():
    n=len(o['v']);z=np.zeros((n,3));a=A.get(k,z);b=B.get(k,z);ao=AO[k][:,0] if k in AO else np.ones(n);print(k,n,a.mean(0).round(3),b.mean(0).round(3),ao.mean().round(2))
    g.add(k,o['v'],o['f'],o['n'],C=np.clip(o['c'],0,1),FL=o['c']*0,F=o['fur'],uv=o['uv'],extra=o['x'] if np.abs(o['x']).max()>0 else None);at=g.mesh[-1]['primitives'][0]['attributes'];at['_BAKEA']=g._a(np.c_[u(enc(a)),u(ao)],5121,'VEC4',True);at['_BAKEB']=g._a(np.c_[u(enc(b)),u(ao)],5121,'VEC4',True)
g.save(out);print(len(g.b)//1024,'KB',round(time.time()-t0,1))
