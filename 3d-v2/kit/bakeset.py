"""Bake light per vertex for any set saved with setkit.save(). usage: bakeset.py scene.pkl out.glb samples
_spec: cool=[lights] sky/moon fill; warm=[lights] direct+bounce; live=[lights] bounce only (their direct light is drawn live);
emis={material:(colour,strength,'cool'|'warm')}; hide=[materials]; extra=[materials that need _EXTRA]; nobake={material: flat cool light} for thin foliage, which is lit live; world=(colour,strength)
light=(type,(x,y,z),energy,(r,g,b),size[,target])"""
import bpy,numpy as np,pickle,sys,time,os
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import Glb,lap
src,out,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]);t0=time.time();D=pickle.load(open(src,'rb'));SP=D.pop('_spec');hide=SP.get('hide',[]);emis=SP.get('emis',{})
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_denoising=False;S.cycles.max_bounces=3;S.cycles.diffuse_bounces=3;S.cycles.sample_clamp_indirect=4
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground');WC,WS=SP.get('world',((.2,.3,1),.3));bg.inputs['Color'].default_value=(*WC,1)
cv=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]];O={}
for k,o in D.items():
    me=bpy.data.meshes.new(k);v=cv(o['v']);f=o['f'];me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32));me.update();me.validate()
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));c=me.color_attributes.new('col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[np.clip(o['c']*SP.get('alb',{}).get(k,.6),0,.9),np.ones(len(v))].astype(np.float32).ravel())
    me.color_attributes.new('bake','FLOAT_COLOR','POINT');me.color_attributes.active_color=me.color_attributes['bake'];ob=bpy.data.objects.new(k,me);S.collection.objects.link(ob);O[k]=ob
    m=bpy.data.materials.new(k);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0;a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='col';nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
    if k in emis: b.inputs['Emission Color'].default_value=(*emis[k][0],1)
    me.materials.append(m);ob.hide_render=k in hide
def light(q):
    typ,loc,E,col,size=q[:5];l=bpy.data.lights.new('l',typ);l.energy=E;l.color=col
    if typ=='AREA':l.size=size
    elif typ=='SUN':l.angle=size
    else:l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l);p=Vector((loc[0],-loc[2],loc[1]));o.location=p;S.collection.objects.link(o)
    if len(q)>5:t=q[5];o.rotation_euler=(Vector((t[0],-t[2],t[1]))-p).to_track_quat('-Z','Y').to_euler()
    return o
Ls={k:[light(q) for q in SP.get(k,[])] for k in('cool','warm','live')}
def bake(kind,filt,on):
    for k in Ls:
        for o in Ls[k]:o.hide_render=k!=on
    bg.inputs['Strength'].default_value=WS if on in('cool','ao') else 0
    for k,e in emis.items():O[k].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=e[1] if e[2]==on else 0
    R={}
    for k,ob in O.items():
        if k in hide or k in SP.get('nobake',{}):continue
        for x in O.values():x.select_set(False)
        ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.object.bake(type=kind,pass_filter=filt,target='VERTEX_COLORS') if filt else bpy.ops.object.bake(type=kind,target='VERTEX_COLORS')
        a=np.empty(len(D[k]['v'])*4,np.float32);ob.data.color_attributes['bake'].data.foreach_get('color',a);R[k]=lap(D[k]['f'],len(D[k]['v']),a.reshape(-1,4)[:,:3].astype(float),2 if k in('leaf','petal') else 3)
    print(kind,on,round(time.time()-t0,1),flush=True);return R
A=bake('DIFFUSE',{'DIRECT','INDIRECT'},'cool');B=bake('DIFFUSE',{'DIRECT','INDIRECT'},'warm') if SP.get('warm') or any(e[2]=='warm' for e in emis.values()) else {}
B2=bake('DIFFUSE',{'INDIRECT'},'live') if SP.get('live') else {}
w.light_settings.distance=SP.get('ao',.8);S.cycles.samples=max(16,spp//2);AO=bake('AO',None,'ao')
g=Glb();u=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8);enc=lambda x:np.sqrt(np.clip(x/4,0,1))
for k,o in D.items():
    n=len(o['v']);z=np.zeros((n,3));a=A.get(k,z);b=B.get(k,z)+B2.get(k,z);ao=AO[k][:,0] if k in AO else np.ones(n);a=a+np.array(SP.get('nobake',{}).get(k,(0,0,0)));print(k,n,'cool',a.mean(0).round(3),'warm',b.mean(0).round(3),'ao',ao.mean().round(2))
    g.add(k,o['v'],o['f'],o['n'],C=np.clip(o['c'],0,1),FL=o['c']*0,F=o['fur'],uv=o['uv'],extra=o['x'] if k in SP.get('extra',[]) else None);at=g.mesh[-1]['primitives'][0]['attributes']
    at['_BAKEA']=g._a(np.c_[u(enc(a)),u(ao)],5121,'VEC4',True);at['_BAKEB']=g._a(np.c_[u(enc(b)),u(ao)],5121,'VEC4',True)
g.save(out);print(len(g.b)//1024,'KB',round(time.time()-t0,1))
