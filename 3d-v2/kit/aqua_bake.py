"""Bake light of a water home per vertex. usage: aqua_bake.py scene.pkl out.glb samples
scene = dict(set, lights=[dict(group 'A'|'B', type, loc, energy, col, size, to)], strength={mat:(group,power)}, skip=[...], world=(rgb))
A = water/moon light, B = warm lamps. Lamps with live=1 bake only their bounce."""
import bpy,numpy as np,pickle,sys,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import Glb,lap
from mathutils import Vector
src,out,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]);t0=time.time();Z=pickle.load(open(src,'rb'));D=Z['set'];skip=Z.get('skip',[]);alb=Z.get('albedo',{})
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_denoising=False;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=3;S.cycles.sample_clamp_indirect=4
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
if not bg.outputs[0].links:
    o_=w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld');w.node_tree.links.new(bg.outputs[0],o_.inputs[0])
cv=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]]
# one joined mesh: one light tree, one bake per pass
KS=[k for k in D if k not in skip];off=np.r_[0,np.cumsum([len(D[k]['v']) for k in KS])];nV=off[-1]
v=cv(np.concatenate([D[k]['v'] for k in KS]));f=np.concatenate([D[k]['f']+o for k,o in zip(KS,off)]);me=bpy.data.meshes.new('all');me.vertices.add(nV);me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));me.update();me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
def attr(n,x):me.color_attributes.new(n,'FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[x,np.ones(len(x))].astype(np.float32).ravel())
attr('col',np.concatenate([np.clip(D[k]['c']*alb.get(k,.7),0,.9) for k in KS]));
for G_ in 'AB':attr('em'+G_,np.concatenate([D[k]['c']*(Z['strength'][k][1] if Z['strength'].get(k,(0,0))[0]==G_ else 0) for k in KS]))
attr('em0',np.zeros((nV,3)));attr('bake',np.zeros((nV,3)));me.color_attributes.active_color=me.color_attributes['bake']
ob=bpy.data.objects.new('all',me);S.collection.objects.link(ob);m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1;va=nt.nodes.new('ShaderNodeVertexColor');va.layer_name='col';nt.links.new(va.outputs['Color'],b.inputs['Base Color']);ve=nt.nodes.new('ShaderNodeVertexColor');ve.layer_name='em0';nt.links.new(ve.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1;me.materials.append(m);ob.select_set(True);bpy.context.view_layer.objects.active=ob
LS=[]
for i,l in enumerate(Z['lights']):
    d=bpy.data.lights.new(f'l{i}',l['type']);d.energy=l['energy'];d.color=l['col']
    if l['type']=='AREA':d.size=l['size']
    elif l['type']=='SUN':d.angle=l['size']
    else:d.shadow_soft_size=l['size']
    o=bpy.data.objects.new(f'l{i}',d);p=l['loc'];o.location=(p[0],-p[2],p[1]);S.collection.objects.link(o)
    if 'to' in l:q=l['to'];o.rotation_euler=(Vector((q[0],-q[2],q[1]))-o.location).to_track_quat('-Z','Y').to_euler()
    LS.append((o,l))
def bake(kind,filt,grp,live=False):
    for o,l in LS:o.hide_render=l['group']!=grp or bool(l.get('live'))!=live
    ve.layer_name='em0' if live else 'em'+grp
    c=Z.get('world',(0,0,0)) if grp=='A' else (0,0,0);bg.inputs[0].default_value=(*c,1);bg.inputs[1].default_value=1
    bpy.ops.object.bake(type=kind,pass_filter=filt,target='VERTEX_COLORS') if filt else bpy.ops.object.bake(type=kind,target='VERTEX_COLORS')
    x=np.empty(nV*4,np.float32);me.color_attributes['bake'].data.foreach_get('color',x);x=x.reshape(-1,4)[:,:3].astype(float);R={k:lap(D[k]['f'],len(D[k]['v']),x[off[i]:off[i+1]],3) for i,k in enumerate(KS)}
    print(kind,grp,live,round(time.time()-t0,1),flush=True);return R
def grp(g):
    R=bake('DIFFUSE',{'DIRECT','INDIRECT'},g)
    if any(l['group']==g and l.get('live') for _,l in LS):
        q=bake('DIFFUSE',{'INDIRECT'},g,True)
        for k in R:R[k]=R[k]+q[k]
    return R
A=grp('A');B=grp('B');w.light_settings.distance=Z.get('aod',.6);S.cycles.samples=max(16,spp//2);AO=bake('AO',None,'A')
g=Glb()
for k,o in D.items():
    n=len(o['v']);z=np.zeros((n,3));a=A.get(k,z);b=B.get(k,z);ao=AO[k][:,0] if k in AO else np.ones(n);print(k,n,'A',a.mean(0).round(3),'B',b.mean(0).round(3),'ao',ao.mean().round(2))
    enc=lambda x:np.sqrt(np.clip(x/4,0,1));g.add(k,o['v'],o['f'],o['n'],C=np.clip(o['c'],0,1),FL=o['c']*0,F=o['fur'],uv=o['uv'],extra=o['x'] if np.abs(o['x']).max()>0 else None)
    at=g.mesh[-1]['primitives'][0]['attributes'];u=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8);at['_BAKEA']=g._a(np.c_[u(enc(a)),u(ao)],5121,'VEC4',True);at['_BAKEB']=g._a(np.c_[u(enc(b)),u(ao)],5121,'VEC4',True)
g.save(out);print(len(g.b)//1024,'KB',round(time.time()-t0,1))
