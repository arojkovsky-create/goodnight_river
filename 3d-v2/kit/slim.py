"""Thin out dense meshes of a packed home without touching the look: positions are simplified, the baked light,
colours and normals are taken from the old surface. usage: slim.py in.bin out.bin rock=.45 sand=.4 ..."""
import sys,json,struct,gzip,numpy as np,fast_simplification as fs
from scipy.spatial import cKDTree
raw=gzip.decompress(open(sys.argv[1],'rb').read());h=struct.unpack('<I',raw[:4])[0];J=json.loads(raw[4:4+h]);B=raw[4+h:]
K={a.split('=')[0]:float(a.split('=')[1]) for a in sys.argv[3:]}
W={'p':(3,2),'n':(3,1),'c':(3,1),'u':(2,2),'A':(4,1),'B':(3,1),'f':(1,1),'x':(4,2)};blob=bytearray();out=[]
def dec(o,n,w,b):
    if b==1:return np.cumsum(np.frombuffer(B,np.uint8,n*w,o).reshape(w,n),1,dtype=np.uint8).T.copy()
    d=np.frombuffer(B,np.uint8,n*w*2,o).reshape(w,2,n);d=d[:,0].astype(np.uint16)|(d[:,1].astype(np.uint16)<<8);return np.cumsum(d,1,dtype=np.uint16).T.copy()
def add(x):
    while len(blob)%4:blob.append(0)
    o=len(blob);blob.extend(x.tobytes());return o
def planar(x):
    x=x.T.copy();d=x.copy();d[:,1:]=x[:,1:]-x[:,:-1]
    return d if d.dtype==np.uint8 else np.ascontiguousarray(d).view(np.uint8).reshape(d.shape[0],-1,2).transpose(0,2,1).copy()
ks=lambda m:sorted(m['a'].values())+[len(B)]
for m in J:
    n=m['n'];A={}
    for k,o in m['a'].items():
        if k=='i':continue
        w,b=W[k]
        if k=='x':  # width from the space it takes
            nx=min(v for v in ks(m)+[q for mm in J for q in mm['a'].values()] if v>o);w=round((nx-o)/n/2-.0001) or 1
        A[k]=dec(o,n,w,b)
    z=np.frombuffer(B,np.uint8,m['i']*4,m['a']['i']).reshape(4,-1).T.copy().view(np.uint32).ravel();d=(z>>1).astype(np.int64)^-(z&1).astype(np.int64);f=np.cumsum(d)
    r=K.get(m['name'])
    if r:
        lo,hi=np.array(m['lo']),np.array(m['hi']);P=A['p']/65535*(hi-lo)+lo
        Pw,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);F=inv.ravel()[f].reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
        p2,f2=fs.simplify(Pw.astype(np.float32),F.astype(np.int32),target_reduction=1-r,agg=3)
        p2=np.clip(p2,lo,hi);dist,ix=cKDTree(P).query(p2,k=4);wt=1/np.maximum(dist,1e-6);wt/=wt.sum(1,keepdims=True);N={}
        for k,x in A.items():
            if k=='p':N[k]=np.round((p2-lo)/np.maximum(hi-lo,1e-9)*65535).astype(np.uint16);continue
            y=x[ix].astype(np.float64)
            N[k]=x[ix[:,0]] if k=='u' else np.round((y*wt[...,None]).sum(1)).astype(x.dtype)
        f=f2.ravel().astype(np.int64);_,first=np.unique(f,return_index=True);order=f[np.sort(first)];re=np.full(len(p2),-1,np.int64);re[order]=np.arange(len(order));f=re[f];A={k:x[order] for k,x in N.items()};print(m['name'],n,m['i']//3,'->',len(order),len(f)//3,'max move',dist[:,0].max().round(4))
    m2={k:m[k] for k in m if k not in('n','i','a')};m2.update(n=len(A['p']),i=len(f),a={})
    for k in m['a']:
        if k!='i':m2['a'][k]=add(planar(A[k]))
    d=np.diff(np.r_[0,f]);z=((d<<1)^(d>>63)).astype(np.uint32);m2['a']['i']=add(z.view(np.uint8).reshape(-1,4).T.copy());out.append(m2)
hh=json.dumps(out).encode();hh+=b' '*(-len(hh)%4);rw=struct.pack('<I',len(hh))+hh+bytes(blob);z=gzip.compress(rw,9);open(sys.argv[2],'wb').write(z);print(len(raw)//1024,'->',len(rw)//1024,'KB raw;',len(z)//1024,'KB')
