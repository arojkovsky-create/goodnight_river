"""Bake moonlight (cool) and lantern bounce (warm) per vertex. usage: farmbake.py scene.pkl out.glb samples"""
import bpy,numpy as np,pickle,sys,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import Glb,lap
src,out,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]);t0=time.time()
D=pickle.load(open(src,'rb'));E=D.pop('_meta')
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_denoising=False;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=3;S.cycles.sample_clamp_indirect=4;S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get("TH","2"))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
cv=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]];O={}
alb={'soil':.35,'wood':.35,'hay':.55,'thatch':.45,'leaf':.7,'cloth':.7,'stone':.6,'bush':.5}
for k,o in D.items():
    me=bpy.data.meshes.new(k);v=cv(o['v']);f=o['f'];me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));me.update();me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    c=me.color_attributes.new('col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[np.clip(o['c']*alb.get(k,.6),0,.9),np.ones(len(v))].astype(np.float32).ravel())
    me.color_attributes.new('bake','FLOAT_COLOR','POINT');me.color_attributes.active_color=me.color_attributes['bake']
    m=bpy.data.materials.new(k);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1;a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='col';nt.links.new(a.outputs['Color'],b.inputs['Base Color']);me.materials.append(m)
    ob=bpy.data.objects.new(k,me);S.collection.objects.link(ob);O[k]=ob
def light(typ,loc,E_,col,size):
    l=bpy.data.lights.new('l',typ);l.energy=E_;l.color=col
    if typ=='SUN':l.angle=size
    else:l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l);o.location=(loc[0],-loc[2],loc[1]);S.collection.objects.link(o);return o
lp=light('POINT',E['lamp'],120,(1,.52,.18),.14)
from mathutils import Vector
sun=light('SUN',(0,0,0),1.5,(.45,.62,1.),.06);d=np.array(E['moon'],float);sun.rotation_euler=Vector((d[0],-d[2],d[1])).to_track_quat('Z','Y').to_euler()
def bake(kind,filt,cool):
    lp.hide_render=cool;sun.hide_render=not cool;bg.inputs[0].default_value=(.16,.24,.62,1);bg.inputs[1].default_value=.55 if cool else 0
    R={}
    for k,ob in O.items():
        for x in O.values():x.select_set(False)
        ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.object.bake(type=kind,pass_filter=filt,target='VERTEX_COLORS')if filt else bpy.ops.object.bake(type=kind,target='VERTEX_COLORS')
        a=np.empty(len(D[k]['v'])*4,np.float32);ob.data.color_attributes['bake'].data.foreach_get('color',a);R[k]=lap(D[k]['f'],len(D[k]['v']),a.reshape(-1,4)[:,:3].astype(float),2)
    print(kind,cool,round(time.time()-t0,1),flush=True);return R
A=bake('DIFFUSE',{'DIRECT','INDIRECT'},True);B=bake('DIFFUSE',{'INDIRECT'},False)
w.light_settings.distance=.7;S.cycles.samples=max(16,spp//2);AO=bake('AO',None,True)
g=Glb();u=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8);enc=lambda x:np.sqrt(np.clip(x/4,0,1))
for k,o in D.items():
    a,b,ao=A[k],B[k],AO[k][:,0];print(k,'cool',a.mean(0).round(3),'warm',b.mean(0).round(3),'ao',ao.mean().round(2))
    g.add(k,o['v'],o['f'],o['n'],C=np.clip(o['c'],0,1),FL=o['c']*0,F=o['fur'],uv=o['uv'])
    at=g.mesh[-1]['primitives'][0]['attributes'];at['_BAKEA']=g._a(np.c_[u(enc(a)),u(ao)],5121,'VEC4',True);at['_BAKEB']=g._a(np.c_[u(enc(b)),u(ao)],5121,'VEC4',True)
g.save(out);print(len(g.b)//1024,'KB',round(time.time()-t0,1))
