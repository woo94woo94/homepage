import bpy,sys,math
from mathutils import Vector
# 방: 벽걸이 화분, 액자, 책상 위 오브제. 조명 하나씩 따로 그려 화면에서 섞는다.
which,out,W,S=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles
c.samples=S; c.use_denoising=True; c.max_bounces=6; c.sample_clamp_indirect=4
sc.render.resolution_x=W; sc.render.resolution_y=int(sys.argv[5]) if len(sys.argv)>5 else int(W*.5625); sc.render.filepath=out
sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
def mat(col,rough,metal=0,coat=0,emit=None,es=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    return m
def mesh(name,v,f,m,loc=(0,0,0),rot=0,smooth=True):
    d=bpy.data.meshes.new(name); d.from_pydata(v,[],f); d.materials.append(m)
    if smooth:
        for p in d.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,d); o.location=loc; o.rotation_euler[2]=rot; sc.collection.objects.link(o); return o
def loft(rings,N,m,**k):
    """rings: (half,exp,z,dish). squircle loft, closed at centre"""
    v=[];f=[]
    for hx,hy,e,z,dish in rings:
        for i in range(N):
            t=2*math.pi*i/N; cx,sx=math.cos(t),math.sin(t)
            r=(abs(cx)**e+abs(sx)**e)**(-1/e); x,y=hx*r*cx,hy*r*sx
            v.append((x,y,z-dish*(1-min(1,(x/.62)**2))))
    for a in range(len(rings)-1):
        for i in range(N):
            j=(i+1)%N; f.append((a*N+i,a*N+j,(a+1)*N+j,(a+1)*N+i))
    f.append(tuple((len(rings)-1)*N+i for i in range(N)))
    return mesh('loft',v,f,m,**k)
def cap(m,s=1,**k):
    R=[]
    for i in range(9):
        t=i/8; h=.9-.27*t**.85; R.append((h*s,h*s,9-2*t,.02*s+t*.66*s,0))
    for i in range(1,9):
        a=i/8*math.pi/2; h=.63-.07*(1-math.cos(a)); R.append((h*s,h*s,6.5,(.68+.07*math.sin(a))*s,0))
    for i in range(1,24):
        t=i/24; h=.56*(1-t)+.004; R.append((h*s,h*s,6.5-4*t,.75*s,.085*s*(1-(1-t)**2)))
    return loft(R,160,m,**k)
def box(sz,loc,m,rot=0,bev=.01):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=(0,0,rot)); o=bpy.context.object
    o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; return o
def area(loc,to,sx,sy,p,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=col
    o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
def cam(loc,to,lens,sx=0,sy=0):
    d=bpy.data.cameras.new('c'); d.lens=lens; d.shift_x=sx; d.shift_y=sy; o=bpy.data.objects.new('c',d); o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o

import random,numpy as np
random.seed(11); tall='tall' in which; light=which.split('-')[-1]; U=random.uniform
def noise(m,scale,k,c2=None,stretch=(1,1,1)):
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=7; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=k; bp.inputs['Distance'].default_value=.03
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector']); nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    if c2:
        mx=nt.nodes.new('ShaderNodeValToRGB'); c1=b.inputs['Base Color'].default_value[:]; mx.color_ramp.elements[0].position=.35; mx.color_ramp.elements[1].position=.68; mx.color_ramp.elements[0].color=c1; mx.color_ramp.elements[1].color=(*c2,1); nt.links.new(n.outputs[0],mx.inputs[0]); nt.links.new(mx.outputs[0],b.inputs['Base Color'])
    return m
def nodes(m): return m.node_tree.nodes['Principled BSDF'],m.node_tree
def lathe(prof,m,loc=(0,0,0),N=128,k=1): return loft([(max(a*k,.0005),)*2+(2,z*k,0) for a,z in prof],N,m,loc=loc)
def cord(P,rad,m,res=6):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=rad; c.bevel_resolution=res; q=c.splines.new('NURBS'); q.points.add(len(P)-1); q.use_endpoint_u=True; q.order_u=4; c.resolution_u=24
    for a,p in zip(q.points,P): a.co=(*p,1)
    c.materials.append(m); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); return o
def rough(m,scale,lo,hi,stretch=(1,1,1)): # 손때와 미세한 긁힘: 거칠기가 고르지 않게
    b,nt=nodes(m); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8; mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.65; mr.inputs[3].default_value=lo; mr.inputs[4].default_value=hi
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector']); nt.links.new(n.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs['Roughness']); return m
box((40,.2,20),(0,2.2,8),noise(mat((.10,.092,.084),.92),1.6,.35,(.135,.124,.112)))
dy=16 if tall else 6; box((40,dy,.3),(0,2.4-dy/2,-.15),noise(mat((.035,.018,.009),.36),2.2,.10,(.085,.045,.022),(.35,5,5)))
FX,FZ,FS=(.72,4.45,.92) if tall else (-.05,3.12,1.0)
PX,PZ=(2.75,4.25) if tall else (4.05,3.62)
LX=1.55 if tall else 1.7; BX=2.55 if tall else 2.95; KX=(1.75,-1.7) if tall else (2.75,-1.35)
# 조명
K=1.18; close='close' in which; on=light=='lamp' or close; LP=(LX,.7,0)
opal=mat((.86,.80,.72),.16,coat=.5); b,nt=nodes(opal)
if on: # 젖빛 유리: 전구를 마주 보는 가운데가 가장 밝고, 유리가 두꺼워지는 가장자리로 갈수록 붉고 어둡다
    lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.42; g=nt.nodes.new('ShaderNodeNewGeometry'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); mz=nt.nodes.new('ShaderNodeMapRange'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; cr=nt.nodes.new('ShaderNodeValToRGB'); ce=nt.nodes.new('ShaderNodeMapRange')
    for i,v in ((1,1.22*K),(2,1.74*K),(3,1.25),(4,.34)): mz.inputs[i].default_value=v
    for i,v in ((1,.0),(2,.95),(3,1.35),(4,.42)): ce.inputs[i].default_value=v
    cr.color_ramp.elements[0].color=(1,.70,.40,1); cr.color_ramp.elements[1].color=(1,.44,.16,1); cr.color_ramp.elements[1].position=.95
    nt.links.new(g.outputs['Position'],sp.inputs[0]); nt.links.new(sp.outputs[2],mz.inputs[0]); nt.links.new(lw.outputs['Facing'],ce.inputs[0]); nt.links.new(lw.outputs['Facing'],cr.inputs[0]); nt.links.new(mz.outputs[0],mu.inputs[0]); nt.links.new(ce.outputs[0],mu.inputs[1]); nt.links.new(mu.outputs[0],b.inputs['Emission Strength']); nt.links.new(cr.outputs[0],b.inputs['Emission Color'])
D=lambda R,H,z0,n:[(R*math.cos(i/n*math.pi/2)**.92 if i<n else .03,z0+H*math.sin(i/n*math.pi/2)) for i in range(n+1)]
lip=[(.62-.012+.014*math.cos(a),1.25+.014*math.sin(a)) for a in [-math.pi+math.pi*i/8 for i in range(9)]]
lathe(list(reversed(D(.594,.435,1.252,24)))+lip+D(.622,.462,1.252,30),opal,LP,160,K)
brass=rough(mat((.62,.43,.21),.22,1),5,.13,.34); dkb=rough(mat((.30,.20,.10),.35,1),7,.25,.45)
lathe([(.0,1.700),(.058,1.704),(.062,1.712),(.056,1.722),(.026,1.728),(.018,1.742),(.026,1.754),(.033,1.768),(.030,1.784),(.016,1.796),(.0,1.800)],brass,LP,64,K) # 꼭지
lathe([(.0,0),(.300,0),(.312,.006),(.312,.020),(.300,.028),(.286,.030),(.282,.036),(.270,.044),(.200,.054),(.120,.066),(.074,.084),(.052,.112),(.046,.135),(.058,.142),(.060,.152),(.050,.160),(.034,.166),(.030,.20),(.0275,.62),(.0265,1.02),(.034,1.026),(.050,1.034),(.052,1.046),(.040,1.054),(.034,1.075),(.060,1.10),(.105,1.118),(.112,1.128),(.106,1.140),(.045,1.150),(.045,1.30)],brass,LP,128,K)
v=[];f=[];T=88 # 손으로 돌리는 조절 고리: 잔 홈
for z in (.262,.268,.318,.324):
    e=.0 if z in(.262,.324) else 1
    for i in range(T*2): a=math.tau*i/(T*2); q=(.0395+(.0032 if i%2 else 0)*e-(1-e)*.003)*K; v.append((q*math.cos(a),q*math.sin(a),z*K))
for a in range(3):
    for i in range(T*2): j=(i+1)%(T*2); f.append((a*T*2+i,a*T*2+j,(a+1)*T*2+j,(a+1)*T*2+i))
mesh('knurl',v,f,dkb,loc=LP,smooth=False)
for z in (.250,.336): lathe([(.028,z-.006),(.041,z-.006),(.043,z),(.041,z+.006),(.028,z+.006)],brass,LP,64,K)
cx,cy=LX+.17*K,.7-.12*K # 스위치 줄
for i in range(24): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0085*K,location=(cx+.002*math.sin(i*.5),cy,(1.20-.0185*i)*K),segments=16,ring_count=8); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(brass)
lathe([(0,.0),(.012,.003),(.019,.02),(.017,.045),(.010,.075),(.006,.085),(0,.087)],brass,(cx,cy,.675*K),32,K)
fab=mat((.16,.115,.075),.95); b,nt=nodes(fab); wv=nt.nodes.new('ShaderNodeTexWave'); tc=nt.nodes.new('ShaderNodeTexCoord'); wv.inputs['Scale'].default_value=22; wv.bands_direction='DIAGONAL'; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.01; nt.links.new(tc.outputs['Object'],wv.inputs[0]); nt.links.new(wv.outputs[1],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
cord([(LX+.30,.80,.03),(LX+.50,.86,.018),(LX+.62,.62,.018),(LX+.86,.36,.018),(LX+.98,.60,.018),(LX+.92,1.2,.018),(LX+.98,1.9,.018),(LX+1.0,2.2,.018)],.017,fab)
# 책: 세운 책 몇 권과 눕힌 책, 그 위 작은 그릇
x=BX; paper=noise(mat((.60,.53,.42),.95),40,.5,(.70,.63,.51),(14,.3,.3)); foil=mat((.72,.50,.24),.3,1)
def book(x,t,h,d,c,style,y=.72,lean=0):
    cl=noise(mat(c,.82),90,.35); g=.014; e=bpy.data.objects.new('e',None); e.location=(x,0,0); e.rotation_euler[1]=lean; sc.collection.objects.link(e); ob=[]
    ob+=[box((g,d,h),(g/2,y+d/2,h/2),cl,bev=.004),box((g,d,h),(t-g/2,y+d/2,h/2),cl,bev=.004),box((t-2*g,d-.05,h-.05),(t/2,y+d/2,h/2),paper,bev=.002)]
    V=[];F=[];n=14 # 둥근 책등과 눌린 이음 홈
    for i in range(n+1):
        a=i/n; xx=a*t; yy=y-.045*math.sin(math.pi*a)**.7+(.012 if i in(1,n-1) else 0)
        for z in (0,.006,h-.006,h): V.append((xx,yy+(.006 if z in(0,h) else 0),z))
    for i in range(n):
        for k in range(3): F.append((i*4+k,(i+1)*4+k,(i+1)*4+k+1,i*4+k+1))
    ob.append(mesh('sp',V,F,cl))
    def band(z0,z1,a0,a1,m):
        V=[];F=[]
        for i in range(13): a=a0+(a1-a0)*i/12; yy=y-.045*math.sin(math.pi*a)**.7-.0022; V+=[(a*t,yy,z0),(a*t,yy,z1)]
        for i in range(12): F.append((2*i,2*i+2,2*i+3,2*i+1))
        ob.append(mesh('b',V,F,m))
    for z in style.get('lines',[]): band(h*z,h*z+.008,.06,.94,foil)
    if 'title' in style: # 세로 제목
        cu=bpy.data.curves.new('t','FONT'); cu.body=style['title']; cu.size=min(.11,t*.52); cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.0005; o=bpy.data.objects.new('t',cu); o.location=(t/2,y-.049,h*style.get('tz',.56)); o.rotation_euler=(math.pi/2,math.pi/2,0); cu.materials.append(foil if style.get('f',1) else mat((.62,.57,.48),.8)); sc.collection.objects.link(o); ob.append(o)
    for o in ob: o.parent=e
for t,h,d,c,st in [(.21,1.42,.95,(.055,.060,.058),dict(lines=[.08,.095,.90,.915],title='NIGHT RAIN')),(.13,1.22,.86,(.40,.33,.24),dict(title='on quiet rooms',f=0)),(.25,1.52,1.0,(.030,.060,.065),dict(lines=[.12,.84],title='FIELD NOTES')),(.15,1.33,.9,(.23,.055,.028),dict(lines=[.06,.93],title='LAMPLIGHT')),(.19,1.46,.95,(.10,.085,.065),dict(title='small hours',lines=[.88]))]: book(x,t-.004,h,d,c,st); x+=t
# 키보드
r=-.06; u=.155; KB=bpy.data.objects.new('kb',None); KB.location=(KX[0],KX[1],0); KB.rotation_euler=(math.radians(2.2),0,r); sc.collection.objects.link(KB)
def par(o): o.parent=KB; return o
alu=rough(mat((.055,.055,.058),.35,1),30,.28,.42,(1,8,8)); W_=16*u; par(box((W_+.11,5*u+.11,.12),(0,0,.085),alu,bev=.026)); par(box((W_+.015,5*u+.015,.02),(0,0,.139),mat((.004,.004,.004),.8),bev=.002)); par(box((W_+.02,.018,.05),(0,-5*u/2-.052,.075),brass,bev=.004))
kA,kB,kC=noise(mat((.50,.46,.39),.62),260,.10),noise(mat((.040,.043,.046),.60),260,.10),noise(mat((.62,.17,.045),.60),260,.10); ink=mat((.03,.03,.03),.7); ink2=mat((.55,.51,.44),.7)
rows=[('` 1 2 3 4 5 6 7 8 9 0 - ='.split()+['back','del'],[1]*13+[2,1]),(['tab']+list('QWERTYUIOP[]')+['\\','home'],[1.5]+[1]*12+[1.5,1]),(['caps']+list("ASDFGHJKL;'")+['enter','pg'],[1.75]+[1]*11+[2.25,1]),(['shift']+list('ZXCVBNM,./')+['shift','^','end'],[2.25]+[1]*10+[1.75,1,1]),(['ctrl','opt','cmd','','cmd','fn','ctrl','<','v','>'],[1.25]*3+[6.25]+[1]*6)]
def kcap(m,wu,x,y,z,lift,tilt):
    e=(wu-1)*u/2; R=[]; q=u*.47
    for i in range(4): t=i/3; h=q*(1-.03*t); R.append((h+e,h,10,.0+t*.012,0))
    for i in range(8): t=i/7; h=q*(.97-.22*t**.9); R.append((h+e,h,9-2*t,.012+t*(lift-.02),0))
    for i in range(1,7): a=i/6*math.pi/2; h=q*(.75-.055*(1-math.cos(a))); R.append((h+e,h,6.5,lift-.008+.008*math.sin(a),0))
    for i in range(1,14): t=i/14; h=q*.695*(1-t); R.append((h+e*(1-t),h+.0004,6,lift-.0085*(1-(1-t)**2),0))
    o=loft(R,72,m,loc=(x,y,z)); o.rotation_euler=(tilt,0,0); return par(o)
for j,(L,W2) in enumerate(rows):
    x=-W_/2; y=(2-j)*u; tilt=[.10,.05,0,-.04,-.07][j]; lift=[.088,.082,.076,.078,.080][j]
    for n,(lb,wu) in enumerate(zip(L,W2)):
        cx_=x+wu*u/2; x+=wu*u; m=kC if lb in('`','enter') else kA if len(lb)==1 and lb not in'^<>v' or lb=='' else kB
        kcap(m,wu,cx_,y,.150,lift,tilt)
        if lb:
            cu=bpy.data.curves.new('k','FONT'); cu.body=lb; one=len(lb)==1; cu.size=.050 if one else .030; cu.align_x='CENTER' if one else 'LEFT'; cu.align_y='CENTER'; cu.materials.append(ink if m is kA else ink2); o=bpy.data.objects.new('k',cu); o.location=(cx_ if one else cx_-(wu*u/2-.040),y+.010*math.cos(tilt)-lift*math.sin(tilt),.150+lift-.0045+.004*0); o.rotation_euler=(tilt,0,0); sc.collection.objects.link(o); par(o)
P0=Vector((KX[0]+.55,KX[1]+.44,.07)); cord([P0,P0+Vector((.02,.16,.0)),P0+Vector((.10,.34,-.045)),P0+Vector((.5,.55,-.05)),P0+Vector((1.1,.6,-.05)),P0+Vector((1.9,1.2,-.05)),P0+Vector((3,1.8,-.05))],.016,mat((.02,.02,.022),.7))
# 오브제: 돌 받침 위에 선 고리와 구슬
stone=noise(mat((.42,.35,.26),.7),16,.55,(.68,.61,.50),(1,1,7)); ox=.38 if tall else .18
box((.62,.44,.2),(ox,.55,.1),stone,rot=.12,bev=.02)
bpy.ops.mesh.primitive_torus_add(major_radius=.36,minor_radius=.105,major_segments=128,minor_segments=48,location=(ox,.55,.655),rotation=(math.pi/2,0,.42)); o=bpy.context.object; bpy.ops.object.shade_smooth(); mb=mat((.010,.010,.011),.16,coat=.5); b,nt=nodes(mb); tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.5; n.inputs['Detail'].default_value=10; n.inputs['Distortion'].default_value=.9; mm=nt.nodes.new('ShaderNodeMath'); mm.operation='SUBTRACT'; mm.inputs[1].default_value=.5; ab=nt.nodes.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.70,.66,.58,1); cr.color_ramp.elements[1].color=(.010,.010,.011,1); cr.color_ramp.elements[1].position=.011
nt.links.new(tc.outputs['Object'],n.inputs[0]); nt.links.new(n.outputs[0],mm.inputs[0]); nt.links.new(mm.outputs[0],ab.inputs[0]); nt.links.new(ab.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs['Base Color']); o.data.materials.append(mb)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.125,location=(ox+.62,.12,.125),segments=64,ring_count=32); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(rough(mat((.62,.43,.21),.2,1),3,.12,.2))
# 액자: 물 위에 뜬 달과 그 반영
w0,h0=1.5*FS,2.0*FS; wood=noise(mat((.05,.028,.015),.45),5,.1,(.10,.058,.03),(6,6,.6)); T=.055
for sx in(-1,1): box((T,.10,h0+T),(FX+sx*w0/2,2.05,FZ),wood,bev=.006)
for sz in(-1,1): box((w0-T,.10,T),(FX,2.05,FZ+sz*h0/2),wood,bev=.006)
box((w0,.02,h0),(FX,2.085,FZ),noise(mat((.74,.70,.62),.9),60,.05),bev=.001)
def flat(pts,c,y,rough=.95): mesh('art',[(FX+a*FS,y,FZ+b*FS) for a,b in pts],[tuple(range(len(pts)))],noise(mat(tuple(q*.80 for q in c),rough),34,.12,tuple(min(1,q*1.22+.006) for q in c)),smooth=False)
flat([(-.45,-.62),(.45,-.62),(.45,.66),(-.45,.66)],(.055,.075,.082),2.070)
flat([(.06+.235*math.cos(a/40*math.tau),.23+.235*math.sin(a/40*math.tau)) for a in range(40)],(.80,.42,.17),2.066)
flat([(-.45,-.62),(.45,-.62),(.45,-.12)]+[(.45-.9*i/30,-.12+.018*math.sin(i*.42)) for i in range(1,31)],(.022,.032,.036),2.064)
for k in range(9):
    z=-.165-.045*k; hw=(.225*(1-(k/10)**1.6)+.02)*(1 if k%2 else .78); d=.06+.02*math.sin(k*2.1); flat([(d-hw,z),(d,z-.010),(d+hw,z),(d,z+.010)],(.72,.36,.14),2.061)
gm=bpy.data.materials.new('g'); gm.use_nodes=True; nt=gm.node_tree; nt.nodes.clear(); a=nt.nodes.new('ShaderNodeBsdfTransparent'); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.055; ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0],mx.inputs[1]); nt.links.new(g.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0])
mesh('glass',[(FX-w0/2,2.035,FZ-h0/2),(FX+w0/2,2.035,FZ-h0/2),(FX+w0/2,2.035,FZ+h0/2),(FX-w0/2,2.035,FZ+h0/2)],[(0,1,2,3)],gm,smooth=False)
for a0,a1,b0,b1 in [(-.45,.45,-.64,-.62),(-.45,.45,.66,.68),(-.47,-.45,-.64,.68),(.45,.47,-.64,.68)]: flat([(a0,b0),(a1,b0),(a1,b1),(a0,b1)],(.88,.85,.78),2.062)
# 벽걸이 화분: 벽에 붙은 반달 그릇에서 덩굴이 늘어진다
cer=noise(mat((.60,.55,.47),.7),22,.12); v=[];f=[];N=40;prof=[(.02,-.50),(.17,-.47),(.32,-.36),(.42,-.18),(.45,0),(.415,0),(.38,-.1)]
for rr_,z in prof:
    for i in range(N+1): a=math.pi*i/N; v.append((rr_*math.cos(a),-rr_*.86*math.sin(a),z))
for a in range(len(prof)-1):
    for i in range(N): q=a*(N+1)+i; f.append((q,q+1,q+N+2,q+N+1))
mesh('pot',v,f,cer,loc=(PX,2.1,PZ)); box((.80,.02,.5),(PX,2.09,PZ-.2),cer,bev=.01)
mesh('soil',[(0,0,-.07)]+[(.4*math.cos(math.pi*i/20),-.34*math.sin(math.pi*i/20),-.07) for i in range(21)],[(0,i,i+1) for i in range(1,21)],mat((.02,.014,.01),1),loc=(PX,2.1,PZ))
def leafmat(c):
    m=mat(c,.38); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=0; nt=m.node_tree
    at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='lv'; sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(at.outputs['Vector'],sp.inputs[0])
    def M(op,a,b_=None):
        n=nt.nodes.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: nt.links.new(v,n.inputs[i])
        return n.outputs[0]
    aq=M('ABSOLUTE',sp.outputs[0]); mid=M('SUBTRACT',1,M('MULTIPLY',aq,16)); sv=M('SUBTRACT',M('MULTIPLY',M('ABSOLUTE',M('SINE',M('MULTIPLY',M('SUBTRACT',sp.outputs[1],M('MULTIPLY',aq,.24)),20))),-9),-1); v_=M('MAXIMUM',M('MAXIMUM',mid,M('MULTIPLY',sv,.5)),0)
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(v_,mx.inputs[0]); mx.inputs[6].default_value=(*c,1); mx.inputs[7].default_value=(c[0]*2.6+.06,c[1]*1.8+.07,c[2]*1.8+.03,1); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.006; bp.invert=True; nt.links.new(v_,bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); return m
LM=[leafmat(c) for c in((.050,.125,.035),(.075,.165,.045),(.035,.095,.034),(.12,.20,.06))]
def leaf(p,d,n,L):
    d=d.normalized(); s=d.cross(n).normalized(); n=s.cross(d); V=[];F=[];A,B=11,8; curl=U(.10,.38); fold=U(.10,.26); tw=U(-.12,.12)
    for i in range(A+1):
        t=i/A; w=.44*(math.sin(math.pi*min(1,t*.92+.08)**.62))**.9*(1-.25*t) if i<A else .004
        for j in range(B+1):
            q=j/B*2-1; a=t-.20*abs(q)**1.6*(1-t)**3+0*q; V.append(p+L*(d*a+s*(q*w)+n*(fold*abs(q)*w*1.2-curl*t*t-.05*math.sin(math.pi*t)*(1-abs(q))+tw*q*t*.5)))
    for i in range(A):
        for j in range(B): q=i*(B+1)+j; F.append((q,q+1,q+B+2,q+B+1))
    o=mesh('leaf',V,F,random.choice(LM)); at=o.data.attributes.new('lv','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',[c for i in range(A+1) for j in range(B+1) for c in (j/B*2-1,i/A,0)])
stem=mat((.09,.13,.04),.6)
def tube(P,r):
    c=bpy.data.curves.new('s','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; sp=c.splines.new('POLY'); sp.points.add(len(P)-1)
    for q,p in zip(sp.points,P): q.co=(*p,1)
    c.materials.append(stem); sc.collection.objects.link(bpy.data.objects.new('s',c))
def vine(x0,out,side,drop,L):
    P=[]; n=int(10+drop*13)
    for i in range(n+1):
        t=i/n; up=.16*math.sin(min(1,t*3.2)*math.pi)*(t<.32); x=x0+side*(1-math.exp(-t*4))+.05*math.sin(t*9+x0*7); y=1.78-out*(1-math.exp(-t*7)); z=PZ+up-drop*max(0,t-.12)**1.12; P.append(Vector((x,min(y,2.02),z)))
    tube(P,.009)
    for i in range(2,n+1):
        if random.random()<.12: continue
        sgn=1 if i%2 else -1; tan=(P[i]-P[i-1]).normalized(); d=Vector((sgn*U(.45,1.0),U(-.55,-.05),U(-.9,-.15)))+tan*.25; pe=P[i]+d.normalized()*U(.05,.11); tube([P[i],pe],.005)
        leaf(pe,d+Vector((0,0,-.35)),Vector((sgn*U(-.2,.5),-1,U(.1,.8))),L*U(.75,1.15)*(1-.35*i/n))
for a in [(-.34,.22,-.14,1.5,.27),(-.26,.40,-.10,2.3,.28),(.33,.24,.14,1.25,.27),(.25,.42,.10,1.75,.27)]: vine(PX+a[0],a[1],a[2],a[3]*(.82 if tall else .82),a[4])
for i in range(22):
    a=U(0,math.pi); q=U(.05,.32); b0=Vector((PX+q*math.cos(a),2.05-q*.6*math.sin(a),PZ-.05)); d=Vector((math.cos(a)*U(.4,1),-math.sin(a)*U(.2,1),U(.7,1.6))); b1=b0+d.normalized()*U(.14,.38); tube([b0,b1],.006); leaf(b1,d+Vector((0,-.3,-U(.1,.6))),Vector((U(-.4,.4),-1,U(.4,1.2))),U(.23,.32))
# 빛
def spot(loc,to,ang,e,col=(1,.74,.48),soft=.18):
    l=bpy.data.lights.new('s','SPOT'); l.energy=e; l.spot_size=math.radians(ang); l.spot_blend=.9; l.color=col; l.shadow_soft_size=soft
    o=bpy.data.objects.new('s',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
if light=='lamp' or close:
    p=bpy.data.lights.new('p','POINT'); p.energy=70; p.color=(1,.66,.38); p.shadow_soft_size=.24; o=bpy.data.objects.new('p',p); o.location=(LX,.7,1.17*K); sc.collection.objects.link(o)
    area((LX,.6,3.3),(LX,2,3.6),1.2,1.2,34,(1,.68,.42)); sc.collection.objects[-1].visible_camera=False
    area((-3.5,-5,4.6),(LX,.7,1),1.2,3.2,26,(1,.80,.62)); sc.collection.objects[-1].visible_camera=False
elif light=='moon': # 창살 그림자가 벽에 비스듬히 떨어진다
    l=bpy.data.lights.new('s','SUN'); l.energy=1.7; l.angle=math.radians(1.1); l.color=(.62,.80,1); o=bpy.data.objects.new('s',l); D=Vector((.62,1,-.42)); o.rotation_euler=D.to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    m=mat((0,0,0),1); yy=-9.0 if not tall else -9.; c=Vector((2.15 if not tall else 1.75,2.1,2.9 if not tall else 3.6))+D*(yy-2.1); 
    ww,hh=(5.2,4.6)
    def gb(x,z,sx,sz):
        box((sx,.04,sz),(c.x+x,yy,c.z+z),m,bev=.001); bpy.context.object.visible_camera=False
    gb(-22.6,0,40,60); gb(22.6,0,40,60); gb(0,32.3,60,60); gb(0,-32.3,60,60); gb(0,0,.16,hh+1); gb(0,.55,ww+1,.16)
    area((-6,-6,5),(1.5,1,1.5),5,5,22,(.55,.75,1)); sc.collection.objects[-1].visible_camera=False
elif light in('day','sky'): # day: 해가 창으로 든다. sky: 해 없이 하늘빛만(흐린 날)
    l=bpy.data.lights.new('s','SUN'); l.energy=5.2 if light=='day' else 0; l.angle=math.radians(.9); l.color=(1,.86,.68); o=bpy.data.objects.new('s',l); D=Vector((.62,1,-.42)); o.rotation_euler=D.to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    m=mat((0,0,0),1); yy=-9.; c=Vector((2.15 if not tall else 1.75,2.1,2.9 if not tall else 3.6))+D*(yy-2.1); ww,hh=(5.2,4.6)
    def gb(x,z,sx,sz):
        box((sx,.04,sz),(c.x+x,yy,c.z+z),m,bev=.001); g_=bpy.context.object
        for a in ('visible_camera','visible_diffuse','visible_glossy'): setattr(g_,a,False)
    gb(-22.6,0,40,60); gb(22.6,0,40,60); gb(0,32.3,60,60); gb(0,-32.3,60,60); gb(0,0,.16,hh+1); gb(0,.55,ww+1,.16)
    area((-6,-6,6),(1.5,1,1.5),6,6,900,(.86,.93,1)); sc.collection.objects[-1].visible_camera=False
    w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.86,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
elif light=='accent':
    spot((FX+.2,-.4,FZ+2.6),(FX,2.1,FZ-.05),44,420)
    spot((PX-1.2,-1.0,PZ+2.0),(PX,1.9,PZ-.55),42,520,(1,.82,.60))
if tall: cam((1.7,-15.5,3.3),(1.7,0,2.15),50,0,.0); sc.camera.data.sensor_fit='VERTICAL'; sc.camera.data.sensor_height=29
else: cam((1.0,-11.6,3.0),(1.0,0,1.62),46,-.05,.03)
C_=sc.camera.data; C_.dof.use_dof=light!='depth'; C_.dof.focus_distance=16.3 if tall else 12.3; C_.dof.aperture_fstop=.75
if close:
    pos,to,ln,fo={'books':((LX+.75,-3.3,1.45),(BX+.10,.8,.93),58,(BX+.3,.7,.9)),'keys':((KX[0]-1.35,-4.1,1.15),(KX[0]-.35,-1.2,.13),62,(KX[0]-.5,-1.4,.2)),'ring':((-1.0,-3.4,1.05),(.62,.5,.60),58,(.2,.3,.6))}[light]
    sc.collection.objects.unlink(sc.camera); cam(pos,to,ln); C_=sc.camera.data; C_.dof.use_dof=True; C_.dof.focus_distance=(Vector(fo)-Vector(pos)).length; C_.dof.aperture_fstop=.42
    if light=='books': area((LX-.2,-1.6,1.5),(BX+.4,.7,.9),.7,.9,16,(1,.72,.46)); sc.collection.objects[-1].visible_camera=False
    area((-4,-5,3),(1.5,.5,.8),3,3,30,(.55,.75,1)); sc.collection.objects[-1].visible_camera=False
if len(sys.argv)>6:
    x0,y0,x1,y1=map(float,sys.argv[6].split(',')); q=sc.render; q.use_border=True; q.use_crop_to_border=True; q.border_min_x=x0;q.border_max_x=x1;q.border_min_y=1-y1;q.border_max_y=1-y0
if light=='depth':
    # 카메라에서 먼 정도: 화면에서 살짝 움직일 때 쓴다
    dm=bpy.data.materials.new('d'); dm.use_nodes=True; nt=dm.node_tree; nt.nodes.clear(); cd=nt.nodes.new('ShaderNodeCameraData'); mr=nt.nodes.new('ShaderNodeMapRange'); e=nt.nodes.new('ShaderNodeEmission'); ou=nt.nodes.new('ShaderNodeOutputMaterial'); C=15.5 if tall else 11.6
    for i,v in ((1,C-3.2),(2,C+2.3),(3,1),(4,0)): mr.inputs[i].default_value=v
    nt.links.new(cd.outputs['View Z Depth'],mr.inputs[0]); nt.links.new(mr.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],ou.inputs[0]); bpy.context.view_layer.material_override=dm; c_=sc.cycles; c_.max_bounces=0; c_.samples=8; c_.use_denoising=False
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'
for _o in sc.collection.objects:
    if _o.type=="LIGHT": _o.visible_glossy=False
bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(out if out.endswith('.exr') else out+'.exr'); a=np.empty(im.size[0]*im.size[1]*4,'f'); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]
np.save(out.replace('.exr','')+'.npy',a.astype('f2'))
