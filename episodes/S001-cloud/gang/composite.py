# 把发光小精灵替换为 Claude 图标精灵（按逐帧追踪的位置贴图）
import json, math, numpy as np
from PIL import Image
r={int(k):v for k,v in json.load(open('track_raw.json')).items()}
spr=Image.open('claude_sprite.png')
def runs(a,b):
    ks=[k for k in range(a,b+1) if k in r]; return ks
segs=[(7,33,1,0),(34,49,0,1),(156,221,0,0)]
import os; os.makedirs('frames_out',exist_ok=True)
pos={}
for a,b,fi,fo in segs:
    ks=runs(a,b)
    xs=np.interp(range(a,b+1),ks,[r[k][0] for k in ks]); ys=np.interp(range(a,b+1),ks,[r[k][1] for k in ks])
    ss=np.interp(range(a,b+1),ks,[max(r[k][2],r[k][3]) for k in ks])
    k5=np.ones(5)/5
    sm=lambda v:np.convolve(np.pad(v,2,mode='edge'),k5,'valid')
    xs,ys,ss=sm(xs),sm(ys),sm(ss)
    for j,f in enumerate(range(a,b+1)):
        al=min(1,(j+1)/4 if fi else 1,(b-f+1)/4 if fo else 1)
        pos[f]=(xs[j],ys[j],ss[j],al)
for f in range(1,242):
    im=Image.open(f'frames/f{f:03d}.png').convert('RGBA')
    if f in pos:
        x,y,s,al=pos[f]; size=int(max(60,s)*1.2/0.727)
        sp=spr.resize((size,size),Image.LANCZOS)
        if al<1: sp.putalpha(sp.getchannel('A').point(lambda v:int(v*al)))
        im.alpha_composite(sp,(int(x-size/2),int(y-size/2)))
    im.convert('RGB').save(f'frames_out/f{f:03d}.png')
