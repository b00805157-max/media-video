# Claude 图标小精灵：橘色圆角方块 + 白色星芒 + 外发光
from PIL import Image, ImageDraw, ImageFilter
import math, random
S=512; pad=96; W=S+2*pad
im=Image.new('RGBA',(W,W),(0,0,0,0))
glow=Image.new('RGBA',(W,W),(0,0,0,0)); g=ImageDraw.Draw(glow)
g.rounded_rectangle([pad-20,pad-20,pad+S+20,pad+S+20],140,fill=(255,150,90,170))
glow=glow.filter(ImageFilter.GaussianBlur(40)); im.alpha_composite(glow)
d=ImageDraw.Draw(im)
d.rounded_rectangle([pad,pad,pad+S,pad+S],120,fill=(217,119,87,255))
c=pad+S/2; random.seed(7)
n=12
for k in range(n):
    a=2*math.pi*k/n+0.13; L=S*random.uniform(0.30,0.40); w=S*0.042
    tip=(c+L*math.cos(a),c+L*math.sin(a))
    pa=a+math.pi/2
    b1=(c+w*math.cos(pa),c+w*math.sin(pa)); b2=(c-w*math.cos(pa),c-w*math.sin(pa))
    m=(c+L*0.85*math.cos(a),c+L*0.85*math.sin(a))
    d.polygon([b1,(m[0]+w*0.7*math.cos(pa),m[1]+w*0.7*math.sin(pa)),tip,(m[0]-w*0.7*math.cos(pa),m[1]-w*0.7*math.sin(pa)),b2],fill=(255,255,255,255))
d.ellipse([c-S*0.07,c-S*0.07,c+S*0.07,c+S*0.07],fill=(255,255,255,255))
im.save('claude_sprite.png')
im.resize((180,180)).save('/tmp/claude-0/s/002010975678/scratchpad/logo_prev.png')
