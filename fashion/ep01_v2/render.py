import cairocffi as C, json, math, subprocess, sys, random
W,H,FPS=1080,1920,30
T=json.load(open('timing.json'));LN=T['lines'];TOTAL=T['total']
START=[0]+[l[0][0]-.12 for l in LN[1:]]+[TOTAL]
IV,GR,CO,CH,BE='#F6F1E7','#1F3D2B','#B5743A','#2B2A27','#E9DFCD'
RED,OK='#B83A2B','#2E7D4F'
def rgb(h,a=1):return (int(h[1:3],16)/255,int(h[3:5],16)/255,int(h[5:7],16)/255,a)
def sc(c,h,a=1):c.set_source_rgba(*rgb(h,a))
def font(c,s,w='bold'):
    c.select_font_face('Poppins' if w=='bold' else 'Poppins Medium',C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if w=='bold' else C.FONT_WEIGHT_NORMAL);c.set_font_size(s)
def tw(c,s):return c.text_extents(s)[4]
def txt(c,s,x,y,size,col,w='bold',maxw=None,al='c'):
    font(c,size,w)
    if maxw and tw(c,s)>maxw:size*=maxw/tw(c,s);font(c,size,w)
    n=tw(c,s);sc(c,col);c.move_to(x-n/2 if al=='c' else x,y);c.show_text(s);return n
def rr(c,x,y,w,h,r):
    c.new_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def cl(x):return max(0,min(1,x))
def eo(x):x=cl(x);return 1-(1-x)**3
def back(x):
    x=cl(x);return 1+2.2*(x-1)**3+1.2*(x-1)**2
class grp:
    """scaled/faded group about a centre"""
    def __init__(s,c,cx,cy,k=1,a=1,rot=0):s.v=(c,cx,cy,k,a,rot)
    def __enter__(s):
        c,cx,cy,k,a,r=s.v;c.save();c.translate(cx,cy);c.rotate(r);c.scale(max(k,.001),max(k,.001))
        if a<1:c.push_group()
    def __exit__(s,*e):
        c,cx,cy,k,a,r=s.v
        if a<1:c.pop_group_to_source();c.paint_with_alpha(a)
        c.restore()
def pop(lt,d,t=.32):x=(lt-d)/t;return max(.001,back(x)),cl(x*2.5)
# ---------- garments, 400 x 480 box ----------
OUT='#6E665A'
def shade(c,path,col,dark=.16):
    path(c);sc(c,col);c.fill()
    c.save();path(c);c.clip()
    g=C.LinearGradient(0,0,400,0)
    for p,a in((0,dark),(.22,.02),(.42,0),(.62,.03),(1,dark*1.15)):g.add_color_stop_rgba(p,.1,.08,.05,a)
    c.set_source(g);c.paint()
    g=C.LinearGradient(0,0,0,480);g.add_color_stop_rgba(0,1,1,1,.12);g.add_color_stop_rgba(.5,1,1,1,0);g.add_color_stop_rgba(1,0,0,0,.10)
    c.set_source(g);c.paint();c.restore()
def line(c,col=OUT,w=3.2,a=1):
    c.set_line_width(w);c.set_line_join(C.LINE_JOIN_ROUND);c.set_line_cap(C.LINE_CAP_ROUND);sc(c,col,a);c.stroke()
def fold(c,x0,y0,x1,y1,b=8,a=.22,w=5):
    c.move_to(x0,y0);c.curve_to(x0+(x1-x0)*.3+b,y0+(y1-y0)*.3,x0+(x1-x0)*.7+b,y0+(y1-y0)*.7,x1,y1);line(c,'#3A332A',w,a)
def bodyp(b):
    def f(c):
        c.new_path()
        if not b:
            c.move_to(152,44);c.curve_to(130,56,112,62,96,70);c.curve_to(92,120,104,170,106,210);c.curve_to(110,290,106,370,100,440)
            c.curve_to(140,462,170,452,200,450);c.curve_to(230,452,260,462,300,440);c.curve_to(294,370,290,290,294,210);c.curve_to(296,170,308,120,304,70);c.curve_to(288,62,270,56,248,44)
        else:
            c.move_to(148,44);c.curve_to(115,60,80,72,52,100);c.curve_to(54,150,70,190,72,230);c.curve_to(72,320,66,400,60,466)
            c.curve_to(120,484,160,476,200,474);c.curve_to(240,476,280,484,340,466);c.curve_to(334,400,328,320,328,230);c.curve_to(330,190,346,150,348,100);c.curve_to(320,72,285,60,252,44)
        c.close_path()
    return f
def slv(b,m):
    def f(c):
        X=lambda x:x if not m else 400-x
        c.new_path()
        if not b:
            c.move_to(X(97),70);c.curve_to(X(70),86,X(58),130,X(52),190);c.curve_to(X(46),260,X(40),310,X(34),372);c.line_to(X(80),380);c.curve_to(X(90),320,X(98),270,X(107),214);c.curve_to(X(106),170,X(94),120,X(97),70)
        else:
            c.move_to(X(53),100);c.curve_to(X(30),120,X(16),170,X(10),230);c.curve_to(X(-4),300,X(-6),350,X(-8),410);c.line_to(X(52),418);c.curve_to(X(60),350,X(66),290,X(73),234);c.curve_to(X(72),190,X(56),150,X(53),100)
        c.close_path()
    return f
def shirt(c,col='#FBFAF6',baggy=False,wr=False,seam=None):
    for m in(0,1):
        shade(c,slv(baggy,m),col,.2);slv(baggy,m)(c);line(c)
        X=(lambda x:x) if not m else (lambda x:400-x)
        y=348 if not baggy else 384;a,b=(37,84) if not baggy else (-7,55)
        c.move_to(X(a),y);c.line_to(X(b),y+7);line(c,w=2.4)
    bodyp(baggy)(c);p=bodyp(baggy);shade(c,p,col);p(c);line(c)
    e=474 if baggy else 450
    c.rectangle(190,96,20,e-98);sc(c,'#000000',.035);c.fill()
    c.move_to(190,92);c.line_to(190,e);c.move_to(210,92);c.line_to(210,e);line(c,w=1.8,a=.6)
    for y in range(125,e-20,58):
        c.new_path();c.arc(200,y,5,0,7);sc(c,'#E8E1D2');c.fill_preserve();line(c,w=1.8)
    c.move_to(232,168);c.line_to(278,168);c.line_to(278,212);c.line_to(255,224);c.line_to(232,212);c.close_path();line(c,w=2,a=.6)
    c.new_path();c.move_to(156,42);c.curve_to(180,30,220,30,244,42);c.line_to(200,94);c.close_path();sc(c,'#CFC6B4');c.fill_preserve();line(c,w=2.4)
    for m in(0,1):
        X=(lambda x:x) if not m else (lambda x:400-x)
        c.new_path();c.move_to(X(158),34);c.curve_to(X(146),44,X(142),56,X(140),64);c.line_to(X(166),112);c.line_to(X(200),88);c.curve_to(X(180),70,X(166),52,X(158),34);c.close_path();sc(c,col);c.fill_preserve();line(c)
    fold(c,118,250,150,330,-6,.13);fold(c,282,240,256,330,6,.13)
    if baggy:
        for q in((100,150,140,260),(300,150,262,270),(90,330,140,430),(312,320,264,440),(150,300,172,440)):fold(c,*q,b=10,a=.2,w=6)
    if wr:
        R=random.Random(5)
        c.save();bodyp(baggy)(c);c.clip()
        for i in range(17):
            y=122+i*19.5;side=i%2;x=(104 if side else 296)+R.uniform(-4,4);d=1 if side else -1;L=R.uniform(48,86);dy=R.uniform(6,30);b=R.uniform(6,16)
            for w,al,o,co in((13,.10,3,'#3A332A'),(5,.17,1,'#3A332A'),(2.2,.42,0,'#5A5146'),(4,.9,-5,'#FFFFFF')):
                c.move_to(x,y+o);c.curve_to(x+d*L*.35,y+o-b,x+d*L*.6,y+o+dy+b,x+d*L,y+o+dy);line(c,co,w,al)
        c.restore()
        for m in(0,1):
            for i in range(6):
                X=(lambda x:x) if not m else (lambda x:400-x)
                y=130+i*36;x0=62-i*3;fold(c,X(x0),y,X(x0+34),y+R.uniform(-10,14),4,.4,3.5)
    if seam:
        for m in(0,1):
            X=(lambda x:x) if not m else (lambda x:400-x)
            c.new_path()
            if baggy:c.move_to(X(53),100);c.curve_to(X(56),150,X(72),190,X(73),234)
            else:c.move_to(X(97),70);c.curve_to(X(94),120,X(106),170,X(107),214)
            line(c,seam,8)
def tee(c,col,logo=False):
    def b(c):
        c.new_path();c.move_to(148,46);c.curve_to(120,58,90,66,66,80);c.curve_to(40,120,24,160,14,200);c.line_to(84,226);c.line_to(102,190);c.curve_to(106,280,104,370,100,446);c.curve_to(160,458,240,458,300,446);c.curve_to(296,370,294,280,298,190);c.line_to(316,226);c.line_to(386,200);c.curve_to(376,160,360,120,334,80);c.curve_to(310,66,280,58,252,46);c.curve_to(236,84,164,84,148,46);c.close_path()
    shade(c,b,col,.35);b(c);line(c,'#1B1B1B')
    c.move_to(140,50);c.curve_to(162,98,238,98,260,50);line(c,'#000000',3,.5)
    for q in((102,190,96,120),(298,190,304,120),(130,300,150,410),(270,290,252,410)):fold(c,*q,b=4,a=.35,w=4)
    if logo:
        rr(c,104,150,192,150,10);sc(c,'#F2C14E');c.fill()
        txt(c,'BRAND',200,216,52,'#7A1D14',maxw=172);txt(c,'BRAND',200,270,52,'#7A1D14',maxw=172)
        txt(c,'LOGO LOGO LOGO',200,352,26,'#F2C14E',maxw=180)
def sneaker(c,dirty=False):   # 400 x 210
    up='#FCFBF8' if not dirty else '#DDD2BD'
    def b(c):
        c.new_path();c.move_to(30,150);c.curve_to(24,100,26,60,40,30);c.curve_to(70,44,104,40,128,18);c.curve_to(160,46,196,78,238,92);c.curve_to(300,104,366,112,372,150);c.close_path()
    shade(c,b,up,.12);b(c);line(c,w=4)
    c.move_to(236,150);c.curve_to(236,120,250,104,262,98);line(c,w=2.6,a=.7)
    c.move_to(32,92);c.curve_to(56,98,80,94,92,150);line(c,w=2.6,a=.7)
    c.new_path();c.move_to(31,60);c.line_to(58,64);c.line_to(60,92);c.line_to(29,92);c.close_path();sc(c,GR if not dirty else '#5E5A45');c.fill()
    for i in range(5):
        x,y=140+i*23,42+i*13;c.move_to(x-16,y+26);c.line_to(x+8,y);line(c,'#8B8272',6)
    rr(c,18,146,364,36,17);sc(c,'#FFFFFF' if not dirty else '#B9A582');c.fill_preserve();line(c,w=4)
    c.move_to(30,166);c.line_to(370,166);line(c,w=2,a=.45)
    if dirty:
        R=random.Random(8);c.save();b(c);c.clip()
        for i in range(60):
            y=150-abs(R.gauss(0,24));x=R.uniform(24,372);r=R.uniform(3,11)*(1 if y>110 else .5)
            c.save();c.translate(x,y);c.scale(1.5,1);c.new_path();c.arc(0,0,r,0,7);c.restore();sc(c,'#6B4A2A',R.uniform(.22,.5));c.fill()
        c.restore()
        for x in(40,95,160,220,290,345):
            c.new_path();c.arc(x,172,R.uniform(9,15),0,7);sc(c,'#5B3D20',.75);c.fill()
def oxford(c,col):
    def b(c):
        c.new_path();c.move_to(30,150);c.curve_to(22,104,26,66,40,40);c.curve_to(80,54,112,48,136,30);c.curve_to(164,66,206,88,252,98);c.curve_to(316,106,378,118,382,152);c.close_path()
    shade(c,b,col,.35);b(c);line(c,'#17110C',4)
    c.move_to(270,102);c.curve_to(252,118,252,136,258,150);line(c,'#000000',3,.45)
    c.move_to(70,150);c.curve_to(82,110,110,90,148,78);line(c,'#000000',3,.4)
    for i in range(4):
        x,y=146+i*20,58+i*11;c.move_to(x-12,y+18);c.line_to(x+6,y);line(c,'#120C07',5)
    c.move_to(292,114);c.curve_to(326,118,350,126,362,138);line(c,'#FFFFFF',6,.35)
    rr(c,20,148,366,18,8);sc(c,'#17110C');c.fill();c.rectangle(22,160,92,24);sc(c,'#17110C');c.fill()
def belt(c,col):  # 400 x 110
    def b(c):rr(c,0,24,400,58,12)
    shade(c,b,col,.2);b(c);line(c,'#17110C',3.5)
    rr(c,8,32,384,42,8);c.set_dash([9,7]);line(c,'#F3E3C7',2.2,.7);c.set_dash([])
    for x in(250,284,318,352):c.new_path();c.arc(x,53,5,0,7);sc(c,'#120C07',.8);c.fill()
    rr(c,112,8,92,90,14);line(c,'#8F6A24',15);rr(c,112,8,92,90,14);line(c,'#D9B25E',9)
    c.move_to(158,53);c.line_to(204,53);line(c,'#D9B25E',8)
def chinos(c,col='#C9AE84'):  # 400x480
    def b(c):
        c.new_path();c.move_to(112,20);c.line_to(288,20);c.curve_to(300,150,304,300,296,466);c.line_to(222,466);c.curve_to(222,330,214,220,200,150);c.curve_to(186,220,178,330,178,466);c.line_to(104,466);c.curve_to(96,300,100,150,112,20);c.close_path()
    shade(c,b,col,.2);b(c);line(c)
    c.move_to(110,48);c.line_to(290,48);c.move_to(200,48);c.line_to(200,150);line(c,w=2.4,a=.7)
    c.move_to(122,50);c.curve_to(128,86,116,100,106,108);c.move_to(278,50);c.curve_to(272,86,284,100,294,108);line(c,w=2.4,a=.7)
# cached art with soft shadow
def art(fn,w,h,s,pad=46):
    S=C.ImageSurface(C.FORMAT_ARGB32,int(w*s+2*pad),int(h*s+2*pad));c=C.Context(S)
    m=C.ImageSurface(C.FORMAT_ARGB32,S.get_width()//8,S.get_height()//8);d=C.Context(m);d.scale(1/8,1/8);d.translate(pad,pad);d.scale(s,s);fn(d)
    c.save();c.translate(10,20);c.scale(8,8);p=C.SurfacePattern(m);p.set_filter(C.FILTER_BILINEAR);sc(c,'#3B2E1E',.24);c.mask(p);c.restore()
    c.translate(pad,pad);c.scale(s,s);fn(c);return S
def put(c,S,cx,cy,k=1,a=1,rot=0):
    if k<=.01 or a<=0:return
    c.save();c.translate(cx,cy);c.rotate(rot);c.scale(k,k);c.set_source_surface(S,-S.get_width()/2,-S.get_height()/2);c.paint_with_alpha(a);c.restore()
def shoulder(c,baggy,col):
    # neck + shoulder guide behind/over the shirt
    c.new_path();c.move_to(170,-26);c.curve_to(172,10,166,30,150,44);c.line_to(250,44);c.curve_to(234,30,228,10,230,-26);c.close_path();sc(c,'#D9B08C');c.fill()
    shirt(c,baggy=baggy,seam=col)
    for x in(97,303):c.move_to(x,22);c.line_to(x,250);c.set_dash([10,9]);line(c,CO,4);c.set_dash([])
A=dict(
 hook=art(shirt,400,480,1.55), 
 w1=art(lambda c:(c.translate(0,26),shoulder(c,True,RED)),400,506,1.3),r1=art(lambda c:(c.translate(0,26),shoulder(c,False,OK)),400,506,1.3),
 w2=art(lambda c:tee(c,'#23231F',True),400,470,1.42),r2=art(lambda c:tee(c,GR),400,470,1.42),
 w3=art(lambda c:sneaker(c,True),400,195,1.5),r3=art(sneaker,400,195,1.5),
 bb=art(lambda c:belt(c,'#7A4A28'),400,106,1.55),ob=art(lambda c:oxford(c,'#1E1D1C'),400,190,1.5),ot=art(lambda c:oxford(c,'#7A4A28'),400,190,1.5),
 w5=art(lambda c:shirt(c,wr=True),400,480,1.42),r5=art(shirt,400,480,1.42),
 ps=art(shirt,400,480,.98),pc=art(chinos,400,480,.98),pb=art(lambda c:belt(c,'#7A4A28'),400,106,.8),px=art(lambda c:oxford(c,'#7A4A28'),400,190,.8))
# ---------- static frame ----------
def mkbg():
    S=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(S)
    g=C.LinearGradient(0,0,0,H);g.add_color_stop_rgb(0,*rgb('#FBF8F1')[:3]);g.add_color_stop_rgb(1,*rgb('#EFE6D6')[:3]);c.set_source(g);c.paint()
    c.save();c.rotate(-.5)
    for i in range(-30,70):c.move_to(-1200,i*62);c.line_to(2200,i*62)
    c.set_line_width(1.5);sc(c,CO,.07);c.stroke();c.restore()
    rr(c,26,26,W-52,H-52,38);c.set_line_width(5);sc(c,GR);c.stroke();rr(c,38,38,W-76,H-76,30);c.set_line_width(1.8);sc(c,CO,.8);c.stroke()
    rr(c,W/2-235,96,452,88,44);sc(c,GR);c.fill();c.arc(W/2-189,140,33,0,7);sc(c,CO);c.fill();txt(c,'BB',W/2-189,152,32,'#FFFFFF')
    txt(c,'Brandwale',W/2-138,151,31,'#F3EADA','med',al='l');font(c,31,'med');n=tw(c,'Brandwale ');txt(c,'BHAIYA',W/2-138+n,151,33,'#E9B27C',al='l')
    rr(c,110,1632,W-220,78,39);sc(c,GR);c.fill();txt(c,'Like + Follow for more style tips',W/2,1683,34,'#F6F1E7')
    txt(c,'@stylewale_bhaiya',W/2,1776,34,CO)
    return S
BG=mkbg()
def card(c,y=500,h=890):
    rr(c,78,y+12,W-156,h,44);sc(c,'#3B2E1E',.10);c.fill();rr(c,78,y,W-156,h,44);sc(c,'#FFFDF8');c.fill_preserve();c.set_line_width(3);sc(c,CO,.45);c.stroke()
def tag(c,s,cx,cy,ok,lt,d):
    k,a=pop(lt,d)
    if a<=0:return
    with grp(c,cx,cy,k,a):
        font(c,44);n=tw(c,s);w=n+130;col=OK if ok else RED
        rr(c,-w/2,-42,w,84,42);sc(c,col);c.fill();c.arc(-w/2+46,0,27,0,7);sc(c,'#FFFFFF');c.fill()
        x=-w/2+46;c.set_line_width(7);c.set_line_cap(C.LINE_CAP_ROUND);sc(c,col)
        if ok:c.move_to(x-12,1);c.line_to(x-3,11);c.line_to(x+13,-10)
        else:c.move_to(x-10,-10);c.line_to(x+10,10);c.move_to(x+10,-10);c.line_to(x-10,10)
        c.stroke();txt(c,s,30,15,44,'#FFFFFF')
TT=['','FITTING','BADA LOGO','GANDE JOOTE','BELT + JOOTE','SILVATEIN']
TG=[None,('Seam neeche giri hui','Seam kandhe par'),('Logo chillata hai','Plain = premium'),('Look khatam','Saaf = sharp'),('Alag alag rang','Same rang'),('Bina iron','Crisp iron')]
FLIP=[0,1,1,1,1,1]
def items(c,n,ok,lt,d):
    k,a=pop(lt,d) if d is not None else (1,1)
    b=1+.012*math.sin(lt*2.2);k*=b;cy=960
    if n in(1,2,5):put(c,A[('r' if ok else 'w')+str(n)],W/2,cy-(48 if n==1 else 66),k,a)
    if n==3:
        S=A['r3' if ok else 'w3'];put(c,S,W/2-40,cy-210,k,a,-.05);put(c,S,W/2+40,cy+100,k,a,.03)
    if n==4:put(c,A['bb'],W/2,cy-230,k,a);put(c,A['ot' if ok else 'ob'],W/2,cy+90,k,a)
def rule(c,n,lt,ab):
    for i in range(5):
        x=W/2+(i-2)*76;rr(c,x-32,226,64,12,6);sc(c,CO if i<n else GR,1 if i<n else .18);c.fill()
    k,a=pop(lt,0)
    with grp(c,W/2,365,.85+.15*k,a):
        font(c,86);s=TT[n];mw=690;sz=min(86,86*mw/tw(c,s));font(c,sz);n0=tw(c,s);tot=n0+170
        x=-tot/2;c.arc(x+66,0,66,0,7);sc(c,CO);c.fill();txt(c,'#%d'%n,x+66,20,56,'#FFFFFF');txt(c,s,x+160,sz*.36,sz,GR,al='l')
    card(c);sw=LN[n][FLIP[n]][0]-ab-.05;p=eo((lt-sw)/.42);x0=80+(W-160)*p
    # wrong side
    c.save();c.rectangle(x0,480,W,930);c.clip();rr(c,80,502,W-160,886,42);sc(c,RED,.07);c.fill();items(c,n,False,lt,.08);c.restore()
    if p>0:
        c.save();c.rectangle(0,480,x0,930);c.clip();rr(c,80,502,W-160,886,42);sc(c,'#EAF3EA');c.fill();items(c,n,True,lt,None);c.restore()
        if p<1:c.move_to(x0,502);c.line_to(x0,1388);c.set_line_width(10);sc(c,CO);c.stroke()
    if p<.5:tag(c,TG[n][0],W/2,1320,False,lt,.4)
    else:tag(c,TG[n][1],W/2,1320,True,lt,sw+.25)
def hook(c,lt):
    txt(c,'₹5,000 KI SHIRT',W/2,335,92,GR,maxw=880);txt(c,'PHIR BHI SASTA?',W/2,446,100,RED,maxw=880)
    card(c);put(c,A['hook'],W/2,940,(.94+.06*eo(lt/.4))*(1+.01*math.sin(lt*2)))
    with grp(c,W/2+285,640,1,1,.16+.05*math.sin(lt*3)):
        rr(c,-135,-52,270,104,20);sc(c,CO);c.fill();c.arc(-106,0,10,0,7);sc(c,'#FFFDF8');c.fill();txt(c,'₹5,000',14,19,56,'#FFFFFF')
    st=LN[0][0][1]-.62
    if lt>st:
        x=(lt-st)/.16
        with grp(c,W/2,960,2.3-1.3*eo(x),cl(x*1.5),-.2):
            rr(c,-270,-88,540,176,22);sc(c,'#FFFDF8',.9);c.fill_preserve();c.set_line_width(14);sc(c,RED);c.stroke();txt(c,'SASTA!',0,44,124,RED)
    d=LN[0][1][0]+.35;k,a=pop(lt,d)
    if a>0:
        with grp(c,W/2,1290,k,a):rr(c,-340,-68,680,136,68);sc(c,GR);c.fill();txt(c,'5 GALTIYAN',0,30,84,'#F3C596')
def pay(c,lt):
    txt(c,'5 FIX = ',W/2,335,92,GR);k,a=pop(lt,.15)
    with grp(c,W/2,412,k,a):txt(c,'PREMIUM LOOK',0,34,100,CO,maxw=880)
    card(c)
    L=[('ps',330,800,.1),('pc',760,800,.3),('pb',330,1170,.55),('px',760,1150,.75)]
    for n,x,y,d in L:
        k,a=pop(lt,d);put(c,A[n],x,y,k,a)
    for i,s in enumerate(('Fit','Plain','Clean','Match','Iron')):
        k,a=pop(lt,.75+i*.17)
        if a>0:
            with grp(c,190+i*175,1330,k,a):rr(c,-80,-34,160,68,34);sc(c,OK);c.fill();txt(c,s,0,13,38,'#FFFFFF')
def cta(c,lt):
    txt(c,'AGLI BAAR TAIYAAR',W/2,335,80,GR,maxw=880);txt(c,'HONE SE PEHLE',W/2,440,92,CO,maxw=880);card(c)
    k,a=pop(lt,.05)
    with grp(c,W/2,680,k,a):
        rr(c,-330,-80,660,160,80);sc(c,CO);c.fill()
        c.move_to(-250,-38);c.line_to(-196,-38);c.line_to(-196,42);c.line_to(-223,18);c.line_to(-250,42);c.close_path();sc(c,'#FFFFFF');c.fill();txt(c,'SAVE karo',40,27,78,'#FFFFFF')
    k,a=pop(lt,.75)
    if a>0:
        with grp(c,W/2,870,k,a):rr(c,-400,-64,800,128,64);sc(c,BE);c.fill();txt(c,'Us dost ko SHARE karo',0,20,58,GR,maxw=720)
    f=LN[7][1][0]-START[7];k,a=pop(lt,f)
    if a>0:
        u=1+.05*math.sin((lt-f)*7)
        with grp(c,W/2,1090,k*u,a):rr(c,-350,-92,700,184,92);sc(c,GR);c.fill();txt(c,'+ FOLLOW',0,35,98,'#FFFFFF')
        with grp(c,W/2,1275,k,a):txt(c,'@stylewale_bhaiya',0,20,68,CO,maxw=800)
def cap(c,t):
    cur=None
    for l in LN:
        for p in l:
            if t>=p[0]-.12:cur=p
    s=cur[2] if cur else LN[0][0][2];st=cur[0]-.12 if cur else 0
    if t<.4:st=-1
    k=.94+.06*eo((t-st)/.18);font(c,48)
    ws=s.split();rows=[s]
    if tw(c,s)>860:
        best=min(range(1,len(ws)),key=lambda i:max(tw(c,' '.join(ws[:i])),tw(c,' '.join(ws[i:]))));rows=[' '.join(ws[:best]),' '.join(ws[best:])]
    hh=70*len(rows)+44
    with grp(c,W/2,1512,k):
        w=max(tw(c,r) for r in rows)+90;rr(c,-w/2,-hh/2,w,hh,30);sc(c,CH,.95);c.fill()
        for i,r in enumerate(rows):txt(c,r,0,-hh/2+75+i*70-3,48,'#FFFDF8')
def frame(t):
    S=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(S);c.set_source_surface(BG);c.paint()
    i=max(j for j in range(8) if t>=START[j]);lt=t-START[i]
    c.save()
    st=LN[0][0][1]-.46
    if i==0 and st<t<st+.25:q=14*(1-(t-st)/.25);c.translate(q*math.sin(t*90),q*math.cos(t*77))
    b=(t%.5)/.5;z=1+(.02 if t>=4 else .01)*math.exp(-b*6)+.012*min(lt,3)/3
    c.translate(W/2,945);c.scale(z,z);c.translate(-W/2,-945)
    if i and lt<.22:c.translate((260 if i%2 else -260)*(1-eo(lt/.22)),0);c.rotate((.03 if i%2 else -.03)*(1-eo(lt/.22)))
    [hook]*1
    (hook if i==0 else pay if i==6 else cta if i==7 else (lambda c,l:rule(c,i,l,START[i])))(c,lt);c.restore();cap(c,t);return S
if __name__=='__main__':
    if sys.argv[1]=='stills':
        ts=[float(x) for x in sys.argv[2:]];n=len(ts);co=5;ro=-(-n//co);Z=C.ImageSurface(C.FORMAT_RGB24,co*400,ro*711);z=C.Context(Z)
        for i,t in enumerate(ts):z.save();z.translate(i%co*400,i//co*711);z.scale(400/W,400/W);z.set_source_surface(frame(t));z.paint();z.restore()
        Z.write_to_png('sheet.png')
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
        for f in range(a,b):p.stdin.write(bytes(frame(f/FPS).get_data()))
        p.stdin.close();p.wait()
