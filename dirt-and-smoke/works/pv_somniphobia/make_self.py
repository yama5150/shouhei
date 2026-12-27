"""pv_self_train / pv_self_close の仮版を、ちゃこの pv_fridge・pv_washroom・pv_train から合成する。ちゃこの絵が来たら差し替える。"""
import os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../assets/img/pv')+'/'
L=lambda n:Image.open(D+n+'.jpg').convert('L')
# 後ろ姿を切り抜く
f=L('pv_fridge').crop((640,90,1020,941)); m=Image.new('L',f.size); d=ImageDraw.Draw(m)
P=[(145,75),(170,46),(200,36),(230,46),(252,85),(260,130),(270,175),(276,200),(264,208),(290,217),(312,238),(323,300),(333,400),(337,480),(334,515),(327,522),(325,555),(313,575),(299,582),(296,630),(286,710),(284,851),(207,851),(198,640),(190,851),(114,851),(111,710),(102,630),(99,582),(92,580),(80,570),(73,545),(72,522),(62,512),(61,470),(67,380),(77,290),(86,238),(100,221),(127,209),(124,190),(133,150),(137,110)]
d.polygon(P,fill=255); l=np.asarray(f,np.float32); M=np.asarray(m.filter(ImageFilter.GaussianBlur(1.1)),np.float32)/255
up=np.arange(l.shape[0])[:,None]<462; M=np.where(up,M*np.clip((78-l)/26,0,1),M)
# 電車から人形を消す：左右の座席と窓で埋める
t=np.asarray(L('pv_train'),np.float32).copy(); y0,y1=345,675; x0,x1=782,888; w=x1-x0
a=t[y0:y1,x0-w:x0]; b=t[y0:y1,x1:x1+w]; q=np.linspace(0,1,w)[None]; q=q*q*(3-2*q); fill=a[:,::-1]*(1-q)+b[:,::-1]*q
t[y0:y1,x0:x1]=fill
# 立たせる（座席の手前、床に薄く映る）
s=.44; fw,fh=int(f.width*s),int(f.height*s); F=np.asarray(f.resize((fw,fh),Image.LANCZOS),np.float32); A=np.asarray(Image.fromarray((M*255).astype(np.uint8)).resize((fw,fh),Image.LANCZOS),np.float32)/255
X=835-fw//2; Y=700-fh; dk=1-.72*np.clip((np.arange(fh)-fh*.72)/(fh*.28),0,1)[:,None]**1.2
sh=Image.new('L',(t.shape[1],t.shape[0])); ImageDraw.Draw(sh).ellipse((770,680,900,722),fill=190); sh=np.asarray(sh.filter(ImageFilter.GaussianBlur(9)),np.float32)/255; t=t*(1-.8*sh)
R=min(110,t.shape[0]-700); rA=A[::-1][:R]*np.linspace(.45,0,R)[:,None]; t[700:700+R,X:X+fw]=t[700:700+R,X:X+fw]*(1-rA)+8*rA
G=F*1.25*dk; t[Y:Y+fh,X:X+fw]=t[Y:Y+fh,X:X+fw]*(1-A)+G*A
Image.fromarray(np.clip(t,0,255).astype(np.uint8)).convert('RGB').save(D+'pv_self_train.jpg',quality=93)
# すぐ目の前の後ろ頭
c=L('pv_washroom').crop((665,140,1035,348)); m=Image.new('L',c.size); d=ImageDraw.Draw(m)
d.polygon([(85,208),(90,180),(103,120),(112,85),(130,55),(155,38),(185,33),(213,40),(238,60),(255,90),(264,130),(276,180),(282,208)],fill=255)
z=(1672,941); I=np.asarray(c.resize(z,Image.LANCZOS),np.float32); K=np.asarray(m.resize(z,Image.LANCZOS).filter(ImageFilter.GaussianBlur(9)),np.float32)/255
rim=np.asarray(m.resize(z).filter(ImageFilter.GaussianBlur(30)),np.float32)/255
o=np.clip(I-6,0,120)*1.9*K+I*.10*rim*(1-K); o=o*np.clip(1.25-.55*np.arange(941)[:,None]/941,0,1.2)
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).convert('RGB').save(D+'pv_self_close.jpg',quality=93)
