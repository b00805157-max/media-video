# 片尾大字：金色衬线、字距拉开、暗色外发光
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
F='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
W,H=720,360
def line(d,y,txt,size,sp):
    f=ImageFont.truetype(F,size); w=sum(d.textlength(c,font=f) for c in txt)+sp*(len(txt)-1); x=(W-w)/2
    for c in txt: d.text((x,y),c,font=f,fill=255); x+=d.textlength(c,font=f)+sp
mask=Image.new('L',(W,H),0); d=ImageDraw.Draw(mask)
line(d,50,"NO ONE CAN TOUCH",50,4); line(d,120,"MY CLAUDE.",78,8)
shadow=mask.filter(ImageFilter.GaussianBlur(14))
glow=mask.filter(ImageFilter.GaussianBlur(5))
g=np.linspace(0,1,H)[:,None]
gold=np.zeros((H,W,4),np.uint8)
gold[...,0]=(255-25*g).astype(np.uint8); gold[...,1]=(225-75*g).astype(np.uint8); gold[...,2]=(140-90*g).astype(np.uint8)
gold[...,3]=np.asarray(mask)
out=Image.new('RGBA',(W,H),(0,0,0,0))
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(shadow.point(lambda v:min(255,int(v*1.6)))); out.alpha_composite(sh)
gl=Image.new('RGBA',(W,H),(255,190,90,0)); gl.putalpha(glow.point(lambda v:int(v*0.8))); out.alpha_composite(gl)
out.alpha_composite(Image.fromarray(gold,'RGBA'))
out.save('title.png')
