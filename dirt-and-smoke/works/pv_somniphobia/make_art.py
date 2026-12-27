"""サムネ（1920x1080）とジャケット（2000x2000）。題字は一度切れて、赤い糸で縫い合わせた文字。"""
import numpy as np,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import render as R
OUT=R.HERE+'/art/'; KV=Image.open(R.R+'/assets/img/keyvisual_poster_color.jpg').convert('RGB')
def F(z): return ImageFont.truetype(R.st.FONT,z)
def title(im,s,z,cx,cy,track,cut=.02,seed=3):
    W,H=im.size; k=2; f=F(z*k); w=sum(f.getlength(c) for c in s)+track*k*(len(s)-1); m=Image.new('L',(W*k,H*k)); d=ImageDraw.Draw(m); x=cx*k-w/2
    for c in s: d.text((x,cy*k),c,font=f,fill=255,anchor='lm',stroke_width=max(1,int(z*k*.006)),stroke_fill=255); x+=f.getlength(c)+track*k
    a=np.asarray(m,np.float32)/255; x0=cx*k-w/2; yy,xx=np.mgrid[0:H*k,0:W*k].astype(np.float32); line=(cy+z*cut)*k-(xx-cx*k)*.045+np.sin(xx/(z*k*.55))*z*k*.012
    sh=int(z*k*.055); up=np.roll(a,-sh//2,1)*(yy<line-z*k*.012); lo=np.roll(np.roll(a,sh//2,1),int(z*k*.012),0)*(yy>line+z*k*.012); a=np.maximum(up,lo)
    m=Image.fromarray((a*255).astype(np.uint8)).resize((W,H),Image.LANCZOS); g=np.asarray(m.filter(ImageFilter.GaussianBlur(z*.16)),np.float32)[...,None]/255; A=np.asarray(m,np.float32)[...,None]/255
    o=np.asarray(im,np.float32); o=o*(1-np.clip(g*1.5,0,.78)); o=o*(1-A)+np.array((240,234,224),np.float32)*A
    t=Image.new('RGBA',(W*k,H*k)); d=ImageDraw.Draw(t); rg=np.random.default_rng(seed); L=lambda x:(cy+z*cut)*k-(x-cx*k)*.045+math.sin(x/(z*k*.55))*z*k*.012; th=max(2,int(z*k*.018)); x=x0-z*k*.12; pts=[]
    while x<x0+w+z*k*.12:
        y=L(x); h=z*k*(.085+.03*rg.random()); s1=(rg.random()-.5)*z*k*.05
        d.line((x-s1,y-h,x+s1,y+h),fill=(20,4,6,170),width=th+4); d.line((x-s1,y-h,x+s1,y+h),fill=(164,22,30,255),width=th); d.ellipse((x-s1-th*.8,y-h-th*.8,x-s1+th*.8,y-h+th*.8),fill=(120,12,20,255)); d.ellipse((x+s1-th*.8,y+h-th*.8,x+s1+th*.8,y+h+th*.8),fill=(120,12,20,255)); x+=z*k*(.155+.04*rg.random())
    xs=np.arange(x0-z*k*.2,x0+w+z*k*.2,6); d.line([(v,L(v)) for v in xs],fill=(140,18,26,255),width=max(2,th//2))
    e=x0+w+z*k*.2; q=[(e+u*z*k*.9,L(e)+math.sin(u*4.2)*z*k*.16+u*u*z*k*.5) for u in np.linspace(0,1,40)]; d.line(q,fill=(140,18,26,255),width=max(2,th//2),joint='curve')
    t=t.resize((W,H),Image.LANCZOS); im=Image.fromarray(np.clip(o,0,255).astype(np.uint8)); im.paste(t,(0,0),t); return im
def small(im,s,z,x,y,tr,al=1,anchor='m'):
    f=F(z); w=sum(f.getlength(c) for c in s)+tr*(len(s)-1); x=x-w/2 if anchor=='m' else x; l=Image.new('L',im.size); d=ImageDraw.Draw(l)
    for c in s: d.text((x,y),c,font=f,fill=int(255*al),anchor='lm'); x+=f.getlength(c)+tr
    b=l.filter(ImageFilter.GaussianBlur(z*.35)); im.paste((0,0,0),(0,0),b.point(lambda v:min(230,v*3))); im.paste((232,226,216),(0,0),l); return im
def vig(im,a=.6,bottom=0,p0=.55):
    W,H=im.size; y,x=np.mgrid[0:H,0:W].astype(np.float32); v=1-a*np.clip(np.hypot((x-W/2)/(W*.62),(y-H/2)/(H*.62))-.45,0,1)
    if bottom: v*=1-bottom*np.clip((y/H-p0)/(1-p0),0,1)**1.2
    return Image.fromarray(np.clip(np.asarray(im,np.float32)*v[...,None],0,255).astype(np.uint8))
def sharp(im): return im.filter(ImageFilter.UnsharpMask(2,70,2))
# サムネA：つぎはぎの顔
a=sharp(KV.crop((0,452,1024,1028)).resize((1920,1080),Image.LANCZOS)); a=ImageEnhance.Brightness(a).enhance(1.3); a=vig(a,.55,.75,.5); a=title(a,'Somniphobia',205,960,915,12); a=small(a,'shou.5150',42,1430,1030,12); a.save(OUT+'thumb_A.jpg',quality=93)
# サムネB：このPVを観ている目
R.S; f=R.frame(int(14.8*24)); b=Image.fromarray(f).crop((330,130,1590,839)).resize((1920,1080),Image.LANCZOS); b=ImageEnhance.Contrast(ImageEnhance.Brightness(b).enhance(1.55)).enhance(1.1); b=vig(b,.5); b=title(b,'Somniphobia',205,960,900,12); b=small(b,'shou.5150',42,1430,1022,12); b.save(OUT+'thumb_B.jpg',quality=93)
# ジャケットA：カラー
c=sharp(KV.crop((0,190,1024,1214)).resize((2000,2000),Image.LANCZOS)); c=ImageEnhance.Brightness(c).enhance(1.22); c=vig(c,.55,.72,.62); c=title(c,'Somniphobia',240,1000,1700,12); c=small(c,'shou.5150',54,1560,1880,16); c.save(OUT+'jacket_A.jpg',quality=93)
# ジャケットB：白黒、赤い糸と火だけ色
k=KV.crop((0,512,1024,1536)); n=np.asarray(k,np.float32); l=(n@np.array([.3,.59,.11],np.float32))[...,None]; r,g,bb=n[...,0],n[...,1],n[...,2]
red=np.clip((r-np.maximum(g,bb)*1.0-34)/30,0,1)*np.clip((60-np.abs(g-bb))/30,0,1)*(g<r*.5); fire=((r>205)&(g>115)&(r-bb>70)); fire=np.asarray(Image.fromarray((fire*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(20)),np.float32)/255*3*np.clip((r-bb-25)/40,0,1); M=np.clip(np.maximum(np.asarray(Image.fromarray((red*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)),np.float32)/255,fire),0,1)[...,None]
e=l*1.05+(n-l*1.05)*M*1.15; e=sharp(Image.fromarray(np.clip(e*1.2,0,255).astype(np.uint8)).resize((2000,2000),Image.LANCZOS)); e=vig(e,.5); e=title(e,'Somniphobia',240,1000,1010,12); e=small(e,'shou.5150',54,1000,1880,18); e.save(OUT+'jacket_B.jpg',quality=93)
s=Image.new('RGB',(1920,540+960)); s.paste(a.resize((960,540)),(0,0)); s.paste(b.resize((960,540)),(960,0)); s.paste(c.resize((960,960)),(0,540)); s.paste(e.resize((960,960)),(960,540)); import sys; s.save(sys.argv[1])
