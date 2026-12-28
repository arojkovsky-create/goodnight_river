"""Outdoor bake: A = soft sky light (rgb) + occlusion, B = warm window light + index of the nearest lit home.
usage: bake2.py scene.pkl out.glb samples homes.json"""
import bpy,numpy as np,pickle,sys,time,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import Glb,lap
src,out,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]);HO=json.load(open(sys.argv[4]));t0=time.time()
D={k:v for k,v in pickle.load(open(src,'rb')).items() if k[0]!='_'}
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=spp;S.cycles.use_denoising=False;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=2;S.cycles.sample_clamp_indirect=3
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background');cv=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]];O={}
for k,o in D.items():
    if k=='water':continue
    me=bpy.data.meshes.new(k);v=cv(o['v']);f=o['f'];me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));me.update()
    c=me.color_attributes.new('col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[np.clip(o['c'],0,.8),np.ones(len(v))].astype(np.float32).ravel());me.color_attributes.new('bake','FLOAT_COLOR','POINT');me.color_attributes.active_color=me.color_attributes['bake']
    m=bpy.data.materials.new(k);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='col';nt.links.new(a.outputs['Color'],b.inputs['Base Color']);me.materials.append(m);ob=bpy.data.objects.new(k,me);S.collection.objects.link(ob);O[k]=ob
L=[]
for h in HO:
    for p in h['lights']:
        l=bpy.data.lights.new('l','POINT');l.energy=p[3];l.color=(1,.52,.20);l.shadow_soft_size=.12;o=bpy.data.objects.new('l',l);o.location=(p[0],-p[2],p[1]);S.collection.objects.link(o);L.append(o)
def bake(warm):
    bg.inputs[0].default_value=(0,0,0,1) if warm else (1,1,1,1);bg.inputs[1].default_value=1;R={}
    for o in L:o.hide_render=not warm
    for k,ob in O.items():
        for x in O.values():x.select_set(False)
        ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS')
        a=np.empty(len(D[k]['v'])*4,np.float32);ob.data.color_attributes['bake'].data.foreach_get('color',a);R[k]=lap(D[k]['f'],len(D[k]['v']),a.reshape(-1,4)[:,:3].astype(float),2)
    print(warm,round(time.time()-t0,1),flush=True);return R
A=bake(False);B=bake(True);C=np.array([h['c'] for h in HO]);g=Glb();enc=lambda x:np.sqrt(np.clip(x/4,0,1));u=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)
for k,o in D.items():
    n=len(o['v']);a=A.get(k,np.ones((n,3)));b=B.get(k,np.zeros((n,3)));idx=np.linalg.norm(o['v'][:,None,[0,2]]-C[None],axis=2).argmin(1)
    print(k,n,a.mean().round(2),b.mean().round(3));g.add(k,o['v'],o['f'],o['n'],C=np.clip(o['c'],0,1),FL=o['c']*0,F=o['fur'],uv=o['uv'],extra=o['x'] if k in('water','window') else None);at=g.mesh[-1]['primitives'][0]['attributes']
    at['_BAKEA']=g._a(np.c_[u(np.sqrt(np.clip(a,0,1))),u(np.clip(a.mean(1),0,1))],5121,'VEC4',True);at['_BAKEB']=g._a(np.c_[u(enc(b)),(idx*16+8).astype(np.uint8)],5121,'VEC4',True)
g.save(out);print(len(g.b)//1024,'KB',round(time.time()-t0,1))
