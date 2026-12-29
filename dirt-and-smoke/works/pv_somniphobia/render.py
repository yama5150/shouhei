"""Somniphobia PV（1920x1080・4:50）。 python3 render.py out.mp4 作業フォルダ / --still 秒,.. out.png
現代の部屋（assets/img/pv/）は白黒、色があるのは火だけ。夢（姉妹の屋敷）がだんだん部屋に入ってくる。"""
import sys,os,subprocess,importlib.util,bisect,math
import numpy as np
from multiprocessing import Process
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from lyrics import LINES
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(HERE+'/../..')
sp=importlib.util.spec_from_file_location('st',R+'/works/story_20s/render.py'); st=importlib.util.module_from_spec(sp); sp.loader.exec_module(st)
ss=st.ss; W,H,FPS,DUR=1920,1080,24,289.97
st.font(40); import typo,subs; FT={}
def font(z):
    if z not in FT: FT[z]=ImageFont.truetype(st.FONT,z)
    return FT[z]
# 開始秒, 絵, (中心x,中心y,倍率) から → まで, 明るさ
S=[(0,'pv_ceiling',(.5,.45,1),(.5,.4,1.12),1.1),(9.1,'pv_phone',(.5,.45,1),(.5,.45,1.25),.9),(16.67,'pv_fridge',(.52,.45,1),(.56,.38,1.15),1),
(19.6,'city',(.5,.5,1),(.5,.42,1.1),.85),(24.29,'city',(.3,.3,1.5),(.38,.34,1.42),1),(26.55,'window',(.5,.45,1),(.5,.5,1.08),.75),(30.27,'pv_fridge',(.57,.3,1.5),(.57,.28,1.75),1),(32.4,'pv_ceiling',(.5,.4,1.3),(.5,.45,1.15),1.1),
(36.63,'comb',(.45,.4,1),(.4,.4,1.12),1),(39.45,'veil_hair',(.4,.4,1.1),(.55,.4,1.2),1),(42.27,'needle',(.5,.5,1),(.62,.42,1.3),1.1),
(47.69,'pv_washroom',(.5,.5,1),(.58,.38,1.5),1),(59.73,'pv_ceiling',(.5,.4,1.2),(.5,.4,1.3),1.1),(62.39,'eyes',(.62,.35,1),(.72,.35,1.35),1),(64.67,'veil_door',(.6,.4,1.25),(.6,.4,1),1.05),
(68.6,'mirrorY_base',(.72,.42,1.5),(.72,.42,1.6),1),(72.2,'mirrorY_smile',(.72,.42,1.6),(.72,.4,1.85),1),(74.6,'graveyard_night',(.4,.45,1),(.35,.4,1.15),1.2),(77,'hands_dirt',(.5,.45,1),(.5,.4,1.15),1),
(80.05,'covered_hall',(.5,.5,1),(.5,.52,1.5),1.2),(83.1,'mirrorY_veil',(.72,.4,1.4),(.74,.36,1.75),1),(85.6,'photo_sisters',(.45,.45,1),(.4,.3,2.3),1),
(92.91,'pv_self_train',(.5,.5,1),(.5,.48,1.06),1),(97.5,'pv_self_train',(.5,.45,1.6),(.5,.45,1.68),1),(101.8,'pv_self_train',(.5,.43,2.7),(.5,.43,2.8),1),(105.0,'pv_self_train',(.5,.45,4.2),(.5,.45,4.6),1.6),
(107.71,'corridor',(.5,.45,1),(.55,.45,1.2),1),(111.23,'nm_smoke',(.5,.5,1.1),(.5,.4,1.25),.8),(114.2,'pv_self_chair_1',(.5,.45,1),(.5,.33,1.45),.95),(120.2,'visitor_door',(.6,.45,1),(.68,.45,1.25),1.2),
(125.95,'mirrorY_reach',(.72,.45,1.3),(.74,.45,1.6),1),(129.1,'insert_empty_chair',(.55,.5,1),(.6,.5,1.15),.9),(131.61,'pv_box_1',(.5,.5,1),(.42,.35,1.4),.95),
(137.73,'mirror_moon',(.5,.4,1),(.65,.4,1.3),1.1),(143.93,'eyes',(.3,.4,1.15),(.3,.4,1.25),1),(147.25,'nm_lying',(.5,.45,1),(.6,.4,1.2),1),(151.2,'pv_box_2',(.42,.35,1.4),(.42,.3,1.6),.95),
(153.5,'veil_chair_night',(.5,.5,1),(.62,.45,1.2),1.1),(157.2,'pv_self_chair_2',(.5,.33,1.45),(.5,.3,1.7),.95),(160.3,'pv_box_2',(.42,.26,2.4),(.42,.24,2.7),1),(163.25,'flowers',(.5,.35,1),(.5,.45,1.15),2.1),
(168.7,'mirrorY_closer',(.72,.42,1.2),(.73,.4,1.9),1),(177.0,'pv_ash_room',(.5,.5,1),(.55,.5,1.15),1.15),(184.15,'pv_ash_room',(.75,.62,1.6),(.7,.6,1.5),1.2),(188.6,'pv_corridor',(.5,.5,1),(.515,.55,2.1),1.1),(196.2,'covered_hall',(.5,.5,1),(.5,.52,1.35),1.1),
(199.37,'city',(.65,.3,1.35),(.55,.35,1.25),1),(201.97,'chimney_smoke',(.5,.6,1),(.5,.55,1.12),.42),(205.79,'veil_kneel',(.5,.45,1),(.42,.4,1.2),1.25),(210.57,'hands_dirt',(.68,.42,1.5),(.68,.4,1.65),1.05),(216.3,'mirrorY_base',(.72,.42,1.3),(.72,.42,1.7),1),
(222.23,'pv_box_3',(.42,.35,1.4),(.42,.3,1.6),.95),(224.8,'pv_phone',(.5,.42,1.4),(.5,.42,1.6),.9),(228.7,'pv_self_chair_2',(.5,.33,1.45),(.5,.3,1.7),.95),(231.05,'pv_self_chair_3',(.5,.6,1.7),(.5,.64,2.3),1.25),(233.9,'pv_veil_corner',(.72,.45,1.5),(.74,.4,2.1),1.5),
(236.7,'mirrorY_empty',(.72,.47,1.62),(.72,.47,1.9),.9),(245.6,'soot_drawing',(.47,.5,1),(.47,.5,1.15),.95),(251.7,'record_heart_page',(.565,.72,3.1),(.505,.31,2.1),1.05),(258.2,'pv_morning',(.45,.5,1),(.72,.62,1.6),1),
(264.35,'pv_veil_corner',(.5,.5,1),(.68,.5,1.5),1.25),(269.7,'pv_veil_corner',(.78,.5,2.4),(.79,.53,3),1.25),(272.4,'insert_candle_out',(.5,.45,1),(.47,.42,1.12),.9),(274.35,'pv_box_4',(.5,.5,1),(.4,.5,1.5),.95),
(282.42,'pv_self_close',(.5,.5,1),(.5,.45,1.1),1.7),(283.05,'pv_ceiling',(.5,.4,1.12),(.5,.45,1),1)]
T=[s[0] for s in S]
# 夢（または壊れた姿）が一瞬ちらつく：秒, 絵, (x,y,倍率)
FL=[(7.0,'veil_door',(.6,.4,1)),(12.15,'graveyard_night',(.4,.45,1)),(18.23,'record_heart_page',(.505,.31,2.1)),(32.0,'veil_kneel',(.45,.4,1.1)),(35.19,'covered_hall',(.5,.5,1.2)),(52.9,'mirrorY_base',(.72,.42,1.7)),(60.87,'veil_door',(.6,.4,1.4)),
(99.9,'corridor',(.5,.45,1)),(119.15,'pv_self_chair_2',(.5,.335,1.4)),(135.35,'pv_box_2',(.42,.37,1.3)),(152.57,'pv_box_3',(.42,.31,1.55)),(159.19,'pv_self_chair_3',(.5,.31,1.62)),(192.95,'hall',(.5,.5,1)),(223.69,'pv_box_4',(.42,.4,1.4)),(280.45,'photo_sisters',(.4,.3,2))]
BL=[(5.0,.35),(9.0,.5),(35.9,.4),(47.6,.3),(59.7,.35),(61.6,.3),(64.6,.3),(107.6,.35),(137.65,.35),(151.15,.3),(177.0,.5),(188.55,.4),(199.3,.35),(245.1,.6),(258.2,.5)]   # まばたき：閉じきる秒, 長さ
OFF=[(97.35,97.6),(101.6,101.9),(104.75,105.1),(107.3,107.71),(243.7,245.5),(281.9,282.42)]                           # 真っ暗
IM={}
def im(n):
    if n not in IM:
        if n in('record_heart_page','pv_sheet'): IM[n]=(Image.open(f'{R}/assets/img/'+('pv/' if n=='pv_sheet' else '')+n+'.jpg').convert('RGB'),None)   # この2枚だけは色のまま
        elif n[:3]=='pv_':
            a=np.asarray(Image.open(f'{R}/assets/img/pv/{n}.jpg'),np.float32); l=st.lum(a) if hasattr(st,'lum') else a@np.array([.3,.59,.11],np.float32)
            m=np.clip((a[...,0]-a[...,2]-22)/30,0,1) if n in('pv_corridor','pv_veil_corner') else np.zeros_like(l)
            l=l[...,None]; IM[n]=(Image.fromarray(np.clip(l+(a-l)*m[...,None]*1.15,0,255).astype(np.uint8)),Image.fromarray((m*255).astype(np.uint8)) if m.any() else None)
        else: a=st.img(n); k=st.IM[n+'#']; IM[n]=(a,k if k.getextrema()[1]>40 else None)
    return IM[n]
def crop(n,c,t,sway=0):
    a,m=im(n); x,y,z=c; w=a.width/z; h=w*H/W
    if h>a.height: h=a.height; w=h*W/H
    cx=x*a.width+sway*w*.0022*math.sin(t*1.1); cy=y*a.height+sway*w*.0022*math.sin(t*.83+1)
    X=min(max(cx-w/2,0),a.width-w); Y=min(max(cy-h/2,0),a.height-h); b=(X,Y,X+w,Y+h)
    f=np.asarray(a.resize((W,H),Image.BICUBIC,box=b),np.float32)
    if m is not None: f=f*(1+st.flick(t)*np.asarray(m.resize((W//4,H//4),Image.BILINEAR,box=b).resize((W,H),Image.BILINEAR),np.float32)[...,None]/255)
    return f,b
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.55*np.clip(np.hypot((xx-W/2)/(W*.62),(yy-H/2)/(H*.72))-.45,0,1)**1.3)[...,None]
SH=(1-.5*np.clip((yy/H-.72)/.16,0,1))[...,None]
rng=np.random.default_rng(7); NO=[rng.normal(0,1,(H//2,W//2)).astype(np.float32).repeat(2,0).repeat(2,1)[...,None] for _ in range(5)]
AP=rng.random((420,6))
def ash(t,n):
    if n<=0: return 0
    a=Image.new('L',(W//2,H//2)); d=ImageDraw.Draw(a)
    for p in AP[:int(n)]:
        s=.03+.05*p[2]; y=((p[1]+t*s)%1.1-.05)*H/2; x=((p[0]+.02*math.sin(t*(.5+p[3])+p[4]*6)+t*.006)%1)*W/2; r=.6+1.7*p[5]**3; d.ellipse((x-r,y-r,x+r,y+r),fill=int(70+120*p[4]))
    return np.asarray(a.filter(ImageFilter.GaussianBlur(.8)).resize((W,H)),np.float32)[...,None]*.6
ASH={'city':120,'window':60,'pv_ash_room':380,'chimney_smoke':140,'covered_hall':60,'nm_smoke':180,'graveyard_night':50,'soot_drawing':120,'nm_lying':90,'mirrorY_empty':60,'pv_box_4':70}
def paste_src(f,b,src,box,al):     # 元画像の座標 box に src を重ねる
    X,Y,X2,Y2=b; k=W/(X2-X); x0,y0,x1,y1=[(box[0]-X)*k,(box[1]-Y)*k,(box[2]-X)*k,(box[3]-Y)*k]; w,h=int(x1-x0),int(y1-y0)
    lay=Image.new('L',(W,H)); ma=Image.new('L',(W,H)); s,m=src; lay.paste(s.resize((w,h),Image.BICUBIC),(int(x0),int(y0))); ma.paste(m.resize((w,h),Image.BILINEAR),(int(x0),int(y0)))
    m=np.asarray(ma,np.float32)[...,None]/255*al; return f*(1-m)+np.asarray(lay,np.float32)[...,None]*m
def girl():
    if 'g' not in IM:
        g=im('mirrorY_base')[0].crop((1026,250,1386,690)).convert('L').filter(ImageFilter.GaussianBlur(2.2)); w,h=g.size; y,x=np.mgrid[0:h,0:w]
        IM['g']=(g.point(lambda v:min(255,int(v*1.25+16))),Image.fromarray((255*np.clip(1.9-2*np.hypot((x-w/2)/(w/2),(y-h/2)/(h/2)),0,1)).astype(np.uint8)))
    return IM['g']
CELLS=[(640,0,880,166),(888,0,1148,166),(1156,0,1412,166),(1420,0,1672,166),(4,192,268,360),(534,192,744,360),(750,192,970,360),(1448,192,1672,360),(2,388,248,545),(258,388,484,545),(720,388,946,545),(952,388,1174,545),(1424,388,1672,545),(2,572,248,727),(490,572,718,727),(958,572,1182,727),(1192,572,1416,727),(2,755,374,915),(382,755,718,915),(726,755,1052,915),(334,0,632,166)]
def gallery(t):                    # スクロールして、最後の1枚だけ空いている
    if 'G' not in IM:
        a=im('pv_sheet')[0]; c=130; G=Image.new('RGB',(265,(c+5)*((len(CELLS)+1)//2)+8),(4,4,4))
        for j,(x0,y0,x1,y1) in enumerate(CELLS):
            h=y1-y0; m=(x0+x1)//2; G.paste(a.crop((m-h//2,y0,m-h//2+h,y1)).resize((c,c),Image.LANCZOS).point(lambda v:min(255,int(v*1.35))),(j%2*(c+5),j//2*(c+5)))
        IM['G']=G
    G=IM['G']; y=(G.height-561)*ss(225.1,227.9,t); return np.asarray(G.resize((265*2,561*2),Image.BICUBIC,box=(0,y,265,y+561)),np.float32)
def paste_rgb(f,b,A,mk,box,al):
    X,Y,X2,Y2=b; k=W/(X2-X); w,h=int((box[2]-box[0])*k),int((box[3]-box[1])*k); q=(int((box[0]-X)*k),int((box[1]-Y)*k)); c=Image.new('RGB',(W,H)); m=Image.new('L',(W,H))
    c.paste(Image.fromarray(A.astype(np.uint8)).resize((w,h),Image.BICUBIC),q); m.paste(mk.resize((w,h),Image.BILINEAR),q); m=np.asarray(m,np.float32)[...,None]/255*al; return f*(1-m)+np.asarray(c,np.float32)*m
CB=(1428,768,1668,903)             # 一覧の右下の、空いている枠
def ending(t):                     # 天井を見ている自分が、最後の1枚に収まる
    u=ss(284.0,286.6,t); w=240*(1672/240)**u; h=w*H/W; q=(1672-w)/1432; X=1428*q; Y=min(768*q,941-h); b=(X,Y,X+w,Y+h); a=im('pv_sheet')[0]; f=np.asarray(a.resize((W,H),Image.BICUBIC,box=b),np.float32)*(1.15-.93*ss(286.5,287.3,t))
    c=np.asarray(im('pv_ceiling')[0],np.float32); return paste_rgb(f,b,np.clip(c*1.15,0,255),Image.new('L',(240,135),255),CB,1),b
def eye():
    if 'e' not in IM:
        a=im('eyes')[0].convert('L'); w=265; h=561; cw=int(a.height*.8*w/h); e=a.crop((1335-cw//2,40,1335+cw//2,40+int(a.height*.8))).resize((w,h),Image.BICUBIC).point(lambda v:min(255,int(v*1.5+22)))
        p=im('pv_phone')[0].convert('L').crop((700,139,965,700)); IM['e']=(e,p.point(lambda v:255 if v>225 else 0).filter(ImageFilter.GaussianBlur(1.2)))
    return IM['e']
def watching(t):                   # スマホの中で、このPVが流れている。その中でも誰かがスマホで観ている。いちばん奥の目が、一段ずつ近づく
    w,h=530,1122
    if 'w0' not in IM: IM['w0']=im('pv_phone')[0].crop((610,0,1054,941)).resize((w,h),Image.LANCZOS); IM['w0'].paste((9,9,9),(int(86/444*w),int(134/941*h),int(360/444*w),int(707/941*h)),IM['w0'].convert('L').crop((int(86/444*w),int(134/941*h),int(360/444*w),int(707/941*h))).point(lambda v:255 if v>150 else 0)); IM['w1']=eye()[0].convert('RGB').resize((w,h),Image.BICUBIC)
    x0,y0,x1,y1=int(90/444*w),int(139/941*h),int(355/444*w),int(700/941*h); near=5-sum(t>=q for q in (14.1,14.55,15.0,15.45)); a=None
    for lv in range(5,0,-1):       # 奥から手前へ
        if lv>near: continue
        a2=IM['w1'].copy() if lv==near else IM['w0'].copy()
        if lv<near: a2.paste(a.resize((x1-x0,y1-y0),Image.LANCZOS),(x0,y0),eye()[1].resize((x1-x0,y1-y0)))
        d=ImageDraw.Draw(a2,'RGBA'); d.rectangle((0,h-150,w,h),fill=(0,0,0,120)); d.rounded_rectangle((36,h-72,w-36,h-66),3,fill=(255,255,255,70)); p=36+(w-72)*t/DUR; d.rounded_rectangle((36,h-72,p,h-66),3,fill=(240,240,240,255)); d.ellipse((p-9,h-78,p+9,h-60),fill=(245,245,245,255))
        d.text((38,h-112),f'0:{int(t):02d}',font=font(34),fill=(240,240,240,255),anchor='lm'); d.text((w-38,h-112),'4:50',font=font(34),fill=(200,200,200,255),anchor='rm'); a=a2
    return np.asarray(a,np.float32)
def pieces():                      # キービジュアルを、破れた紙片に分ける
    if 'pc' not in IM:
        a=Image.open(R+'/assets/img/keyvisual_poster_color.jpg').convert('RGB').resize((W,2880),Image.LANCZOS); g=np.random.default_rng(11); h=2880; sd=[((i+.5+(g.random()-.5)*.6)*W/4,(j+.5+(g.random()-.5)*.6)*h/7) for j in range(7) for i in range(4)]
        n=lambda z,k:np.asarray(Image.fromarray((np.random.default_rng(k).random((h//z+2,W//z+2))*255).astype(np.uint8)).resize((W,h),Image.BICUBIC),np.float32)/255-.5
        y,x=np.mgrid[0:h,0:W].astype(np.float32); x=x+n(90,1)*130+n(14,2)*26; y=y+n(90,3)*130+n(14,4)*26; D=np.stack([(x-u)**2+(y-v)**2 for u,v in sd]); lab=D.argmin(0); out=[]
        for k,(u,v) in enumerate(sd):
            if v<IM.get('pmin',430): continue
            m=Image.fromarray(((lab==k)*255).astype(np.uint8)); b=m.getbbox(); b=(max(0,b[0]-6),max(0,b[1]-6),min(W,b[2]+6),min(h,b[3]+6)); m=m.crop(b); q=m.filter(ImageFilter.MinFilter(9)); rim=np.asarray(m,np.float32)-np.asarray(q,np.float32)
            c0=np.asarray(a.crop(b),np.float32); al=np.asarray(m.filter(ImageFilter.GaussianBlur(.8))); cl=Image.fromarray(np.dstack([c0,np.asarray(m.filter(ImageFilter.MaxFilter(3)))]).astype(np.uint8),'RGBA'); c=c0; e=rim[...,None]/255*.5; c=c*(1-e)+np.array((196,180,158),np.float32)*e; out.append((v+260*(1-min(1,math.hypot(u-960,(v-1230)*.9)/520))*-1.6,b,Image.fromarray(np.dstack([c,al]).astype(np.uint8),'RGBA'),g.random(4),cl))
        out.sort(key=lambda p:-p[0]); IM['pc']=out
    return IM['pc']
def gather(f,t):                   # 灰に混じって紙片が舞い込み、拍ごとに貼りついて、眠っている顔になる
    P=pieces(); cam=1500-(1500-690)*ss(178,186.8,t); c=Image.fromarray(np.clip(f*(1-.8*ss(178.6,183,t)),0,255).astype(np.uint8)); z=1+.05*ss(185.5,188.6,t)
    for i,(_,b,sp,g,cl) in enumerate(P):
        ta=179.0+.37*(i//1)*7.4/(.37*(len(P)-1)); u=(t-(ta-1.25))/1.25
        if u<=0: continue
        u=min(u,1); k=1-u; k=k**1.7; w,h=sp.size; cx=(b[0]+b[2])/2+(g[0]-.5)*2600*k+math.sin(t*2.3+i)*60*k; cy=(b[1]+b[3])/2-cam-(500+700*g[1])*k; a=sp
        if u<1: s=1+.35*k; a=sp.resize((max(2,int(w*s*max(.25,abs(math.cos(k*5*g[2]))))),int(h*s)),Image.BILINEAR).rotate((g[3]-.5)*170*k,Image.BILINEAR,expand=True)
        else:
            j=max(0,1-(t-ta)/.12); cy+=j*5; v=ss(.05,.5,t-ta); a=cl if v>=1 else Image.blend(sp,cl,v)
        if cy+a.height/2<0 or cy-a.height/2>H: continue
        c.paste(a,(int(cx-a.width/2),int(cy-a.height/2)),a)
    o=np.asarray(c.resize((W,H),Image.BICUBIC,box=(W/2-W/2/z,H/2-H/2/z,W/2+W/2/z,H/2+H/2/z)) if z>1 else c,np.float32); return o
def breathe(f,b,t):                # 布団の中の誰かが、息をしている
    k=W/(b[2]-b[0]); cx,cy=(1130-b[0])*k,(560-b[1])*k; d=6*k*(.5+.5*math.sin((t-258)*1.9)); g=np.exp(-((xx-cx)/(300*k))**2-((yy-cy)/(130*k))**2)*d
    y=np.clip(yy+g,0,H-1.01); i=y.astype(np.int32); q=(y-i)[...,None]; j=xx.astype(np.int32); return f[i,j]*(1-q)+f[i+1,j]*q
def lids(o):
    if o>=.999: return 1
    if o<=.001: return 0
    c=H*.47; r=np.abs(yy-c)/(H*.78*o*np.sqrt(np.clip(1-((xx-W/2)/(W*.72))**2,.02,1))); return np.clip((1.06-r)/.22,0,1)[...,None]
def shot(t):
    i=bisect.bisect_right(T,t+1e-6)-1; a,n,c0,c1,br=S[i]; e=T[i+1] if i+1<len(T) else DUR; u=(t-a)/(e-a); u=u*u*(3-2*u)*.5+u*.5
    for q,m,c in FL:
        if q<=t<q+.125: return crop(m,c,t)[0]*1.05,m,None
    if a==283.05: f,b=ending(t); return f,n,b
    f,b=crop(n,[p+(r-p)*u for p,r in zip(c0,c1)],t,1); k=t-a
    if n=='eyes' and a>140: f,b=crop(n,(.3,.4,1.15+.1*u+.035*max(0,math.sin(k*2*math.pi/.74))**6),t)
    if n=='pv_washroom': f=paste_src(f,b,girl(),(985,150,1255,480),.86*ss(49.2,55.5,t)*(1-ss(58.9,59.5,t)))
    if n=='pv_phone':
        if t>220 or t>=13.12: k=W/(b[2]-b[0]); q=[int(v) for v in ((694-b[0])*k,(132-b[1])*k,(972-b[0])*k,(712-b[1])*k)]; g=f[max(0,q[1]):q[3],max(0,q[0]):q[2]]; g[(g>95).all(2)&~((np.arange(g.shape[1])[None]<9*k)|(np.arange(g.shape[1])[None]>g.shape[1]-6*k))]=9      # 画面の白が縁に残らないように
        if 13.0<=t<16.67: f=paste_rgb(f,b,watching(t),eye()[1],(700,139,965,700),ss(13.0,13.12,t))
        if t>220: f=paste_rgb(f,b,gallery(t),eye()[1],(700,139,965,700),1)
        f=f*(.93+.07*math.sin(t*31)*math.sin(t*7))
    if n=='pv_fridge': f=f*(.94+.06*math.sin(t*47)*math.sin(t*5.3))
    if n=='pv_self_train': f=f*(1-.55*(math.sin(t*13)*math.sin(t*3.1)>.86))
    if 177.6<t<188.6: f=gather(f*br,t)/br
    if n=='pv_morning': f=breathe(f,b,t)
    if 196.2<=t<197.7: g,_=crop('pv_corridor',(.515,.55,2.1),t); q=ss(196.2,197.7,t); f=g*(1-q)+f*q      # 部屋の廊下が、屋敷の廊下につながる
    if n=='insert_candle_out': br*=1-ss(273.4,274.3,t)
    return f*br,n,b
def text(f,s,z,y,al,col=(236,236,236),track=0,T0=None,t=0,end=1e9):
    F=font(z); w=F.getlength(s)+track*(len(s)-1); x=W/2-w/2; a=Image.new('L',(W,H)); d=ImageDraw.Draw(a)
    for j,c in enumerate(s):
        q=1 if T0 is None else ss(0,.32,t-T0[j]+.05)
        if q>0: d.text((x+F.getlength(s[:j])+track*j,y+(1-q)*7),c,font=F,fill=int(255*q),anchor='lm')
    y0,y1=int(max(0,y-z*1.3)),int(min(H,y+z*1.3)); a=a.crop((0,y0,W,y1))
    sh=np.asarray(a.filter(ImageFilter.GaussianBlur(9)),np.float32)[...,None]/255; m=np.asarray(a,np.float32)[...,None]/255*al; r=f[y0:y1]
    r=r*(1-np.clip(sh*1.5,0,.75)*al); r=r+np.array(col,np.float32)*sh*.16*al; f[y0:y1]=r*(1-m)+np.array(col,np.float32)*m; return f
ROW=[]
for i,(s,ts,e) in enumerate(LINES): ROW.append(1 if i and ROW[i-1]==0 and LINES[i-1][2]>ts[0]+.4 else 0)
def frame(i):
    t=i/FPS; f,n,b=shot(t); f=f*(1 if t>=283.05 else VG)
    a=ash(t,ASH.get(n,0))
    f=f+a
    if not(195<t<199): f=typo.draw(f,t,b,im(n)[0].width); f=subs.draw(f,t)
    o=1.0
    if t<2.4: o=ss(.5,2.2,t)
    for c,d in BL:
        if abs(t-c)<d: o=min(o,ss(.12,1,abs(t-c)/d))
    f=f*lids(o)
    for a,b in OFF:
        if a<=t<b: f=f*0
    k=ss(20.1,21.3,t)*(1-ss(23.2,24.1,t))
    if k>0: f=text(f,'Somniphobia',118,H*.46,k,track=16)
    k=1-ss(289.1,289.9,t); q=ss(286.7,287.5,t)*k
    if q>0: f=text(f,'Somniphobia',118,H*.43,q,track=16); f=text(f,'shou.5150',46,H*.56,ss(286.9,287.7,t)*k,track=8); f=text(f,'DIRT AND SMOKE 主題歌',34,H*.635,ss(287.0,287.8,t)*k*.75,track=6)
    f=f*k+NO[i*3%5]*3.6
    return np.clip(f,0,255).astype(np.uint8)
def part(a,b,o):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-b:v','2300k','-maxrate','6M','-bufsize','12M','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    if sys.argv[1]=='--still':
        ts=[float(x) for x in sys.argv[2].split(',')]; s=Image.new('RGB',(5*384,-(-len(ts)//5)*216))
        for k,t in enumerate(ts): s.paste(Image.fromarray(frame(round(t*FPS))).resize((384,216)),(k%5*384,k//5*216))
        s.save(sys.argv[3]); sys.exit()
    N=int(DUR*FPS); tmp=sys.argv[2]; q=[N*k//4 for k in range(5)]; fs=[f'{tmp}/v{k}.mp4' for k in range(4)]
    P=[Process(target=part,args=(q[k],q[k+1],fs[k])) for k in range(4)]; [p.start() for p in P]; [p.join() for p in P]; assert all(p.exitcode==0 for p in P)
    open(tmp+'/v.txt','w').write(''.join(f"file '{f}'\n" for f in fs))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',tmp+'/v.txt','-i',R+'/assets/audio/somniphobia.mp3','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[1]],check=True)
