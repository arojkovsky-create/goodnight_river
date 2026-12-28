"""GLB (static set) -> quantised, delta-coded, gzipped .bin. usage: pack.py in.glb out.bin"""
import sys,json,struct,gzip,numpy as np
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
T={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8};W={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];x=np.frombuffer(B,T[a['componentType']],a['count']*W[a['type']],v['byteOffset']).reshape(a['count'],-1);return x
out=[];blob=bytearray()
def add(x):
    while len(blob)%4:blob.append(0)
    o=len(blob);blob.extend(x.tobytes());return o
def u16(x,lo,hi):return np.round((x-lo)/np.maximum(hi-lo,1e-9)*65535).astype(np.uint16)
def planar(x): # column-major + delta: gzips far better
    x=x.T.copy();d=x.copy();d[:,1:]=x[:,1:]-x[:,:-1];
    return d if d.dtype==np.uint8 else np.ascontiguousarray(d).view(np.uint8).reshape(d.shape[0],-1,2).transpose(0,2,1).copy()
for nd in J['nodes']:
    if 'mesh' not in nd:continue
    p=J['meshes'][nd['mesh']]['primitives'][0];A={k:acc(i) for k,i in p['attributes'].items()};f=acc(p['indices']).ravel().astype(np.int64)
    # reorder vertices by first use so that index deltas are tiny
    P=A['POSITION'];_,first=np.unique(f,return_index=True);order=f[np.sort(first)];re=np.full(len(P),-1,np.int64);re[order]=np.arange(len(order));f=re[f];A={k:x[order] for k,x in A.items()};P=A['POSITION'];lo,hi=P.min(0),P.max(0)
    m=dict(name=nd['name'],n=len(P),i=len(f),lo=lo.tolist(),hi=hi.tolist(),a={})
    m['a']['p']=add(planar(u16(P,lo,hi)));m['a']['n']=add(planar(np.round((A['NORMAL']*.5+.5)*255).astype(np.uint8)))
    c=np.sqrt(np.clip(A['COLOR_0'][:,:3]/65535,0,1));m['a']['c']=add(planar(np.round(c*255).astype(np.uint8)))
    uv=A['TEXCOORD_0'];ul,uh=uv.min(0),uv.max(0);m['uv']=[ul.tolist(),uh.tolist()]
    if (uh-ul).max()>1e-6:m['a']['u']=add(planar(u16(uv,ul,uh)))
    if '_BAKEA' in A:m['a']['A']=add(planar(A['_BAKEA']));m['a']['B']=add(planar(A['_BAKEB'][:,:3]))
    if '_BAKEB' in A and A['_BAKEB'].shape[1]>3 and A['_BAKEB'][:,3].min()!=A['_BAKEB'][:,3].max():m['a']['W']=add(planar(A['_BAKEB'][:,3:4]))
    if '_FUR' in A and A['_FUR'][:,3].max()>0:m['a']['f']=add(planar(np.round(A['_FUR'][:,3:4].clip(0,1)*255).astype(np.uint8)))
    if '_EXTRA' in A:m['a']['x']=add(planar(np.round(A['_EXTRA'].clip(0,4)/4*65535).astype(np.uint16)))
    d=np.diff(np.r_[0,f]);z=((d<<1)^(d>>63)).astype(np.uint32);m['a']['i']=add(z.view(np.uint8).reshape(-1,4).T.copy());out.append(m)
h=json.dumps(out).encode();h+=b' '*(-len(h)%4);raw=struct.pack('<I',len(h))+h+bytes(blob);z=gzip.compress(raw,9);open(sys.argv[2],'wb').write(z);print(len(raw)//1024,'->',len(z)//1024,'KB')
