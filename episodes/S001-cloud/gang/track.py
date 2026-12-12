import numpy as np, sys, json
from PIL import Image
from scipy import ndimage
res={}
for i in range(1,242):
    a=np.asarray(Image.open(f'frames/f{i:03d}.png').convert('RGB')).astype(int)
    R,G,B=a[...,0],a[...,1],a[...,2]
    m=(R>238)&(G>165)&(G<240)&(B>90)&(B<215)&(R-B>60)
    lab,n=ndimage.label(m)
    if n==0: continue
    sizes=ndimage.sum(m,lab,range(1,n+1)); k=int(np.argmax(sizes))+1
    if sizes[k-1]<150: continue
    ys,xs=np.where(lab==k)
    res[i]=(int((xs.min()+xs.max())/2),int((ys.min()+ys.max())/2),int(xs.max()-xs.min()),int(ys.max()-ys.min()),int(sizes[k-1]))
for i,v in res.items(): print(i, round((i-1)/24,2), v)
json.dump(res,open('track_raw.json','w'))
