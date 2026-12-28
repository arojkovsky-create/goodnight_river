"""pickle without baked light -> packed .bin. usage: tobin.py in.pkl out.bin"""
import sys,pickle,os,subprocess,numpy as np
from sculpt import Glb
D=pickle.load(open(sys.argv[1],'rb'));g=Glb()
for k,o in D.items():
    if k[0]!='_':g.add(k,o['v'],o['f'],o['n'],C=np.clip(o['c'],0,1),FL=o['c']*0,F=o['fur'],uv=o['uv'])
t=sys.argv[2]+'.glb';g.save(t);subprocess.check_call([sys.executable,os.path.dirname(os.path.abspath(__file__))+'/pack.py',t,sys.argv[2]]);os.remove(t)
