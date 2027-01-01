import sys, numpy as np, json
from PIL import Image
from bp3d import R
d=np.load(R/f'work/labels_{sys.argv[1]}.npz'); L=d['L']; h=float(d['h']); P=json.load(open(R/'data/parts.json'))['parts']
lut=np.zeros((65536,3),np.uint8); lut[65534]=(150,110,95)
for p in P: lut[p['index']]=[int(p['colour'][i:i+2],16) for i in (1,3,5)]
g=lambda v:int(v/h)
ims=[lut[L[:,:,g(130)].T], lut[L[:,g(60),::-1].T], lut[L[:,g(120),::-1].T], lut[L[g(92),:,::-1].T]]
H=max(i.shape[0] for i in ims); c=np.concatenate([np.pad(i,((0,H-i.shape[0]),(0,8),(0,0))) for i in ims],1); k=max(1,round(2.5*h)); Image.fromarray(c).resize((c.shape[1]*k,c.shape[0]*k),0).save(sys.argv[2])
