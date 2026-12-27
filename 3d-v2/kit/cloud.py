"""The little cloud: one smooth body from soft balls. usage: python cloud.py"""
import numpy as np
from sculpt import Clay,mesh
from forms import put,flush,vn
import forms
c=Clay()
for x,y,z,r in[(0,0,0,.62),(-.58,-.10,.02,.46),(.60,-.08,.02,.48),(-.26,.32,-.05,.46),(.30,.40,-.05,.50),(-.98,-.20,0,.29),(1.03,-.20,0,.30),(.02,-.12,.26,.48),(-.40,-.16,.24,.34),(.44,-.16,.24,.35),(.02,.62,-.06,.33),(-.52,.22,.12,.30),(.62,.24,.10,.31),(.10,.16,.30,.40),(-.80,.02,.10,.27),(.86,.04,.12,.27),(.30,.66,-.02,.22),(-.24,.60,.0,.24)]:c.ell((x,y,z),(r,r*.92,r*.9),k=.045)
A,v,f,n=mesh(c,(-1.6,-1.0,-1.0),(1.6,1.3,1.1),h=.03,tris=9000)
v[:,1]=np.where(v[:,1]<-.34,-.34+(v[:,1]+.34)*.45,v[:,1]);n=vn(v,f)
put('cloud',v,f,np.c_[v[:,0],v[:,1]],np.ones((len(v),3)),n=n)
flush('../out/cloud.pkl')
