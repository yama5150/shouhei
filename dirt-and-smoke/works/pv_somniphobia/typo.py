"""歌詞を字幕ではなく場面の中に置く。座標は元画像と同じ 1672x941。at=1 はカメラと一緒に動く（壁・鏡・写真に書いてある）、0 は画面に固定。"""
import math,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from lyrics import LINES
H0=os.path.dirname(os.path.abspath(__file__)); Q=1.4; LW,LH=int(1672*Q),int(941*Q)
FP={'K':H0+'/font/ZenKurenaido-sub.ttf','B':H0+'/font/YujiBoku-sub.ttf','S':'/tmp/das_story_font.ttf'}; FC={};SPC={}
def ss(a,b,t): x=min(max((t-a)/(b-a),0),1); return x*x*(3-2*x)
def F(f,z):
    k=(f,z)
    if k not in FC: FC[k]=ImageFont.truetype(FP[f],int(z*Q))
    return FC[k]
def sprite(c,f,z,flip):
    k=(c,f,z,flip)
    if k not in SPC:
        n=int(z*Q*1.7); a=Image.new('L',(n,n)); ImageDraw.Draw(a).text((n/2,n/2),c,font=F(f,z),fill=255,anchor='mm')
        SPC[k]=a.transpose(Image.FLIP_LEFT_RIGHT) if flip else a
    return SPC[k]
def times(txt,t0):
    c=[(abs(ts[s.index(txt)]-t0),ts[s.index(txt):s.index(txt)+len(txt)]) for s,ts,e in LINES if txt in s]; return min(c)[1]
rg=np.random.default_rng(5); RN=rg.random((40,6))
def nz(s,seed):
    r=np.random.default_rng(seed).random((LH//s+2,LW//s+2)).astype(np.float32); return np.asarray(Image.fromarray((r*255).astype(np.uint8)).resize((LW,LH),Image.BICUBIC),np.float32)/255
N1,N2=nz(3,1),nz(40,2); CX=np.asarray(Image.fromarray((np.random.default_rng(9).random((1,LW//9))*255).astype(np.uint8)).resize((LW,1),Image.BICUBIC),np.float32)/255
# 出す, 消す, 文字, 動き, 質感, 字, 大きさ, x, y, 送り, 縦h/v, at, その他
E=[(24.6,26.5,'灰と煙に','smoke','light','S',140,560,190,190,'h',1,{}),(26.7,30.2,'まみれた街で','write','wet','K',150,836,400,175,'h',0,{}),
(30.3,32.3,'眠れぬ夜が','','light','S',84,1270,100,98,'v',1,{}),(32.5,35.6,'また始まる','','dim','S',130,836,430,200,'h',1,{}),
(36.8,39.4,'ガラスのような','crack','light','S',92,1500,120,112,'v',0,{}),(39.4,42.2,'微笑みの裏','crack','light','S',116,1440,190,136,'v',0,{'flip':4}),
(42.5,47.5,'壊れた心が軋む音','shake','light','S',104,836,690,165,'h',0,{'slope':-.09}),
(48.5,59.4,'鏡の中の','write','fog','K',60,528,130,58,'h',1,{}),(51.5,59.4,'私が言う','write','fog','K',60,528,200,58,'h',1,{}),(54.2,59.4,'「綺麗','write','fog','K',60,508,280,58,'h',1,{}),(55.6,59.4,'なのは','write','fog','K',60,528,345,58,'h',1,{}),(56.9,59.4,'殻だけ」','write','fog','K',60,528,410,54,'h',1,{}),
(62.45,64.75,'Don’t close','','light','S',170,836,290,0,'h',0,{}),(63.8,64.75,'your eyes','','light','S',170,836,680,0,'h',0,{}),
(65.1,68.55,'闇が君を喰らう','eat','light','S',150,836,480,205,'h',0,{'to':(860,190),'eat':67.5}),(68.8,74.5,'もう一つの私が笑う','mirror','light','S',88,836,740,118,'h',0,{}),
(74.8,76.95,'Dirt and Smoke','smoke','light','S',190,836,520,0,'h',0,{}),(77.0,80,'汚れた夢の中で','','soot','B',112,850,110,120,'v',0,{}),
(80.3,83.05,'Somnus Phobia','','floor','S',150,836,520,0,'h',0,{}),(83.2,85.55,'偽りの顔が','slice','light','S',150,836,770,210,'h',0,{}),
(85.9,92.8,'本当の私を','shake','scratch','B',150,836,800,215,'h',0,{}),(90.0,92.85,'殺す','','ink','B',90,720,158,88,'v',1,{}),
(114.6,120.1,'光を装う','','light','S',92,615,130,112,'v',1,{}),(117.4,120.1,'影の群れ','','shadow','S',100,1040,130,112,'v',1,{}),
(120.4,125.85,'正義も愛も','','melt','S',120,520,250,150,'h',0,{'melt':123.6}),(122.8,125.85,'虚構に溶ける','','melt','S',120,560,460,150,'h',0,{'melt':123.9}),
(126.1,129.0,'手を伸ばしても','reach','light','K',120,836,770,170,'h',0,{}),(129.2,131.55,'掴めない','drift','light','S',150,836,360,210,'h',0,{}),
(131.8,137.6,'現実が遠ざかっていく','recede','light','S',190,150,700,0,'h',0,{}),(138.2,143.8,'赤い月が微笑む夜','arc','light','S',112,836,790,175,'h',0,{}),
(144.2,147.15,'心臓が泣き出す','','melt','S',130,836,640,180,'h',0,{'melt':144.8}),(151.25,153.45,'Don’t close your eyes','tile','light','S',104,836,470,0,'h',0,{}),
(153.7,157.15,'夢が君を喰らう','eat','light','S',140,836,600,195,'h',0,{'to':(1270,190),'eat':156.1}),(157.4,160.25,'偽りの','','shadow','S',100,610,130,112,'v',1,{}),(158.9,160.25,'仮面の','','shadow','S',100,1050,130,112,'v',1,{}),
(160.3,163.2,'偽りの仮面の姿で踊る','ring','light','S',120,770,470,0,'h',0,{}),(163.4,168.65,'血の匂いが','bloom','light','B',140,640,300,175,'h',0,{}),(165.7,168.65,'花のように咲く','bloom','light','B',140,900,560,175,'h',0,{}),
(168.9,171.5,'Somnus Phobia','slice','light','S',150,836,770,0,'h',0,{}),(171.6,176.9,'もう一人の私が呼ぶ','echo','light','S',92,836,770,135,'h',0,{}),
(199.8,201.95,'灰色の風が','wind','light','S',160,836,300,215,'h',0,{}),(202.0,205.7,'吹き抜けて','wind','light','S',160,836,330,215,'h',0,{}),
(206,210.5,'罪を洗い流す','','melt','S',140,836,300,190,'h',0,{'melt':207.0}),(210.7,216.25,'それでも','','soot','B',120,1510,150,130,'v',0,{}),(212.8,216.25,'汚れは落ちない','','soot','B',120,1330,90,122,'v',0,{}),
(216.9,222.1,'だってそれが私だから','','light','S',80,836,800,118,'h',0,{}),(222.6,224.75,'Dirt and Smoke','smoke','light','S',190,836,700,0,'h',0,{}),(225,228.65,'眠れぬ夜','','light','S',120,1420,190,155,'v',0,{}),
(229,231,'仮面の','','shadow','S',100,610,130,112,'v',1,{}),(231.2,233.85,'奥で','','melt','S',140,330,240,165,'v',0,{'melt':231.6}),(232.6,233.85,'泣く','','melt','S',140,1370,240,165,'v',0,{'melt':232.7}),
(234.1,236.6,'Somnus Phobia','slice','light','S',150,700,790,0,'h',0,{}),(236.9,243.65,'心の闇が','mirror','purple','S',108,640,400,112,'h',0,{}),(239.6,243.65,'本当の私','mirror','purple','S',108,1050,640,112,'h',0,{}),
(246.2,251.6,'灰と煙の中で','write','soot','B',110,786,800,128,'h',1,{}),(252,258,'新しい私が','','light','S',116,230,190,140,'v',0,{}),(258.3,263.4,'目を覚ます','wake','light','S',130,836,770,190,'h',0,{}),
(264.6,269.65,'Who','','light','S',96,640,250,0,'h',1,{}),(265.3,269.65,'is','','light','S',96,790,340,0,'h',1,{}),(265.9,269.65,'still','','light','S',96,910,430,0,'h',1,{}),(267,269.65,'there','','light','S',96,1040,530,0,'h',1,{}),
(270,272.35,'after I','','light','S',130,440,250,0,'h',0,{}),(271.6,272.35,'fall','fall','light','S',130,440,420,0,'h',0,{}),(272.4,274.2,'asleep?','smoke','light','S',130,1180,330,0,'h',0,{})]
KEEP=('fog','ink','purple'); E=[e for e in E if e[4] in KEEP or e[2]=='灰と煙の中で']     # ふつうの歌詞は subs.py の字幕。場面の中に残すのは、鏡・消された顔・壁の絵だけ
E=[(*e[:6],{108:84,110:84}.get(e[6],e[6]),*e[7:9],{112:88,128:98}.get(e[9],e[9]),*e[10:]) for e in E]
PRE=[]
for e in E:
    t0,t1,s,mv,mat,f,z,x,y,p,d,at,o=e; ts=times(s,t0); P=[]
    if p==0:
        if not os.path.exists(FP['S']):
            import render
        w=F(f,z).getlength(s)/Q+z*.06*(len(s)-1); P=[(x-w/2+(F(f,z).getlength(s[:j])+F(f,z).getlength(c)/2)/Q+z*.06*j,y) for j,c in enumerate(s)]
    elif d=='v': P=[(x,y+p*j+z/2) for j in range(len(s))]
    else:
        st=x-p*(len(s)-1)/2 if mat!='fog' else x; P=[(st+p*j,y+o.get('slope',0)*p*(j-len(s)/2)) for j in range(len(s))]
    PRE.append((ts,P))
def layer(e,ts,P,t):
    t0,t1,s,mv,mat,f,z,x,y,p,d,at,o=e; L=Image.new('L',(LW,LH)); n=len(s); out=1-ss(t1-.35,t1,t) if mat!='shadow' else 1
    def put(c,X,Y,sc=1,rot=0,al=1,bl=0,flip=False):
        if al<=.01 or c==' ' or sc<.03: return
        a=sprite(c,f,z,flip)
        if sc!=1: a=a.resize((max(2,int(a.width*sc)),)*2,Image.BILINEAR)
        if rot: a=a.rotate(rot,Image.BICUBIC)
        if bl>.4: a=a.filter(ImageFilter.GaussianBlur(bl*Q))
        if al<1: a=a.point(lambda v:int(v*al))
        q=(int(X*Q-a.width/2),int(Y*Q-a.height/2)); L.paste(255,(*q,q[0]+a.width,q[1]+a.height),a)
    for j,c in enumerate(s):
        age=t-ts[j]; X,Y=P[j]; r=RN[j]; al=ss(-.04,.3,age)*out
        if mv=='tile': continue
        if mv!='ring' and age<-.04: continue
        sc,rot,bl=1,0,0; fl=o.get('flip')==j
        if mv=='smoke': bl=9*(1-ss(0,.7,age))+8*ss(t1-.9,t1,t); Y-=age*7; X+=math.sin(age*1.3+j)*5; al=ss(0,.6,age)*out
        elif mv=='shake': k=1+2*(s=='壊れた心が軋む音')*ss(44.6,45.6,t); X+=math.sin(t*37+j*5)*1.1*k; Y+=math.sin(t*43+j*3)*1.5*k; rot=(r[0]-.5)*9+math.sin(t*29+j*7)*1.3*k
        elif mv=='eat':
            u=ss(0,1,(t-o['eat']-.09*(n-1-j))/.7); u=u*u; X+=(o['to'][0]-X)*u; Y+=(o['to'][1]-Y)*u; sc=1-u; rot=u*90*(r[1]-.5)
        elif mv=='bloom': u=ss(0,.9,age); sc=.25+.75*u+.03*age; bl=14*(1-u); rot=(1-u)*50*(r[0]-.5)+(r[1]-.5)*8; Y+=(r[2]-.5)*34; al=ss(0,.5,age)*out
        elif mv=='wind':
            u=max(0,t-(t1-1.1)-.07*(n-1-j)); X+=u*u*1500*(.6+r[0])+math.sin(t*3+j)*3; Y-=u*u*300*r[1]; rot=-u*80*r[2]; bl=u*14; al*=1-ss(.3,.9,u); X+=-(1-ss(0,.4,age))*70
        elif mv=='reach': sc=1; Y-=ss(0,1.6,age)*26*(j/n); rot=-3
        elif mv=='drift': u=max(0,age)**1.5*24; X+=(j-(n-1)/2)*u*.9; Y-=u*(.5+r[0]); rot=u*.14*(r[1]-.5)*2; al*=1-.35*ss(.8,2,age)
        elif mv=='recede':
            q=.86**(j+max(0,t-ts[0])*.42); X=1330-1180*q; Y=300+430*q; sc=q*1.05; al*=.35+.65*min(1,q*1.6)
        elif mv=='arc': v=(j-(n-1)/2)/((n-1)/2); Y-=v*v*190; rot=v*17
        elif mv=='fall': u=max(0,age-.1); Y+=u*u*520; rot=-u*24*(j-1.5)
        elif mv=='wake': bl=16*(1-ss(0,1.3,age)); al=ss(0,.9,age)*out
        elif mv=='write': rot=(r[0]-.5)*7; Y+=(r[1]-.5)*8*(z/60)**.5
        elif mv=='ring':
            a=j/n*2*math.pi-(t-160.3)*.95+1.2; dp=math.cos(a); X=x+math.sin(a)*540; Y=y+dp*95; sc=.72+.38*dp; al=(.16+.84*ss(-.25,.35,dp))*out*ss(160.25,160.6,t); bl=1.5*(1-dp)
        elif mv=='echo':
            for k in (3,2,1): put(c,836+(X-836)*(1+.16*k),Y-16*k*k**.3,1+.13*k,0,al*.30/k*ss(.15*k,.15*k+.4,age),1.2*k)
        put(c,X,Y,sc,rot,al,bl,fl)
        if mv=='mirror':
            a=sprite(c,f,z,False).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(2)); u=al*.33; a=a.point(lambda v:int(v*u)); L.paste(255,(int(X*Q-a.width/2),int((Y+z*.98)*Q-a.height/2)),a)
    if mv=='tile':
        for k in range(-3,4):
            for j,c in enumerate(s): put(c,P[j][0]+k*34*(-1)**k,y+k*132,1,0,ss(-.04,.2,t-ts[j]-abs(k)*.13)*out*(1 if k==0 else .34/abs(k)**.6))
    m=np.asarray(L,np.float32)/255
    if mv=='slice':
        for y0,sh in ((-.22,1),(.12,-1),(.3,.6)):
            a,b=int((y+z*y0)*Q),int((y+z*(y0+.16))*Q); k=int(sh*(5+16*max(0,math.sin(t*5.1+y0*9))**8)*Q); m[a:b]=np.roll(m[a:b],k,1)
    if mv=='crack':
        yy=np.arange(LH)[:,None]; xx=np.arange(LW)[None]; g=min(1,(t-t0)/1.2)*9*Q; side=((yy*.8+xx*1.0)//(z*1.25*Q)).astype(int)%2; m=np.where(side==0,m,np.roll(np.roll(m,int(g),1),-int(g*.5),0)); cut=np.abs(((yy*.8+xx)%(z*1.25*Q))-z*.62*Q)>z*.62*Q-1.6*Q; m=m*(1-cut*.9)*.92
    if mat in('melt','wet','fog','soot'):
        gr={'melt':ss(0,1,(t-o.get('melt',t0))/3)*330,'wet':min(1,(t-t0)/3)*120,'fog':min(1,(t-t0)/6)*34,'soot':0}[mat]*(z/140 if mat!='fog' else 1)
        if gr>4:
            w=np.clip((CX-.52)*3.2,0,1); h=LH//4; cur=np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize((LW,h),Image.BILINEAR),np.float32)/255; d0=cur.copy(); n2=int(gr*Q/4)
            for k in range(n2):
                cur=np.roll(cur,1,0)*np.where(k/n2<w*1.05,.996,.72); cur[0]=0; np.maximum(d0,cur*{'melt':.72,'wet':.42,'fog':.3}[mat],out=d0)
            d0=np.asarray(Image.fromarray((np.clip(d0,0,1)*255).astype(np.uint8)).resize((LW,LH),Image.BICUBIC),np.float32)/255; m=np.maximum(m,np.where(d0>.04,d0,0))
    if mat in('soot','scratch','fog','wet','ink'):
        b=np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3 if mat!='ink' else .9)),np.float32)/255
        k={'soot':.75,'scratch':.8,'fog':.35,'wet':.35,'ink':.4}[mat]; m=np.clip((b-(N1-.35)*k*.8)*2.0,0,1)*np.clip(b*5-.3,0,1)*np.clip(1.25-N2*(.7 if mat=='soot' else .3),0,1)
    if mat=='floor':
        im=Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)); W,H=LW,LH
        src=[(0,.40*H),(W,.40*H),(W,.70*H),(0,.70*H)]; dst=[(.36*W,.63*H),(.64*W,.63*H),(1.02*W,.985*H),(-.02*W,.985*H)]
        A=[];B=[]
        for (u,v),(X,Y) in zip(src,dst): A+=[[X,Y,1,0,0,0,-u*X,-u*Y],[0,0,0,X,Y,1,-v*X,-v*Y]]; B+=[u,v]
        m=np.asarray(im.transform((W,H),Image.PERSPECTIVE,np.linalg.solve(np.array(A),np.array(B)),Image.BICUBIC),np.float32)/255*.85
    return m
def draw(f,t,b,srcw):
    H,W=f.shape[:2]
    for e,(ts,P) in zip(E,PRE):
        if not(e[0]-.05<=t<e[1]): continue
        if e[11] and (b is None): continue
        m=layer(e,ts,P,t); im=Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)); mat=e[4]
        if e[11]: k=Q*1672/srcw; im=im.resize((W,H),Image.BILINEAR,box=(max(0,b[0]*k),max(0,b[1]*k),min(LW,b[2]*k),min(LH,b[3]*k)))
        else: im=im.resize((W,H),Image.BILINEAR)
        if mat=='shadow': im=im.filter(ImageFilter.GaussianBlur(4+2.5*math.sin(t*1.7)))
        m=np.asarray(im,np.float32)[...,None]/255
        if mat=='shadow': f=f*(1-.86*m*ss(e[0],e[0]+.5,t))
        elif mat=='ink': f=f*(1-.96*m)+6*m
        elif mat=='fog': f=f*(1-.80*m)
        elif mat=='dim': f=f*(1-m*.5)+np.float32(200)*m*.5
        else:
            g=np.asarray(im.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(5)).resize((W,H)),np.float32)[...,None]/255; col=np.array((176,132,255) if mat=='purple' else (238,238,238),np.float32)
            al={'soot':.86,'wet':.8}.get(mat,.95); f=f*(1-np.clip(g*1.1,0,.5)); f=f*(1-m*al)+col*m*al+col*g*(.22 if mat=='purple' else .09)
    return f
