"""Bake a home per vertex with Cycles. usage: bake_home.py scene.pkl out.glb samples
_meta: lamp=dict(p,e,col,size), cool=[dict(t,p,e,col,size,rot)], sky=(col,strength), emit={material:strength}, alb={}, skip=[], nobake=[]
_BAKEA holds everything that stays when the lamp goes out (moon, sky, glowing things), _BAKEB the lamp's bounce light."""
import bpy,numpy as np,pickle,sys,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import Glb,lap
src,out,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]);t0=time.time()
D=pickle.load(open(src,'rb'));m=D.pop('_meta');EM=m.get('emit',{});SK=set(m.get('skip',['glass']));NB=set(m.get('nobake',[]))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_denoising=False;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=3;S.cycles.sample_clamp_indirect=4
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
sky=m.get('sky',((.1,.15,.4),.0));bg.inputs['Color'].default_value=(*sky[0],1)
wo=w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld');w.node_tree.links.new(bg.outputs[0],wo.inputs[0])
O={}
for k,o in D.items():
    if k in SK: continue
    me=bpy.data.meshes.new(k);v=np.c_[o['v'][:,0],-o['v'][:,2],o['v'][:,1]];f=o['f']
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));me.update();me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    c=me.color_attributes.new('col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[np.clip(o['c']*m.get('alb',{}).get(k,.6),0,.9),np.ones(len(v))].astype(np.float32).ravel())
    me.color_attributes.new('bake','FLOAT_COLOR','POINT');me.color_attributes.active_color=me.color_attributes['bake']
    ob=bpy.data.objects.new(k,me);S.collection.objects.link(ob);O[k]=ob
    mt=bpy.data.materials.new(k);mt.use_nodes=True;nt=mt.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1;a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='col';nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
    if k in EM: nt.links.new(a.outputs['Color'],b.inputs['Emission Color'])
    me.materials.append(mt)
def light(name,typ,p,e,col,size,rot=None):
    l=bpy.data.lights.new(name,typ);l.energy=e;l.color=col
    if typ=='AREA':l.size=size
    elif typ=='SUN':l.angle=size
    else:l.shadow_soft_size=size
    o=bpy.data.objects.new(name,l);o.location=(p[0],-p[2],p[1]);S.collection.objects.link(o)
    if rot:                                  # rot = point to aim at
        from mathutils import Vector
        o.rotation_euler=(Vector((rot[0],-rot[2],rot[1]))-o.location).to_track_quat('-Z','Y').to_euler()
    return o
L=m['lamp'];lamp=light('lamp','POINT',L['p'],L['e'],L['col'],L.get('size',.06));cool=[light(f'c{i}',c['t'],c['p'],c['e'],c['col'],c['size'],c.get('to')) for i,c in enumerate(m['cool'])]
def bake(kind,filt,isc):
    lamp.hide_render=isc;bg.inputs['Strength'].default_value=sky[1] if isc else 0
    for c in cool:c.hide_render=not isc
    for k in EM:
        if k in O:O[k].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=EM[k] if isc else 0
    R={}
    for k,ob in O.items():
        if k in NB:continue
        for x in O.values():x.select_set(False)
        ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.object.bake(type=kind,pass_filter=filt,target='VERTEX_COLORS')if filt else bpy.ops.object.bake(type=kind,target='VERTEX_COLORS')
        a=np.empty(len(D[k]['v'])*4,np.float32);ob.data.color_attributes['bake'].data.foreach_get('color',a);R[k]=lap(D[k]['f'],len(D[k]['v']),a.reshape(-1,4)[:,:3].astype(float),3)
    print(kind,isc,round(time.time()-t0,1),flush=True);return R
A=bake('DIFFUSE',{'DIRECT','INDIRECT'},True);B=bake('DIFFUSE',{'INDIRECT'},False);w.light_settings.distance=m.get('aod',.6);S.cycles.samples=max(12,spp//2);AO=bake('AO',None,True)
g=Glb();enc=lambda x:np.sqrt(np.clip(x/4,0,1));u=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)
for k,o in D.items():
    n=len(o['v']);z=np.zeros((n,3));a=A.get(k,z);b=B.get(k,z);ao=AO[k][:,0] if k in AO else np.ones(n);print(k,n,'cool',a.mean(0).round(3),'lamp',b.mean(0).round(3),'ao',ao.mean().round(2))
    g.add(k,o['v'],o['f'],o['n'],C=np.clip(o['c'],0,1),FL=o['c']*0,F=o['fur'],uv=o['uv'],extra=o['x'] if np.abs(o['x']).max()>0 else None)
    at=g.mesh[-1]['primitives'][0]['attributes'];at['_BAKEA']=g._a(np.c_[u(enc(a)),u(ao)],5121,'VEC4',True);at['_BAKEB']=g._a(np.c_[u(enc(b)),u(ao)],5121,'VEC4',True)
g.save(out);print(len(g.b)//1024,'KB',round(time.time()-t0,1))
