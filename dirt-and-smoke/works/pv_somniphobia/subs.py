"""昔の映画の字幕。右端に縦書き・手書き・白。画面 1920x1080 固定。英語だけ下に小さく横書き。
(出す, 消す, 文字, 列0=右/1=その左, 効果)  効果 eat=下の字から喰われて消える / cry=にじんで流れる"""
import os,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H0=os.path.dirname(os.path.abspath(__file__)); Z=56; PITCH=61; X0=1782; COL=84; Y0=96; C={}
J=[(24.6,29.9,'灰と煙に',0,''),(26.7,29.9,'まみれた街で',1,''),(30.3,36.2,'眠れぬ夜が',0,''),(32.5,36.2,'また始まる',1,''),(36.8,42.1,'ガラスのような',0,''),(39.4,42.1,'微笑みの裏',1,''),(42.5,47.5,'壊れた心が',0,''),(44.6,47.5,'軋む音',1,''),
(65.1,68.4,'闇が君を喰らう',0,'eat'),(68.8,74.4,'もう一つの',0,''),(71.0,74.4,'私が笑う',1,''),(77.0,79.9,'汚れた夢の中で',0,''),(83.2,85.4,'偽りの顔が',0,''),(85.9,92.7,'本当の私を',0,''),
(114.6,120.0,'光を装う',0,''),(117.4,120.0,'影の群れ',1,''),(120.4,125.7,'正義も愛も',0,''),(122.8,125.7,'虚構に溶ける',1,''),(126.1,131.4,'手を伸ばしても',0,''),(129.2,131.4,'掴めない',1,''),(131.8,137.4,'現実が',0,''),(133.2,137.4,'遠ざかっていく',1,''),
(138.2,143.7,'赤い月が',0,''),(140.8,143.7,'微笑む夜',1,''),(144.2,147.1,'心臓が泣き出す',0,'cry'),(153.7,157.0,'夢が君を喰らう',0,'eat'),(157.4,163.1,'偽りの仮面の',0,''),(159.7,163.1,'姿で踊る',1,''),(163.4,168.6,'血の匂いが',0,''),(165.7,168.6,'花のように咲く',1,''),
(171.6,176.8,'もう一人の',0,''),(172.9,176.8,'私が呼ぶ',1,''),(199.8,205.5,'灰色の風が',0,''),(202.0,205.5,'吹き抜けて',1,''),(206.0,210.3,'罪を洗い流す',0,''),(210.7,216.0,'それでも',0,''),(212.8,216.0,'汚れは落ちない',1,''),(216.9,222.0,'だってそれが',0,''),(219.0,222.0,'私だから',1,''),
(225.0,228.5,'眠れぬ夜',0,''),(229.0,233.8,'仮面の奥で',0,''),(232.6,233.8,'泣く',1,'cry'),(252.0,257.9,'新しい私が',0,''),(258.3,263.2,'目を覚ます',0,'')]
EN=[(62.45,64.7,'Don’t close your eyes'),(74.8,76.9,'Dirt and Smoke'),(80.3,83.0,'Somnus Phobia'),(151.25,153.4,'Don’t close your eyes'),(168.9,171.4,'Somnus Phobia'),(222.6,224.7,'Dirt and Smoke'),(234.1,236.5,'Somnus Phobia'),(264.6,269.6,'Who is still there'),(270.0,274.1,'after I fall asleep?')]
def ss(a,b,t): x=min(max((t-a)/(b-a),0),1); return x*x*(3-2*x)
def font(n,z):
    if (n,z) not in C: C[n,z]=ImageFont.truetype({'K':H0+'/font/ZenKurenaido-sub.ttf','S':'/tmp/das_story_font.ttf'}[n],z)
    return C[n,z]
def glyph(c,i):                    # 手で書いたように、一文字ずつ少しだけ傾き・大きさが違う
    k=(c,i)
    if k not in C:
        r=np.random.default_rng(ord(c)*31+i).random(4); n=int(Z*1.6); a=Image.new('L',(n*2,n*2)); q=c in 'っゃゅょ'
        ImageDraw.Draw(a).text((n+(Z*.2 if q else 0),n-(Z*.2 if q else 0)),c,font=font('K',int(Z*2*(.97+.07*r[0]))),fill=255,anchor='mm',stroke_width=2,stroke_fill=255)
        C[k]=a.rotate((r[1]-.5)*5,Image.BICUBIC).resize((n,n),Image.LANCZOS)
    return C[k]
NS=np.asarray(Image.fromarray((np.random.default_rng(3).random((540,960))*255).astype(np.uint8)).resize((1920,1080),Image.BICUBIC),np.float32)[...,None]/255
def draw(f,t):
    act=[e for e in J if e[0]-.05<=t<e[1]]; en=[e for e in EN if e[0]-.05<=t<e[1]]
    if not(act or en): return f
    L=Image.new('L',(1920,1080)); k=int(t*12); w=np.random.default_rng(k).random(3); dx,dy=(w[0]-.5)*1.6,(w[1]-.5)*2.2       # フィルムの送りの揺れ
    for a,b,s,col,fx in act:
        al=ss(a-.05,a+.12,t)*(1-ss(b-.2,b,t))
        for j,c in enumerate(s):
            u=al; g=glyph(c,j)
            if fx=='eat': u*=1-ss(b-1.15+.13*(len(s)-1-j),b-.95+.13*(len(s)-1-j),t)
            if u<=.01: continue
            if u<1: g=g.point(lambda v:int(v*u))
            x=X0-col*COL+dx-g.width/2; y=Y0+PITCH*j+Z/2+dy-g.height/2; L.paste(255,(round(x),round(y)),g)
        if fx=='cry':
            q=ss(a+1.0 if b-a>2 else a+.3,b,t)
            if q>0:
                box=(X0-col*COL-50,Y0-20,X0-col*COL+50,min(1080,Y0+PITCH*len(s)+170)); m=np.asarray(L.crop(box),np.float32); cur=m.copy(); o=m.copy(); g=(np.random.default_rng(8).random(100)>.72)*.985
                for i in range(int(110*q)): cur=np.roll(cur,1,0)*g; cur[0]=0; np.maximum(o,cur*.6,out=o)
                L.paste(Image.fromarray(o.astype(np.uint8)),box[:2])
    if en:
        d=ImageDraw.Draw(L)
        for a,b,s in en:
            F=font('S',44); tr=3; x=960-(sum(F.getlength(c) for c in s)+tr*(len(s)-1))/2+dx; v=int(255*ss(a-.05,a+.15,t)*(1-ss(b-.2,b,t)))
            for c in s: d.text((x,985+dy),c,font=F,fill=v,anchor='ls'); x+=F.getlength(c)+tr
    m=np.asarray(L.filter(ImageFilter.GaussianBlur(.7)),np.float32)[...,None]/255; g=np.asarray(L.resize((480,270)).filter(ImageFilter.GaussianBlur(2.6)).resize((1920,1080),Image.BICUBIC),np.float32)[...,None]/255
    f=f*(1-np.clip(g*1.5,0,.62)); m=np.clip(m*(1.12-.3*NS),0,1)*(.95+.05*w[2]); return f*(1-m)+np.array((240,238,230),np.float32)*m
