# SPDX-License-Identifier: MIT
# Copyright (c) 2026 antonic841
"""阜阳三中 · 南门与九栋教学区基础版生成器

从空场景创建可编辑模型。进入仓库目录，执行以下命令。
blender --background --factory-startup --python-exit-code 1 --python build_school.py

运行环境为 Blender 5.3 自带的 Python。FY3_FONT 可指定本机中文字体。
输出在 build/fy3-teaching.blend。全校精修工程单独随版本发布。
"""
import bpy
from pathlib import Path
import os
if not bpy.app.background:
    raise RuntimeError("请在命令行以 --background 运行，避免替换打开的场景。")
here = Path(__file__).resolve().parent
out = here / "build"
out.mkdir(exist_ok=True)
target = out / "fy3-teaching.blend"
if target.exists():
    raise FileExistsError(f"{target} 已经存在。请先将原文件另存或改名。")


# 01  几何与材质工具  ──────────────────────────────────────
import math, sys, time, random as R, mathutils
from mathutils import Vector as V,Matrix,Quaternion
from math import sin,cos,pi,sqrt,atan2
from contextlib import contextmanager
tm=time.time()
def log(s):print(round(time.time()-tm,1),'///',s,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
scene.name='阜阳三中  ·  九栋教学区'
def collection(n,c=None):
 a=bpy.data.collections.new(n)
 (c if c is not None else scene.collection).children.link(a)
 return a
rr=R.uniform;ri=R.randint;pick=R.choice;tau=2*pi
R.seed(333)
X=4.05;Y=5.2;H=3.67;T=.24;E=X+T
def rot(a,axis='Z'):return Matrix.Rotation(a,4,axis)
def tr(p):return Matrix.Translation(V(p))
def mat4(p=(0,0,0),a=0):return tr(p)@rot(a)
M=Matrix.Identity(4)
@contextmanager
def at(x=0,y=0,z=0,a=0,axis='Z',m=None):
 global M
 old=M; M=M@tr((x,y,z))@(m if m is not None else rot(a,axis))
 try:yield
 finally:M=old
# Objects combine components with shared handling but preserve material and UV assignments
class Batch:
 def __init__(self,name,c,bev=0):
  self.name=name;self.c=c;self.bev=bev;self.mat=[];self.v=[];self.f=[];self.uv=[];self.ind=[];self.sm=[]
 def __enter__(self):
  global G,M
  self.outer=globals().get('G');G=self;self.org=M;M=Matrix.Identity(4)
  return self
 def vert(self,p):
  self.v.append(tuple(M@V(p)))
  return len(self.v)-1
 def face(self,idx,ma,uv=None,smooth=False):
  if ma not in self.mat:self.mat.append(ma)
  self.ind.append(self.mat.index(ma));self.f.append(tuple(idx))
  self.sm.append(smooth)
  self.uv.extend(uv if uv!=None else (QUV if len(idx)==4 else [(0,0)]*len(idx)))
 def __exit__(self,t,e,b):
  global G,M
  G=self.outer;M=self.org
  if e or not self.f:return
  mesh=bpy.data.meshes.new(self.name)
  mesh.from_pydata(self.v,[],self.f)
  for ma in self.mat:mesh.materials.append(ma)
  mesh.polygons.foreach_set('material_index',self.ind)
  mesh.polygons.foreach_set('use_smooth',self.sm)
  uv=mesh.uv_layers.new(name='UVMap')
  import numpy as np
  uv.uv.foreach_set('vector',np.array(self.uv,dtype='f').ravel())
  mesh.update()
  ob=bpy.data.objects.new(self.name,mesh);self.c.objects.link(ob);ob.matrix_world=self.org
  self.obj=ob
  if self.bev:
   bev=ob.modifiers.new('圆角  ·  边缘反光','BEVEL');bev.width=self.bev;bev.segments=2 if self.bev<.006 else 3
   bev.limit_method='ANGLE';bev.angle_limit=.69;bev.harden_normals=True;bev.use_clamp_overlap=True
def duplicate(ob,name,c):
 o=ob.copy();o.name=name;c.objects.link(o);o.matrix_world=M;return o
QUV=[(0,0),(1,0),(1,1),(0,1)]
def quad(pts,ma,uv=None,s=False):
 G.face([G.vert(p) for p in pts],ma,uv,s)
def panel(x,y,z,w,h,ma,sign=1):
 # faces toward local -Y for sign=+1
 a=w/2*sign;b=h/2
 quad([(x-a,y,z-b),(x+a,y,z-b),(x+a,y,z+b),(x-a,y,z+b)],ma)
def top(x,y,z,w,h,ma):
 quad([(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)],ma)
def B(x,y,z,w,d,h,ma,up=None):
 i=len(G.v);a=w/2;b=d/2;c=h/2
 for k in (-c,c):
  for m,n in [(-a,-b),(a,-b),(a,b),(-a,b)]:G.vert((x+m,y+n,z+k))
 for j in range(4):
  k=(j+1)%4;G.face((i+j,i+k,i+k+4,i+j+4),ma)
 G.face((i+3,i+2,i+1,i),ma);G.face((i+4,i+5,i+6,i+7),up if up!=None else ma)
def cube(lo,hi,ma):
 p=(V(lo)+V(hi))*.5;d=V(hi)-V(lo)
 B(*p,*d,ma)
def lathe(x,y,prof,ma,n=24,cap=True):
 # profile (z,r) increasing in z
 start=len(G.v)
 for z,r in prof:
  for i in range(n):G.vert((x+cos(tau*i/n)*r,y+sin(tau*i/n)*r,z))
 for j in range(len(prof)-1):
  for i in range(n):
   a=start+j*n+i;b=start+j*n+(i+1)%n;G.face((a,b,b+n,a+n),ma,None,True)
 if cap:
  G.face(range(start+n-1,start-1,-1),ma)
  q=start+(len(prof)-1)*n
  G.face(range(q,q+n),ma,[(.5+.5*cos(tau*i/n),.5+.5*sin(tau*i/n)) for i in range(n)])
def Z(x,y,z,r,h,ma,n=20,rt=None):
 lathe(x,y,[(z-h/2,r),(z+h/2,rt if rt is not None else r)],ma,n)
def C(p,q,r,ma,n=12,r2=None):
 v=V(q)-V(p)
 if v.length<.000001:return
 with at(*p,m=V((0,0,1)).rotation_difference(v.normalized()).to_matrix().to_4x4()):
  Z(0,0,v.length/2,r,v.length,ma,n,r2)
def bar(p,q,w,d,ma):
 v=V(q)-V(p)
 with at(*p,m=V((0,0,1)).rotation_difference(v.normalized()).to_matrix().to_4x4()):B(0,0,v.length/2,w,d,v.length,ma)
def tube(points,r,ma,n=10):
 for p,q in zip(points,points[1:]):C(p,q,r,ma,n)
def oval(x,y,z,rx,ry,rz,ma,n=16):
 with at(x,y,z,m=Matrix.Diagonal((rx,ry,rz,1))):
  lathe(0,0,[(sin(u*pi/12),cos(u*pi/12)) for u in range(-5,6)],ma,n)
def grid(w,h,xyz,ma,flip=False,s=True):
 base=len(G.v)
 for j in range(h+1):
  for i in range(w+1):G.vert(xyz(i/w,j/h))
 for j in range(h):
  for i in range(w):
   n=base+j*(w+1)+i;idx=[n,n+1,n+w+2,n+w+1]
   uv=[((i+a)/w,(j+b)/h) for a,b in QUV]
   if flip:idx.reverse();uv.reverse()
   G.face(idx,ma,uv,s)
def rounded(x,y,z,w,d,h,r,ma,up=None,n=5):
 # rounded footprint, top UV
 pts=[]
 for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for j in range(n+1):
   a=pi*.5*(i+j/n);pts.append(((w/2-r)*u+r*cos(a),(d/2-r)*v+r*sin(a)))
 base=len(G.v);N=len(pts)
 for k in [-1,1]:
  for a,b in pts:G.vert((a+x,b+y,z+k*h/2))
 for u in range(N):
  a=base+u;b=base+(u+1)%N;G.face((a,b,b+N,a+N),ma,None,True)
 G.face(range(base+N-1,base-1,-1),ma)
 G.face(range(base+N,base+2*N),ma if up==None else up,[(.5+a/w,.5+b/d)for a,b in pts])
def color(h):
 if not isinstance(h,str):return h
 s=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple((((x+.055)/1.055)**2.4 if x>.04045 else x/12.92) for x in s)+(1,)
def node(ma,name,loc):
 n=ma.node_tree.nodes.new('ShaderNode'+name);n.location=loc;return n
def link(ma,o,i):ma.node_tree.links.new(o,i)
def mat(name,col,rough=.5,metal=0,emit=0,tex=None,bump=None,coef=.5):
 m=bpy.data.materials.new(name);m.diffuse_color=color(col);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.location=(50,90);m.node_tree.nodes.get('Material Output').location=(400,90)
 bs.inputs['Base Color'].default_value=color(col);bs.inputs['Roughness'].default_value=rough
 bs.inputs['Metallic'].default_value=metal;bs.inputs['Specular IOR Level'].default_value=coef
 if emit:
  bs.inputs['Emission Color'].default_value=color(col);bs.inputs['Emission Strength'].default_value=emit
 if tex:
  im=node(m,'TexImage',(-460,315))
  im.image=bpy.data.images.load(str(here/'tex'/tex),check_existing=True);im.interpolation='Linear'
  link(m,im.outputs[0],bs.inputs['Base Color'])
  if emit:link(m,im.outputs[0],bs.inputs['Emission Color'])
 if bump:
  texc=node(m,'TexCoord',(-930,-250))
  n=node(m,'TexNoise',(-660,-250));n.inputs['Scale'].default_value=bump[0];n.inputs['Detail'].default_value=2
  link(m,texc.outputs['Object'],n.inputs[0])
  b=node(m,'Bump',(-250,-125));b.inputs['Strength'].default_value=bump[1];b.inputs['Distance'].default_value=bump[2]
  link(m,n.outputs[0],b.inputs['Height']);link(m,b.outputs[0],bs.inputs['Normal'])
 return m
def ink(tex,nm,rough=.44,emit=0,col='efece3'):return mat(nm,col,rough,emit=emit,tex=tex+'.png')
def glass(name,c,fac):
 ma=mat(name,c,.15,.18)
 bs=ma.node_tree.nodes.get('Principled BSDF')
 bs.location=(-300,380)
 trans=node(ma,'BsdfTransparent',(-300,570));trans.inputs[0].default_value=color('f3faf9')
 l=node(ma,'LayerWeight',(-790,550))
 add=node(ma,'Math',(-547,600));add.operation='MULTIPLY_ADD'
 link(ma,l.outputs['Fresnel'],add.inputs[0]);add.inputs[1].default_value=.65;add.inputs[2].default_value=fac
 mix=node(ma,'MixShader',(80,390));link(ma,add.outputs[0],mix.inputs[0]);link(ma,trans.outputs[0],mix.inputs[1]);link(ma,bs.outputs[0],mix.inputs[2])
 link(ma,mix.outputs[0],ma.node_tree.nodes.get('Material Output').inputs[0]);ma.diffuse_color=(*color(c)[:3],.19)
 return ma


# 02  楼栋尺寸、轴网与分组  ──────────────────────────────────────
from math import radians,atan,ceil,floor,exp,hypot
import numpy as np
south = True
gateY=66.12;rockY=101.;fenceY=121.4
if south:scene.name='阜阳三中  ·  南门与九栋教学区'
D=3.90
Z0=.24
N=5
pitch=3.56
rw=pitch*3
sw=3.96
passage=3.46
lane=11.24
front=lane*.5
inner=9.08
stub=inner+sw+rw*2
spine=stub+passage/2
riseX=stub+passage+sw*.5
edgeX=stub+passage+sw+3*rw+sw
rowsY=[-55.,-20.,20.,55.]
masterHalf=27.15
H0=Z0+D*N
R.seed(319)
master=collection('01  清颍楼  ·  中轴主楼')
wings=collection('02  两翼  ·  八栋五层教学楼')
bridges=collection('03  连廊  ·  纵廊与东西支廊')
banners=collection('04  高考  ·  可整体关闭的红底金字竖幅')
sites=collection('05  中轴与四方庭院')
greenery=collection('06  乔木与绿篱')
beyond=collection('07  校园外缘  ·  背景')
views=collection('08  机位与日光')
def copyAt(ob,c,nm=None):
 o=ob.copy();o.name=nm or ob.name;c.objects.link(o)
 o.matrix_world=M@ob.matrix_world;return o
def put(name,c,me,xyz,scale=(1,1,1),a=0):
 ob=bpy.data.objects.new(name,me);c.objects.link(ob)
 ob.matrix_world=M@mat4(xyz,a)@Matrix.Diagonal((*scale,1));return ob
def inst(nm,c,me):
 ob=bpy.data.objects.new(nm,me);c.objects.link(ob);ob.matrix_world=M;return ob


# 03  砖缝与材质节点  ──────────────────────────────────────
def basic(name,h,rough=.65,metal=0,blur=0):
 return mat(name,h,rough,metal,bump=(47,.23,blur)if blur else None)
def sock(ma,n):return ma.node_tree.nodes.get('Principled BSDF').inputs[n]
def mult(ma,A,B,op,loc=(-400,80)):
 n=node(ma,'Math',loc);n.operation=op
 for i,p in enumerate([A,B]):
  if type(p) in [int,float]:n.inputs[i].default_value=p
  else:link(ma,p,n.inputs[i])
 return n.outputs[0]
def mixc(m,f,a,b,x=-245,y=220,op='MIX'):
 n=node(m,'MixRGB',(x,y));n.blend_type=op
 for i,v in enumerate([f,a,b]):
  if type(v)==str:n.inputs[i].default_value=color(v)
  elif type(v) in [int,float]:n.inputs[i].default_value=v
  else:link(m,v,n.inputs[i])
 return n.outputs[0]
def pos(m):return node(m,'NewGeometry',(-1550,190)).outputs[0]
def vec(m,v,sc,xy=(-1170,-240)):
 n=node(m,'VectorMath',xy);n.operation='MULTIPLY';n.inputs[1].default_value=sc
 link(m,v,n.inputs[0]);return n.outputs[0]
def ramps(m,c,pts,x=-525,y=80):
 n=node(m,'ValToRGB',(x,y));link(m,c,n.inputs[0]);cr=n.color_ramp
 for i,(u,col) in enumerate(pts):
  a=cr.elements[i] if i<2 else cr.elements.new(u)
  a.position=u;a.color=color(col) if type(col)==str else (col,col,col,1)
 return n.outputs[0]
def noise(m,v,f,det=4,rough=.65,x=-925,y=0):
 n=node(m,'TexNoise',(x,y));link(m,v,n.inputs[0]);n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough
 return n.outputs[0]
def relief(m,v,dist=.007,strength=.35):
 b=node(m,'Bump',(-183,-294));b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=dist
 link(m,v,b.inputs['Height']);link(m,b.outputs[0],sock(m,'Normal'))
def bond(nm,c,d,j,sc=.232):
 m=basic(nm,c,.56)
 p=pos(m)
 dot=node(m,'VectorMath',(-1360,570));dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(1,1,0);link(m,p,dot.inputs[0])
 sep=node(m,'SeparateXYZ',(-1380,298));link(m,p,sep.inputs[0])
 cmb=node(m,'CombineXYZ',(-1140,470));link(m,dot.outputs['Value'],cmb.inputs[0]);link(m,sep.outputs[2],cmb.inputs[1])
 nt=node(m,'TexBrick',(-806,650));link(m,cmb.outputs[0],nt.inputs[0])
 for k,val in [('Color1',color(c)),('Color2',color(d)),('Mortar',color(j)),('Scale',1.),('Brick Width',sc),('Row Height',.073),('Mortar Size',.0028),('Mortar Smooth',.58)]:nt.inputs[k].default_value=val
 fl=noise(m,vec(m,p,(2.7,2.7,.32)),3.1)
 so=ramps(m,fl,[(.25,'91827c'),(.57,'faf9f6')],-686,-41)
 link(m,mixc(m,.54,nt.outputs[0],so,op='MULTIPLY'),sock(m,'Base Color'))
 relief(m,mult(m,1,nt.outputs[1],'SUBTRACT',(-483,-348)),.003,.46)
 return m
def stri(nm,a,b,f,sc=(1,1,1),ro=.72,mt=0,bump=.004):
 m=basic(nm,a,ro,mt)
 p=pos(m);nv=noise(m,vec(m,p,sc),f,5,.64)
 link(m,ramps(m,nv,[(.26,a),(.66,b)],-561,253),sock(m,'Base Color'))
 if bump:relief(m,nv,bump)
 return m


# 04  饰面与配色  ──────────────────────────────────────
# Exterior palette. Field brick is mapped in real world units.
pier=bond('灰紫面砖  /  窗间墙','716c6a','908a89','615b5c',.246)
tower=bond('清颍楼  /  浅灰砖','8f8a87','aaa5a2','817d7c',.24)
gable=bond('粉灰横条砖  /  山墙','8a817e','aba6a0','77716f',.251)
ash=bond('外廊浅面砖','a09991','b5b0ac','696464',.228)
inside=bond('楼梯间赤陶砖','88594c','a47465','795349',.21)
stone=stri('水磨石  /  灰','85827e','b6b3ad',3.2)
stonefloor=stri('灰砂防滑板','999590','bfbbb1',5.1)
concrete=stri('廊梁  /  清水混凝土','bcb6ae','dfdcd7',2.3,(4,4,.8))
ivory=stri('象牙白墙裙','cec9c1','efede6',1.83,(2,2,.55))
trim=stri('窗楣与雨披','c6bfb5','ece9e4',5.6,(2,2,.23))
dirt=stri('雨痕','635b59','928981',5.6,(2,2,.17))
plaster=basic('天棚灰浆','e3dfd8',.89)
al=basic('深色铝合金','303439',.36,.42)
alu=basic('香槟银窗套','9d9c96',.32,.49)
iron=basic('铅灰喷涂钢材','3e4446',.34,.5)
umber=basic('镂空花格  /  暗红','593d36',.49,.23)
rust=stri('暖红百叶','644238','8b5745',4.1,(1,.35,.38),.52,.12)
grey=basic('落水管','716b65',.49,.37)
dark=basic('背光缝','181a1b')
rib=basic('磨砂挡脚','6c6764')
salmon=bond('窗洞  /  陶土色','a46856','c17e63','9d6354',.27)
wood=basic('暖木屋檐','976042',.68)
baseTile=stri('老灰瓦','514d49','8c8073',4.62,(1.7,1.7,.69),.54)
tiles=[stri('筒瓦  ·  烟灰 '+str(i+1),a,b,4.6,(1.8,1.8,.68),.58) for i,(a,b) in enumerate([('4c4945','82776b'),('5e534a','887b6c'),('555253','8a8275'),('615750','978c79')])]
white=basic('石灰','f1eee2')
blue=basic('教室门  /  浅蓝灰','778d99',.4,.14)
green=basic('门楣绿','314b41')
red=basic('砖红','b7342f',.52)
edge=basic('磨砂银','bfc1c2',.35,.52)
brass=basic('楼名牌  /  拉丝金','e9bd69',.3,.54)
maroon=basic('深红烤漆字','a31b28',.33,.19)
alabaster=basic('校名字架','d2d0ca',.4,.22)
signblack=basic('墨字','262323',.66)
silk=mat('绛红旗布','d61530',.76,emit=.045,bump=(145,.15,.0014))
sock(silk,'Sheen Weight').default_value=.13
silkEdge=mat('旗布锁边','a81629',.64)
gold=mat('丝网印字  /  麦穗黄','ffcf52',.61,emit=.17)
goldlit=mat('鎏金边','e8b966',.51,.2)
glints=mat('教室暖灯','ffebc9',.45,emit=.98)
def tint(k,hexcol):
 m=mat('灰绿玻璃  /  %d'%k,hexcol,.125,.60,emit=.151)
 p=pos(m)
 a=noise(m,vec(m,p,(.91,.91,.193)),1.75,3,.62)
 link(m,ramps(m,a,[(.2,.067),(.72,.232)]),sock(m,'Roughness'))
 relief(m,a,.0016,.11)
 mix=node(m,'MixShader',(283,255));mix.inputs[0].default_value=[.51,.67,.57,.71,.42,.55][k]
 tr=node(m,'BsdfTransparent',(-281,513));tr.inputs[0].default_value=color('baccce')
 link(m,tr.outputs[0],mix.inputs[1]);link(m,m.node_tree.nodes.get('Principled BSDF').outputs[0],mix.inputs[2])
 link(m,mix.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
 return m
glassSet=[tint(i,h)for i,h in enumerate(['3b5155','516462','596e70','475d61','596462','3c5156'])]
screen=[basic('阴影内衬',i)for i in ['1e2829','202a2d','353d40','404846']]
folds=[mat('半掩窗帘',i,.83,emit=.26)for i in ['a5a69d','80908e','c2bcae','718585','849396']]
boards=[basic('走廊宣传栏',i)for i in ['8cbdaf','95b5c3','e2c586','c78569','829493']]


# 05  栏杆、窗框与檐口  ──────────────────────────────────────
# Reusable exterior components
sashR=R.Random(1855)
curtight=[mat('浅麻织物  /  帘褶',col,.93,emit=.465) for col in ['c3bfb6','aea99d','a4b0ad','999083','cbb9ad']]
notices=mat('值日表  /  暖白卡纸','f1eae0',.89,emit=.21)
proto=bpy.data.collections.new('构件暂存')
def grille(x,y,z,w,h,unit=.74,ma=umber,size=.054):
 with at(x,y,z):
  for sign in [-1,1]:
   for j in range(-18,19):
    d=j*unit
    a=max(-w/2,-h/2-d);b=min(w/2,h/2-d)
    if b-a<.02:continue
    bar((a,sign*size*.47,sign*(a+d)),(b,sign*size*.47,sign*(b+d)),size,size,ma)
   B(sign*w/2,0,0,.07,.082,h,ma);B(0,0,sign*h/2,w+.06,.082,.068,ma)
def rail(x,y,z,w,h=1.11,m=iron,step=.125):
 B(x,y,z+h,w,.077,.075,m)
 for zh in (.123,h-.182):B(x,y,z+zh,w,.039,.035,m)
 ct=max(2,round(w/step))
 for k in range(ct+1):
  thick=(k%9==0 or k==ct)
  d=.048 if thick else .018
  B(x+w*(k/ct-.5),y,z+(h*.5 if thick else h*.5-.021),d,d+.006,h if thick else h-.31,m)
def frame(x,y,z,w,h,t,ma,dep=.077):
 for j in [-1,1]:
  B(x+j*(w-t)/2,y,z,t,dep,h,ma)
  B(x,y,z+j*(h-t)/2,w-2*t,dep,t,ma)
def lightwin(x,y,b,w,h,ma=al,div=3,mode=0):
 # Metal sash with top-light, sliding mullion and varied curtain depth
 with at(x,y,b):
  pane=pick(glassSet)
  B(0,.51,h/2,w+.018,.1,h+.022,pick(screen))
  openSash=ma==al and w<2.7 and w>2.1 and div==2 and sashR.random()<.274
  if openSash:
   side0=sashR.choice([-1,1])
   pull=sashR.uniform(.117,.666)
   midline=.705*h
   for x0,dep in [(-side0*w/4,.012),(side0*(w/4-pull),-.021)]:
    panel(x0,dep,midline*.5,w*.5-.075,midline-.054,pane)
    frame(x0,dep,midline*.5,w*.5,midline,.039,al,.048)
   panel(0,.014,(midline+h)*.5,w-.044,h-midline-.051,pane)
  else:panel(0,.014,h*.5,w-.036,h-.03,pane)
  if ma==al and w>2.18:
   # Sill seal, lower rollers, folded curtains and visible timetable slips
   for s in [-1,1]:
    B((w/2-.074)*s,-.024,h*.5,.014,.072,h-.024,iron)
    B(0,.052,.071,w-.071,.021,.039,al)
   if sashR.random()<.31:
    qx=sashR.choice([-1,1])*sashR.uniform(.62,.976)
    B(qx,.118,.317,.218,.008,.297,notices)
    for k in range(5):B(qx,.111,.397-.037*k,.173,.004,.013,grey)
   if sashR.random()<.112:
    for k in range(2):B(sashR.uniform(-.69,.61),.381,1.796+.162*k,.786,.021,.022,glints)
  frame(0,0,h/2,w,h,.063,ma,.115)
  mid=.705*h
  if mode!=1:
   B(0,-.022,mid,w-.105,.13,.073,ma)
   if div>=3:
    B(rr(-.058,.058),-.033,(mid+h)*.5,.054,.079,h-mid-.039,ma)
   for i in range(1,div):
    X=w*(i/div-.5)
    B(X,-.024,mid*.5,.049,.082,mid-.062,ma)
    B(X+.031,-.074,mid*.49,.018,.025,.13,al)
  else:
   for i in range(1,div):B(w*(i/div-.5),-.02,h*.5,.042,.069,h-.06,ma)
  if R.random()<.92:
   side=pick([-1,1]);tint0=pick(folds)
   amount=rr(.06,.25) if R.random()<.685 else rr(.30,.91)
   nfold=round(amount*w/.087)+3
   xoff=sashR.uniform(.004,.079)
   for i in range(nfold):
    x1=side*(.5-i*amount/nfold)*w;x2=side*(.5-(i+1)*amount/nfold)*w
    d1=.147+(.051 if i%2 else 0);d2=.147+(.051 if not i%2 else 0)
    quad([(x1-side*xoff,d1,.018),(x2-side*xoff,d2,.018),(x2,d2,h-.038),(x1,d1,h-.038)],tint0 if i%2 else curtight[(nfold//3)%5])
  B(0,-.011,-.046,w+.141,.37,.11,trim)
  B(0,-.192,-.095,w+.134,.025,.032,dirt)
def roomBay():
 w=pitch;clear=w-.74;gl=clear-.263
 B(0,.386,.485,clear+.15,.496,.97,ivory)
 B(0,.29,3.41,clear+.13,.47,.577,ivory)
 B(0,-.014,.256,clear+.099,.27,.542,trim)
 B(0,-.129,.568,clear+.092,.22,.079,white)
 for side in [-1,1]:
  B(side*(clear*.5-.049),.214,1.965,.174,.588,3.493,trim)
  B(side*(clear*.5-.132),.255,2.07,.045,.366,2.312,ivory)
  B(side*(clear*.5-.115),-.074,1.867,.02,.043,3.488,dirt)
 lightwin(0,.254,1.017,gl,2.175,al,pick([2,2,3]))
 B(0,.098,.914,clear-.082,.554,.127,trim)
 B(0,-.156,.856,clear-.099,.068,.025,dirt)
 B(0,.748,1.81,w,.105,3.658,plaster)
def wallUnit(i):
 with Batch('标准教室  /  三开间及廊侧两樘门 %02d'%i,proto) as p:
  for j in (-1,0,1):
   with at(j*pitch):roomBay()
  B(0,4.223,-.118,rw,8.601,.236,concrete,stonefloor)
  B(0,4.22,3.701,rw,8.51,.085,plaster)
  B(0,8.431,1.79,rw,.277,3.716,ash)
  B(0,8.592,.066,rw,.06,.132,rib)
  for side in [-1,1]:
   B(side*(rw*.5-.097),4.39,1.833,.18,8.219,3.666,inside)
   x=side*(rw*.5-.921)
   B(x,8.603,1.365,1.22,.083,2.73,al)
   B(x,8.666,1.112,1.087,.076,2.19,blue)
   B(x,8.673,2.469,1.076,.08,.409,screen[1])
   B(x,8.722,1.503,.396,.044,.507,al)
   B(x,8.75,1.503,.343,.03,.449,green)
   B(x-.399,8.736,.984,.134,.051,.037,alu)
   B(x-side*.692,8.844,2.477,.053,.488,.266,blue)
   B(x-side*.692,8.849,2.48,.061,.458,.195,white)
  with at(0,8.698,0,pi):
   for j in [-1,0,1]:
    x=j*2.526
    B(x,.083,1.872,1.841,.108,1.665,screen[1])
    panel(x,.018,1.872,1.814,1.631,glassSet[abs(j)])
    frame(x,-.016,1.873,1.883,1.698,.062,al,.088)
    B(x,-.023,1.872,.052,.076,1.65,al);B(x,-.022,1.72,1.863,.08,.065,al)
    if j:
     B(x*.5,0,1.733,.614,.05,1.367,white)
     B(x*.5,-.03,1.79,.577,.015,1.126,pick(boards))
     for k in range(4):B(x*.5,-.044,1.44+.189*k,.448,.009,.058,plaster)
  B(0,8.741,3.143,rw,.28,.124,al)
  for k in range(5):
   x=-4.36+k*2.18
   B(x,8.729,3.063,.038,.367,.033,iron)
   Z(x,8.888,3.339,.009,.545,grey,6)
  for x in [-3.342,3.342]:
   C((x,8.903,3.11),(x,8.903,2.912),.012,iron)
   Z(x,8.903,2.913,.049,.078,white,8)
   oval(x,8.903,2.836,.041,.041,.068,glints,8)
 return p.obj.data
def gableEnd(x,y0,wide,z0,h,ma):
 # extruded triangular masonry underneath roof
 for q in [-1,1]:
  i=[G.vert((x+q*.133,y0+a,z0+b)) for a,b in [(-wide/2,0),(wide/2,0),(0,h)]]
  G.face(i if q>0 else i[::-1],ma)
def pitched(L,W,z,rise,style=0):
 # chinese double pitch roof with distinct tapered tile courses, caps and drip trim
 L+=.49;half=W/2+.74;alpha=atan(rise/half);runlen=hypot(half,rise)
 B(0,0,z+.03,L,2*half,.22,wood)
 B(0,0,z+.16,L+.046,2*half+.025,.15,dirt)
 count=round((L-.23)/.241)
 for s in [-1,1]:
  with at(0,s*half*.5,z+.237+.5*rise,-s*alpha,'X'):
   B(0,0,0,L,runlen+.026,.138,baseTile)
   for i in range(count):
    x=(i+.5-count*.5)*(L-.23)/count
    C((x,-runlen/2-.032,.075),(x,runlen/2+.032,.075),.085,pick(tiles),7)
   for k in range(1,int(runlen/.395)):
    B(0,s*(runlen/2-k*.395),.082,L-.1,.023,.035,dirt)
   for a in [-1,1]:
    B(a*(L/2-.063),0,.143,.23,runlen+.13,.496,gable)
    B(a*(L/2-.063),0,.41,.287,runlen+.183,.075,baseTile)
  gableEnd(s*(L/2-.09),0,2*half,z+.222,rise,gable)
  B(0,half*s,z+.082,L+.025,.086,.205,al)
  B(0,(half+.035)*s,z+.183,L-.16,.092,.056,dirt)
 C((-L/2-.056,0,z+.365+rise),(L/2+.056,0,z+.365+rise),.158,tiles[0],10)
def brackets(x,y,z):
 B(x,y,z,.12,.517,.083,iron)
 B(x,y+.196,z,.21,.041,.231,iron)
 bar((x,y-.22,z),(x,y+.19,z-.22),.032,.049,iron)


# 06  双跑楼梯  ──────────────────────────────────────
def landing(x,w,c,fl):
 z=0
 with at(x,0,z):
  with Batch('楼梯间 · %d层双跑与平台'%(fl+1),c) as part:
   for s in [-1,1]:
    B(s*(w/2-.079),4.271,1.835,.158,8.542,3.67,inside)
    B(s*(w/2-.041),8.546,1.835,.231,.281,3.67,ash)
    B(s*(w/2-.169),4.23,.071,.048,8.223,.142,rib)
   B(0,1.297,D*.5+.45,w-.269,.087,.058,iron)
   B(0,2.089,D*.5-.106,w-.259,1.788,.212,stone)
   B(0,2.089,D*.5-.008,w-.27,1.788,.02,stonefloor)
   B(0,7.221,-.115,w,2.66,.23,stone,stonefloor)
   B(0,5.976,-.229,w,.233,.379,ivory)
   if fl==0:B(0,2.982,-.115,w,6,.23,stone,stonefloor)
   if fl==4:
    B(0,2.979,3.788,w,6.021,.236,plaster)
    B(0,2.965,1.821,w,.181,3.689,inside)
   # X shaped grille at the outer face
   l=w-.774;h=3.517
   for offset in [-1,1]:
    for j in range(-6,7):
     mid=.812*j
     aa=max(-l/2,-h/2-mid);bb=min(l/2,h/2-mid)
     if bb-aa<.15:continue
     bar((aa,-.004+offset*.024,1.927+offset*(aa+mid)),(bb,-.004+offset*.024,1.927+offset*(bb+mid)),.054,.054,umber)
   B(0,0,.176,l+.104,.113,.109,iron)
   B(0,0,.354,l+.073,.113,.033,rust)
   for s in [-1,1]:B(s*(l/2-.003),0,1.951,.063,.095,3.626,iron)
   B(0,.102,.036,l+.058,.656,.268,trim)
   B(0,1.277,D*.5+.952,l,.105,.059,iron)
   for j in range(22):B((j-10.5)*l/22,1.277,D*.5+.465,.026,.031,.942,iron)
   for side in [-1,1]:
    for k in range(3):
     xx=side*(w/2-.215);yy=5.91-k*1.13
     zz=1.826+k*.633
     if fl==4:zz=1.684
     with at(xx,yy,zz,-pi*.5*side):
      B(0,0,0,.668,.047,1.014,red if k!=1 else wood)
      B(0,-.025,0,.632,.02,.981,ivory)
      panel(0,-.037,0,.585,.893,boards[(2+k+fl)%5])
   B(0,8.476,3.396,w,.27,.548,ash)
   B(0,8.644,3.168,.417,.078,.155,green)
   if fl<4:
    # ascending on right viewed from corridor (-Y toward stairs)
    for side in [-1,1]:
     step=.264;rise=D/24; length=12*step
     W=w/2-.266
     topy=6.06 if side>0 else 6.06-length
     def p(u,dx=0,dz=0):return (side*(W/2+.082)+dx,topy-side*u*step,(0 if side>0 else D/2)+u*rise+dz)
     for i in range(12):
      B(*p(i+.5,dz=-.051),W,.265,.253,stone,stonefloor)
      B(*p(i+.116,dz=.146),W-.063,.021,.006,iron)
      B(*p(i+.232,dz=.127),W-.064,.013,.005,grey)
     with at(*p(6,dz=-.139),-side*atan(rise/step),'X'):
      B(0,0,0,W,sqrt(D*D/4+length*length),.145,plaster)
     xx=-side*(W*.5-.042)
     for i in range(25):
      u=i*.5
      B(*p(u,xx,.54),.023 if i%6 else .047,.02 if i%6 else .047,1.019,iron)
     for h0,size in [(.178,.039),(.858,.034),(1.05,.077)]:
      bar(p(0,xx,h0),p(12,xx,h0),size,size*.79,iron)
     for u in [0,12]:
      Z(*p(u,xx,.535),.036,1.093,iron)
    B(0,2.892,2.99,.278,.064,.052,iron)
   else:
    for j in range(2):
     B(w*.25,6.103,.158+j*.88,w/2,.043,.053,iron)
    for j in range(14):B(w*.5/14*(.5+j),6.1,.524,.028,.029,1.034,iron)
    # guard along open stair void of return flight
    B(0,4.48,1.035,.057,3.148,.049,iron)
    for j in range(25):B(0,3.0+j*.125,.516,.028,.026,1.034,iron)

 return part.obj.data


# 07  两翼八栋五层教学楼  ──────────────────────────────────────
roomMesh=[wallUnit(i+1)for i in range(18)]
stairMesh=[landing(0,sw,proto,i)for i in range(5)]
def intervals(isLong):
 cuts=[];bays=[];st=[riseX,edgeX-sw/2]
 if isLong:
  st=[inner+sw*.5]+st
  cuts.append((inner,stub))
  bays+= [inner+sw+(i+.5)*rw for i in range(2)]
 cuts.append((stub+passage,edgeX))
 bays+=[stub+passage+sw+(i+.5)*rw for i in range(3)]
 post=[p for x in st for p in (x-sw/2,x+sw/2)]
 post+=[r+v*pitch for r in bays for v in (-1.5,-.5,.5,1.5)]
 return cuts,bays,st,sorted(set(round(i,3)for i in post))
def shell(isLong):
 pieces,rooms,stairs,post=intervals(isLong)
 start=inner if isLong else stub
 with Batch('廊板与灰砖柱',proto) as p:
  # Gallery along the back, open at the axis between the short and long halves
  B((start+edgeX)/2,front,.04,edgeX-start+.38,lane+.19,.295,stone)
  for a,b in pieces:
   mid=(a+b)/2
   for f in range(6):
    z=Z0+f*D
    B(mid,.09,z-.04,b-a,.52,.389,trim)
    B(mid,-.187,z+.143,b-a,.135,.093,ivory)
    B(mid,-.159,z-.253,b-a,.13,.055,dirt)
    if f==5:B(mid,4.19,z-.127,b-a,8.72,.231,plaster)
  for k,x in enumerate(post):
   B(x,-.062,Z0+2.5*D,.707,.628,5*D,pier)
   B(x,-.351,Z0+2.5*D,.565,.113,5*D,pier)
   B(x,lane-.195,Z0+2.5*D,.541,.566,5*D,pier)
   for f in range(1,5):
    z=Z0+f*D
    B(x,-.389,z,.708,.047,.033,al)
    B(x,lane+.087,z,.554,.044,.035,iron)
   if k%4==2:
    Z(x+.371,-.229,Z0+2.47*D,.07,D*4.94,grey,10)
    for j in range(10):Z(x+.371,-.229,Z0+j*1.95+.61,.085,.048,iron,10)
  for a,b in ([(inner,stub)] if isLong else [])+[(stub+passage,edgeX)]:
   for x,t in [(a,-1),(b,1)]:
    B(x,4.281,Z0+2.5*D,.409,8.603,5*D,gable)
    if abs(x-edgeX)<.1 or abs(x-inner)<.1:
     B(x,9.91,Z0+2.5*D,.356,2.82,5*D,gable)
     for i in range(5):
      z=Z0+i*D
      B(x,front,z+.06,.487,lane+.1,.043,grey)
      B(x+t*.212,9.711,z+1.96,.076,.913,1.907,al)
      B(x+t*.255,9.711,z+1.96,.046,.793,1.74,glassSet[1])
      B(x+t*.29,9.711,z+2.293,.046,.793,.057,iron)
      B(x+t*.306,9.711,z+.976,.291,1.074,.143,trim)
     Z(x+t*.29,.82,Z0+2.491*D,.081,4.982*D,grey,10)
     if not south or abs(x-inner)>.1:
      B(x+t*.41,8.31,Z0+3.8*D,.681,2.18,1.062,wood)
      B(x+t*.422,8.31,Z0+3.944*D,.696,2.291,.078,iron)
  if not isLong:
   B(stub,.073,Z0+2.5*D,.464,.607,5*D,pier)
   B(stub,lane-.194,Z0+2.5*D,.487,.572,5*D,pier)
   B(stub,4.258,Z0+2.5*D,.24,8.25,5*D,gable)
  for f in range(6):
   z=Z0+f*D
   B((start+edgeX)/2,lane-1.303,z-.129,edgeX-start,2.816,.245,plaster,stonefloor)
   B((start+edgeX)/2,lane-.136,z-.245,edgeX-start,.375,.52,trim)
   B((start+edgeX)/2,lane+.047,z-.085,edgeX-start,.082,.092,white)
   B(spine,4.241,z-.147,passage,8.53,.289,concrete,stonefloor)
   B(spine,.063,z-.274,passage,.397,.48,concrete)
   if f==5:continue
   # bridge access stays clear through every floor at the spine
   if not isLong:
    with at(stub,9.91,z,pi/2):rail(0,0,.05,2.55)
   for a,b in zip(post,post[1:]):
    if abs((a+b)/2-spine)<.2:continue
    x=(a+b)/2
    B(a,9.84,z+3.50,.34,2.84,.36,plaster)
    Z(x,9.849,z+3.593,.134,.097,white,12)
    if f:
     B(x,lane-.19,z+.108,b-a-.525,.255,.213,stone)
     rail(x,lane-.194,z+.182,b-a-.53,1.047)
    else:
     B(x,lane+.204,z-.178,b-a-.505,.487,.216,stone)
  # spine cap between gabled slabs
  B(spine,front,H0+.065,passage+.044,lane+.38,.176,stone)
  for s in [-1,1]:B(spine,front+s*(front+.179),H0+.229,passage+.149,.16,.413,ash)
 with Batch('灰瓦、木色出檐与山墙',proto) as roof:
  for a,b in pieces:
   with at((a+b)*.5,front):pitched(b-a,lane,H0,1.42)
 return p.obj.data,roof.obj.data
models=[shell(False),shell(True)]
blocks=[];roomCount=0;stairsTotal=0
for s,label in [(-1,'A'),(1,'B')]:
 for row,y in enumerate(rowsY):
  isLong=row in (0,3)
  code=label+str(row+1)
  prefix=code+('  长楼' if isLong else '  短楼')
  pieces,rooms,stairs,post=intervals(isLong)
  c=collection(prefix+'  /  五层 · 每层'+('五' if isLong else '三')+'间',wings)
  c['代号']=code;c['层数']=5;c['每层教室数']=len(rooms);c['楼梯数']=len(stairs);c['连廊中心线 X']=spine*s
  floorcol=[collection(code+'  ·  '+str(f+1)+' 层',c) for f in range(5)]
  staircol=collection(code+'  ·  双跑楼梯与斜格栅',c)
  with at(0,y-front,0,m=Matrix.Diagonal((s,1,1,1))):
   for nm,me in zip(['青砖柱梁与栏杆','悬山瓦顶'],models[int(isLong)]):inst(code+'  /  '+nm,c,me)
  for j,f in enumerate(floorcol):
   with at(0,y-front,Z0+j*D):
    for r,x in enumerate(rooms):
     with at(s*x):
      o=inst('%s  ·  %d层  ·  第%d间  /  门窗外壳'%(code,j+1,r+1),f,pick(roomMesh))
      o['类型']='教室外壳';o['层']=j+1;roomCount+=1
    for r,x in enumerate(stairs):
     with at(s*x):
      o=inst('%s  ·  %d层  ·  %s梯'%(code,j+1,('内','中','外')[r] if isLong else ('内','外')[r]),staircol,stairMesh[j])
      o['类型']='双跑楼梯';o['层']=j+1;stairsTotal+=int(j==0)
  blocks.append((code,s,y,row,isLong,post,c))
# Close the spine at the four short ends, keeping all four future sites free.
ochre=basic('浅赭色挡板','c0804c',.52,.17)
for code,s,y,row,L,post,c in blocks:
 if L:continue
 with at(s*stub,y-front+4.258,0,-s*pi/2):
  with Batch(code+'  /  朝庭院山墙、设备窗与首层门',c):
   x0=4.129
   def line(x):return H0+1.031+.161*s*x
   vx=[(-x0,H0-.028),(x0,H0-.028),(x0,line(x0)),(-x0,line(-x0))]
   a=[G.vert((x,-.1198,z))for x,z in vx];b=[G.vert((x,.134,z))for x,z in vx]
   G.face(a,gable);G.face(b[::-1],gable)
   for i in range(4):G.face([a[i],b[i],b[(i+1)%4],a[(i+1)%4]],gable)
   bar((-x0,-.008,line(-x0)),(x0,-.008,line(x0)),.106,.393,iron)
   for z in [Z0+1.5*D,Z0+3*D]:B(0,-.137,z,8.231,.038,.049,grey)
   for v in [-1,1]:B(v*4.047,-.129,H0*.5,.135,.109,H0,ash)
   with at(-s*1.683,0,Z0+4*D):
    B(0,-.146,1.9,1.551,.067,2.217,screen[1])
    frame(0,-.2,1.90,1.54,2.214,.082,alu)
    panel(0,-.196,1.9,1.436,2.085,glassSet[2])
    B(0,-.228,2.311,1.394,.064,.071,alu)
    B(.072,-.235,1.58,.051,.052,1.446,alu)
    B(0,-.556,.543,2.021,.887,.173,stone)
    B(0,-.594,.636,1.91,.769,.071,iron)
    for h in range(10):
     z=.698+.089*h
     B(0,-.938,z,1.924,.076,.078,ochre)
     for v in [-1,1]:B(.925*v,-.512,z,.061,.817,.078,ochre)
    for v in [-1,1]:
     B(.915*v,-.912,1.027,.065,.066,.918,iron)
     bar((.84*v,-.159,.053),(.84*v,-.894,.473),.065,.063,grey)
    B(0,-.926,1.563,1.974,.119,.058,wood)
    B(0,-.355,3.03,1.79,.503,.092,grey)
   with at(s*.683,0,Z0):
    B(0,-.146,1.29,2.161,.136,2.632,al)
    for sign in [-1,1]:
     x=.491*sign
     B(x,-.232,1.217,.971,.089,2.396,umber)
     B(x,-.283,1.596,.713,.023,.896,screen[1])
     frame(x,-.299,1.596,.767,.941,.033,wood,.036)
     B(.087*sign,-.336,1.027,.034,.127,.31,alu)
    B(0,-.205,2.987,2.118,.091,.47,brass)
    B(0,-.459,2.671,2.299,.664,.135,trim)
    B(0,-.513,-.085,2.327,1.089,.173,stone)
    B(0,-1.218,-.18,2.327,.337,.106,stone)
assert len(blocks)==8 and roomCount==160 and stairsTotal==20
log(f'Verified {len(blocks)} blocks, {roomCount} class envelopes, {stairsTotal} stair stacks.')


# 08  中文立体字  ──────────────────────────────────────
from functools import lru_cache
@lru_cache(None)
def getface(kind):

 paths=[
  os.environ.get('FY3_FONT',''),
  Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/['STXINGKA.TTF','simhei.ttf','simkai.ttf','msyhbd.ttc'][kind],
  'C:/Windows/Fonts/msyh.ttc',
  '/System/Library/Fonts/PingFang.ttc',
  '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
  '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
 ]
 for candidate in paths:
  if candidate and Path(candidate).is_file():
   return bpy.data.fonts.load(str(candidate),check_existing=True)
 raise FileNotFoundError("未找到中文字体，请用 FY3_FONT 指定本机中文 TTF、OTF 或 TTC 的完整路径。")
@lru_cache(None)
def glyphs(string,kind,vert,depth):
 cu=bpy.data.curves.new('字稿','FONT');cu.font=getface(kind)
 cu.body='\n'.join(string) if vert else string
 cu.align_x='CENTER';cu.align_y='CENTER';cu.space_line=1.23 if vert else 1
 cu.space_character=1.117 if not vert else 1.
 cu.resolution_u=5 if kind==0 else 2
 cu.extrude=depth
 cu.offset=.004 if kind==0 else 0
 ob=bpy.data.objects.new('刻字',cu);views.objects.link(ob)
 deps=bpy.context.evaluated_depsgraph_get()
 me=bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
 vs=[tuple(v.co)for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons]
 assert vs,(string,kind)
 co=np.asarray(vs);a=co.min(axis=0);b=co.max(axis=0);co-=(a+b)*.5;co[:,:2]/=(b-a)[:2]
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cu);bpy.data.meshes.remove(me)
 return co.tolist(),fs
def caption(txt,x,y,z,w,h,ma,kind=0,vert=False,depth=.027,wave=None):
 vv,ff=glyphs(txt,kind,vert,depth)
 i=len(G.v)
 for vx,vy,vz in vv:
  u=x+w*vx;v=z+h*vy
  G.vert((u,y-vz+(wave(u,v) if wave else 0),v))
 for face in ff:G.face(tuple(k+i for k in face),ma)


# 09  清颍楼与双面校名  ──────────────────────────────────────
toplett=mat('校名  /  绛红背光','ad1d30',.34,.24) if south else maroon
arc=collection('01  台阶式塔身与中门',master)
facade=collection('02  凹窗、陶板与竖向格栅',master)
signs=collection('03  双面校名与顶架',master)
M0=6.06
TY=8.66
levels=10
def towerBack():
 # two tower masses frame a clear ground-level central passage
 with Batch('高低错台  /  灰砖主塔与挑檐',arc):
  for side in [-1,1]:
   for idx,(a,b,L,h) in enumerate([(M0,11.63,7.06,45.35),(11.63,15.91,7.74,42.82),(15.91,masterHalf,TY,39.90)]):
    x=side*(a+b)/2;w=b-a
    B(x,0,(h+.03)*.5,w,2*(L-.55),h-.03,tower)
    for way in [-1,1]:
     B(x,way*(L-.28),39.05+.5*(h-39.05),w,.56,h-39.05,tower)
     B(x,way*L,h-.06,w+.035,.094,.14,iron)
    B(x,0,h+.02,w+.105,L*2+.155,.112,al)
    B(x,0,h+.08,w-.16,L*2-.16,.032,stone)
    B(x,0,h+.113,w-.44,L*2-.45,.042,grey)
    for sign in [-1,1]:
     t=sign*(w-.188)/2
     B(x+t,0,h-.4,.193,L*2,.789,tower)
     B(x+t,0,h+.094,.209,L*2+.166,.098,baseTile)
     B(x+t,0,19.569,.194,L*2,39.137,tower)
    B(x,0,.36,w,2*L,.72,stone)
   for pos in (-5.32,-2.43,2.43,5.32):
    B(side*(masterHalf+.048),pos,19.64,.221,1.773,38.765,al)
    for n in range(12):
     B(side*(masterHalf+.174),pos+(n-5.5)*.136,19.64,.155,.065,38.796,rust)
   for pos in [-1,1]:
    B(side*(masterHalf+.01),pos*7.36,19.535,.249,2.118,39.018,tower)
    B(side*(masterHalf+.036),pos*3.87,19.535,.222,.894,39.018,tower)
   # Covered link openings recessed in each end face
   for f in range(10):
    z=Z0+f*D
    B(side*(masterHalf+.11),0,z+.007,.377,16.54,.235,trim)
    if f<5:
     B(side*(masterHalf+.114),0,z+1.844,.247,3.02,3.652,screen[0])
     for sy in [-1,1]:
      B(side*(masterHalf+.235),sy*1.415,z+1.645,.123,.129,3.191,alu)
      B(side*(masterHalf+.251),sy*.651,z+1.67,.11,1.248,3.097,glassSet[1])
     B(side*(masterHalf+.264),0,z+3.202,.145,2.924,.119,alu)
    else:
     B(side*(masterHalf+.128),0,z+1.847,.266,2.521,3.724,tower)
     B(side*(masterHalf+.285),0,z+1.936,.06,1.184,1.976,glassSet[0])
   # pillars and bronzed side of the porte-cochere
   for y in [-5.6,0,5.6]:
    B(side*(M0-.143),y,2.053,.444,.976,4.106,pier)
    B(side*(M0-.156),y,.442,.534,1.044,.884,stone)
   for y in [-2.82,2.82]:
    B(side*(M0-.041),y,1.727,.136,4.467,3.359,al)
    for k in range(4):
     B(side*(M0-.117),y+(k-1.5)*1.056,1.721,.071,1.002,3.072,glassSet[3])
  for f in range(1,11):
   z=Z0+D*f
   B(0,0,z+.431,2*M0,12.397,.384,plaster,stonefloor)
   if f==10:continue
   B(0,0,z+2.247,2*M0,4.95,3.614,pier)
   for side in [-1,1]:
    for x in [-4.39,-1.53,1.53,4.39]:
     B(x,side*2.521,z+2.092,2.413,.17,2.475,screen[2])
     B(x,side*2.626,z+2.032,2.205,.051,2.302,glassSet[1])
     B(x,side*2.689,z+2.033,.062,.082,2.233,alu)
  for y in [-4.816,0.,4.816]:
   for x in [-3.6,0.,3.6]:
    Z(x,y,4.343,.246,.159,iron)
    Z(x,y,4.246,.217,.063,glints)
def outside():
 for direct,role in [(1,'文脉面'),(-1,'校名面')]:
  with at(a=0 if direct==1 else pi):
   with Batch(role+'  /  灰砖窗套、冷灰立窗与凹阳台',facade):
    for hand in [-1,1]:
     for f in range(10):
      z=Z0+D*f
      for i in range(3):
       x=hand*(15.91+((masterHalf-15.91)/3)*(i+.5))
       with at(x,-TY,z):
        wid=(masterHalf-15.91)/3
        B(0,.378,1.877,wid,.214,3.79,salmon)
        B(0,.073,.343,wid,.513,1.114,tower)
        B(0,.073,3.382,wid,.513,.678,tower)
        B(-hand*(wid/2-.375),.063,1.965,.75,.564,2.178,tower)
        xx=hand*.974
        lightwin(xx,.097,.921,1.616,2.112,alu,2,1)
        B(xx,.024,1.619,1.586,.084,.046,alu)
        B(xx,.023,2.749,1.585,.084,.038,alu)
        B(-hand*.487,-.176,1.534,1.283,.05,.044,iron)
        for q in range(6):B(-hand*.487+(q-2.5)*.205,-.173,1.177,.024,.04,.676,iron)
        B(-hand*.487,-.167,1.104,1.295,.039,.039,iron)
      for px,wid,Y,dx in [(11.63,4.28,7.74,13.13),(M0,11.63-M0,7.06,10.286)]:
       with at(hand*(px+wid*.5),-Y,z):
        xc=hand*(dx-px-wid*.5)
        B(0,.177,1.83,wid,.477,3.906,tower)
        B(xc,-.09,1.88,1.793,.187,3.876,grey)
        B(xc,-.187,1.954,1.719,.082,2.492,screen[1])
        lightwin(xc,-.238,.919,1.571,2.153,alu,2)
        B(xc,-.231,.422,1.566,.037,.644,iron if f%4==1 else grey)
        for k in range(4):B(xc,-.269,.204+.118*k,1.488,.039,.035,alu)
     # cornice and side tile eave
     with at(hand*(masterHalf+.066),0,38.27,pi*.5):
      B(0,0,.045,17.332,1.509,.19,wood)
      with at(0,0,.508,hand*.425,'X'):
       B(0,0,0,17.456,1.653,.095,baseTile)
       for k in range(73):C(((k-36)*.237,-.85,.07),((k-36)*.237,.85,.07),.071,tiles[1],6)
    for f in range(1,10):
     z=Z0+f*D+.52
     B(0,-6.222,z,2*M0,.261,.342,iron)
     B(0,-6.322,z+.097,2*M0,.189,.112,alu)
     if f<9:
      for k in range(57):
       x=(k-28.)*.211
       with at(x,-6.171,z+1.953,.141 if direct==1 else .057):B(0,0,0,.049,.168,3.738,rust if direct==1 else umber)
      for t in (.43,1.13,3.6):B(0,-5.96,z+t,M0*2,.087,.052,iron)
      B(0,-4.986,z+.342,M0*2,.159,.594,ash)
      rail(0,-4.976,z+.58,M0*2-.15,.656,alu,.18)
      B(0,-4.937,z+3.471,M0*2,.314,.462,trim)
      for xx in [-4.56,0,4.56]:B(xx,-4.88,z+1.873,.193,.267,3.66,concrete)
     else:
      for k in range(6):
       lightwin((k-2.5)*2.006,-6.24,z+.365,2.016,2.856,al,2)
      B(0,-6.074,z+3.491,M0*2,.388,.565,pier)
    B(0,-6.503,4.399,M0*2+.23,.864,.302,iron)
    B(0,-6.677,4.141,M0*2+.163,.539,.201,baseTile)
    B(0,-6.602,5.003,M0*2-.428,.132,.941,ivory)
    caption('争创全国文明城　构建三中和谐校园' if south and direct==-1 else '校园文明　我高雅　三中才高雅',0,-6.688,5.023,10.48,.51,maroon,2,False,.008)
    if direct==-1:
     B(7.566,-7.204,30.37,1.632,.191,5.686,brass)
     B(7.566,-7.321,30.37,1.48,.083,5.529,goldlit)
     caption('清颍楼',7.566,-7.393,30.37,1.118,4.632,signblack,0,True)
def badge():
 with Batch('通高金属桁架  /  两道飞檐',arc):
  with at(0,0,39.748):pitched(12.5,12.15,0,1.58)
  for way in (-1,1):
   y=5.88*way
   for z in (41.689,44.276,45.723):
    for k in [-1,1]:B(0,y,z+k*.239,23.64,.077,.08,iron)
    for j in range(-19,19):
     bar((j*.611,y,z+.238*(-1)**j),((j+1)*.611,y,z-.238*(-1)**j),.048,.052,iron)
   for x in [-14,-10.5,-7.,-3.5,0.,3.5,7.,10.5,14.]:
    B(x,y,48.32,.138,.135,5.522,iron)
    if abs(x)>6.23:
     zz=45.336 if abs(x)<11.634 else 42.83
     bar((x,y,49.79),(x,y*.455,zz),.108,.108,iron)
     bar((x,y,45.721),(x,y,zz),.141,.139,iron)
     B(x,y*.455,zz+.087,.64,.56,.217,trim)
    for j in [0,1]:B(x,y*.897,45.816+4.763*j,.075,1.493,.088,iron)
   for h in [45.82,50.596]:B(0,y*.771,h,29.752,.097,.127,grey)
   for k in range(8):
    x=-14.+3.5*k
    bar((x,y*.771,45.81),(x+3.5,y*.771,50.596),.068,.068,grey)
    bar((x+3.5,y*.771,45.81),(x,y*.771,50.596),.068,.068,grey)
  for j in [-12.45,-5.9,5.9,12.45]:
   B(j,0,45.685,.16,12.06,.192,iron)
   for k in range(8):
    bar((j,-5.99+k*1.493,45.712),(j,-5.245+k*1.493,46.26),.044,.044,iron)
    bar((j,-5.245+k*1.493,46.26),(j,-4.497+k*1.493,45.712),.045,.045,iron)
   B(j,0,46.254,.084,11.945,.086,iron)
 for way,title in [(1,'百年名校　千年文脉'),(-1,'阜阳市第三中学')]:
  with at(a=0 if way==1 else pi):
   with Batch('屋顶校名  /  '+title,signs):
    for i in range(33):B(0,-6.066,45.478+.163*i,31.302,.105,.079 if south and way<0 else .133,alabaster)
    for r in range(15):B((r-7)*2.214,-6.,48.08,.068,.176,5.314,alu)
    caption(title,0,-6.215,48.111,28.723 if way==1 else 25.576,3.679,toplett if way==-1 else maroon,0,False,.102)
towerBack()
outside()
badge()
master['楼层依据']='主塔按正面十排窗估算，顶架另计'
master['正面']='阜阳市第三中学';master['背面']='百年名校  千年文脉'


# 10  多层连廊  ──────────────────────────────────────
# Local X is along the clear direction of movement. Upper levels share one datum.
records=[]
def span(name,c,p,q,width=passage):
 x1,y1=p;x2,y2=q
 dist=hypot(x2-x1,y2-y1)
 records.append([p,q])
 with at((x1+x2)/2,(y1+y2)/2,0,atan2(y2-y1,x2-x1)):
  with Batch(name,c) as item:
   for f in range(N+1):
    z=Z0+D*f
    B(0,0,z-.139,dist,width,.268,concrete,stonefloor)
    for side in [-1,1]:
     Y=side*(width/2-.115)
     B(0,Y,z-.275,dist,.229,.514,trim)
     B(0,Y+side*.108,z-.092,dist,.096,.133,white)
     B(0,Y+side*.117,z-.475,dist,.049,.047,stone)
     if f==N:
      B(0,Y,z+.306,dist,.244,.761,gable)
      B(0,Y,z+.697,dist,.29,.078,tiles[2])
      B(0,Y+side*.142,z+.562,dist,.036,.088,dirt)
     if f==0:continue
     if f<N:
      B(0,Y,z+.056,dist,.207,.11,concrete)
      rail(0,Y,z+.121,dist,1.093)
    if f:
     for x in [-dist*.5+.154,dist*.5-.154]:B(x,0,z-.277,.325,width-.201,.491,concrete)
     Z(0,0,z-.17,.184,.092,white,10)
   for x in (-dist/2+.079,dist/2-.079):
    for y in (-width/2+.138,width/2-.138):B(x,y,H0*.5,.248,.283,H0,pier)
  item.obj['通行楼层']='1—5层';item.obj['跨度(m)']=dist
def junction(s,c,y):
 # Axial halls at the junction of the wings and bridges. Full-depth openings through all five floors.
 with at(s*spine,y,0,-pi*.5*s):
  # local positive y is outwards
  with Batch('廊心  /  五层穿堂及斜格围屏',c) as b:
   for way in [-1,1]:
    yy=way*3.61
    for x in [-5.71,-3.55,3.55,5.71]:
     B(x,yy*.971,10.247,.492,.643,20.49,pier)
    for side in [-1,1]:
     x=side*4.658
     for f in range(N):
      z=Z0+D*f
      grille(x,yy,z+1.98,1.816,3.41,.652,umber,.054)
      B(x,yy-.209*way,z+1.771,1.619,.109,2.34,glassSet[0])
      B(x,yy-.346*way,z+1.865,1.917,.123,3.098,inside)
      B(x,yy+.024*way,z+.054,1.885,.441,.329,trim)
    # lattice and handrail at lower two floors
    for f in [0,1]:
     z=Z0+D*f
     grille(0,yy,z+1.967,6.834,3.43,.719,umber,.06)
     if f:rail(0,yy-.218*way,z+.046,6.7,1.037)
     for x in [-1.696,1.696]:B(x,yy-.316*way,z+1.944,.206,.281,3.92,inside)
    for f in range(2,5):
     z=Z0+D*f
     rail(0,yy-.559*way,z+.032,6.944,1.16)
     B(0,yy-.178*way,z-.079,6.986,.328,.197,ivory)
    # Actual perforations, 6 x 8 centered square voids in brickwork
    cyy=way*3.793;h0=7.759;h1=18.689
    hstep=1.03;wstep=.838;hole=.314;hh=.297
    zz=(h0+h1)*.5
    W=7.436
    old=h0
    for row in range(8):
     ctr=zz+(row-3.5)*hstep
     hi=ctr-hh/2
     B(0,cyy,(hi+old)/2,W,.377,hi-old,gable)
     x0=-W/2
     for k in range(6):
      x=(k-2.5)*wstep
      end=x-hole/2
      B((x0+end)*.5,cyy,ctr,end-x0,.377,hh,gable)
      x0=x+hole/2
     B((x0+W/2)*.5,cyy,ctr,W/2-x0,.377,hh,gable)
     old=ctr+hh/2
    B(0,cyy,(old+h1)*.5,W,.377,h1-old,gable)
    B(0,cyy,h1,W+.155,.438,.124,trim)
    B(0,cyy+.164*way,h1-.119,W+.062,.073,.108,dirt)
    B(0,cyy,h0,W,.41,.141,stone)
    for x in [-3.071,3.071]:B(x,cyy-.376*way,14.12,.33,.486,11.553,pier)
   for f in range(6):
    z=Z0+D*f
    B(0,0,z-.123,11.618,7.021,.238,concrete,stonefloor)
    for side in [-1,1]:
     B(side*5.64,0,z-.219,.333,6.928,.451,concrete)
     for k in [-1,1]:
      B(side*5.623,k*2.633,z+1.721 if f<5 else z,.318,1.736,3.836 if f<5 else .314,pier)
   with at(0,0,H0,pi/2):pitched(7.382,11.817,0,1.488)
  b.obj['方孔']='每面6列×8行，镂空砖屏'
def tee(s,c):
 with at(s*spine,0,0,-pi*.5*s):
  with Batch('中央转角  /  接入主楼',c):
   for x in [-2.281,2.281]:
    for y in [-2.298,2.298]:
     B(x,y,H0/2,.491,.491,H0,pier)
   for f in range(6):
    z=Z0+D*f
    B(0,0,z-.135,5.055,5.055,.272,plaster,stonefloor)
    for k in [-1,1]:
     B(k*2.381,0,z-.207,.272,5.061,.419,trim)
     B(0,k*2.38,z-.21,5.016,.318,.411,trim)
    if 0<f<N:rail(0,2.352,z,4.39,1.179)
   B(0,0,H0+.368,5.121,5.21,.86,gable)
   B(0,0,H0+.878,5.43,5.466,.17,baseTile)
for s,label in [(-1,'A'),(1,'B')]:
 c=collection(label+'侧  /  楼间通廊',bridges)
 x=s*spine
 slots=[]
 for j,(a,b) in enumerate(zip(rowsY,rowsY[1:])):
  m=(a+b)/2
  ext=2.5 if j==1 else 5.786
  slots.extend([(a+front,m-ext),(m+ext,b-front)])
  if j!=1:junction(s,c,m)
  else:tee(s,c)
 for k,(a,b) in enumerate(slots):span(label+'  /  纵廊段 %02d'%(1+k),c,(x,a),(x,b))
 span(label+'  /  主楼横廊',c,(s*(masterHalf+.287),0),(x-s*2.51,0),3.296)
 # close exposed ends of the through gallery on the two outer rows
 with Batch('端部过街平台  /  安全栏',c):
  for y in [rowsY[0]-front,rowsY[-1]+front]:
   for i in range(1,5):rail(x,y-.061,Z0+i*D+.038,passage-.106)
   for j in [-1,1]:
    for i in range(1,5):B(x+j*1.565,y,Z0+i*D+.537,.168,.211,1.054,iron)
assert len(records)==14
bridges['连廊构成']='两条贯通四排的纵向通廊，连接四处镂空砖厅，分别经一段横廊抵达主楼。'


# 11  高考竖幅  ──────────────────────────────────────
# Pairs of long cloth strips, all lettering converted to geometry.
R.seed(766)
slogans=[
 '积跬步　方能至千里　知识重在积累',
 '操千曲　而后晓声　能力贵在练习',
 '十年磨一剑　今朝试锋芒　高考必胜',
 '千帆竞发　百舸争流　青春不负韶华',
 '不惧风雨　勇毅前行　不负三载时光',
 '不忘初心　全力以赴　迎接六月花开',
 '胸怀凌云志　提笔赴山海　落笔生花',
 '心中有梦　脚下有路　青春自当奋进',
 '读万卷书　行万里路　少年志在四方',
 '春风得意马蹄疾　一日看尽长安花',
 '长风破浪会有时　直挂云帆济沧海',
 '笔下有光　心中有梦　高考金榜题名',
 '踏实向上　做到极致　超越昨天的自己',
 '勤学善思　笃行不怠　静待六月好花开',
 '三年同窗一朝试剑　六月扬眉金榜题名',
 '愿你从容落笔　合上笔盖时梦想成真']
def strip(i):
 line=slogans[i]
 tilt=rr(-.065,.065);phase=rr(0,6.28)
 w=rr(.779,.813);h=rr(15.41,15.83);level=18.55+rr(-.113,.133)
 def crinkle(x,z):
  u=(level-z)/h;f=sin(pi*u)
  return -.67-.14*f*(1+.45*sin(4*pi*u+phase))+.034*sin(9.3*x+phase+6*u)*(.8*f+.24)+.006*cos(3.5*z+2*x)+tilt*x
 with Batch('高考竖幅  /  '+line,proto) as b:
  grid(9,92,lambda u,v:((u-.5)*w,crinkle((u-.5)*w,level-h+v*h),level-h+v*h),silk)
  for side in [-1,1]:
   for k in range(56):
    z1=level-h*k/56;z2=z1-h/56;x=side*w*.496
    bar((x,crinkle(x,z1),z1),(x,crinkle(x,z2),z2),.012,.015,silkEdge)
   x=side*.233
   for z in [level+.096,level-h-.153]:
    C((x,-.412,z),(x,-.669,z),.021,iron,7)
    C((x,-.669,z),(x,-.669,level if z>level else level-h),.009,grey,6)
  for z in [level,level-h]:
   C((-w/2-.061,-.669,z),(w/2+.061,-.669,z),.022,alu,8)
   B(0,-.668,z,w,.038,.058,silkEdge)
  top1=level-.844;step=(h-1.687)/(len(line)-1)
  for j,char in enumerate(line):
   if char=='　':continue
   # Keep typographic bearings of narrow or flat glyphs
   vlist,faces=letterface(char)
   ix=len(G.v)
   for xx,zz in vlist:
    x=xx*.587;z=top1-step*j+zz*.617
    G.vert((x,crinkle(x,z)-.014,z))
   for face in faces:G.face(tuple(k+ix for k in face),gold)
 return b.obj.data
@lru_cache(None)
def letterface(char):
 cu=bpy.data.curves.new('单字','FONT');cu.font=getface(1);cu.body=char;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=2;cu.offset=.003
 ob=bpy.data.objects.new('竖稿',cu);views.objects.link(ob)
 me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 vv=[(v.co.x,v.co.y)for v in me.vertices];ff=[tuple(p.vertices) for p in me.polygons]
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cu);bpy.data.meshes.remove(me)
 assert vv and ff,char
 return vv,ff
strips=[strip(i)for i in range(len(slogans))]
flagcount=0
for code,s,y,r,long,posts,c in blocks:
 holder=collection(code+'  /  '+('外排' if long else '内排'),banners)
 # Assemble from inner and outer piers. The two short wings facing the courts have full rows.
 indices=[round(stub+passage+sw+i*pitch,3) for i in range(10)]
 if r==0:indices=[round(inner+sw,3),round(stub,3),indices[0],indices[-1]]
 if r==2:indices=indices[1::2]
 if r==3:indices=[round(inner+sw+i*pitch,3)for i in (0,2,4,6)]+indices[::2]
 for j,a in enumerate(sorted([s*x for x in indices])):
  idx=(j+3*r+(0 if s<0 else 6))%len(strips)
  if r==1 and s==-1:idx=(j+8)%16
  assert min(abs(abs(a)-p)for p in posts)<.001
  o=put(code+'  ·  '+slogans[idx],holder,strips[idx],(a,y-front,0))
  o['文案']=slogans[idx];o['位置']=code
  flagcount+=1
banners['数量']=flagcount
banners['说明']='选中本集合可整体隐藏，也可单独关闭各楼竖幅。'
log(str(flagcount)+' vertical banners')


# 12  庭院、铺装和预留地  ──────────────────────────────────────
# Paths and planting beds. The four 11 m squares remain unobstructed.
R.seed(2546)
def pave(name,a,b,j,dx,dy,off=.5):
 m=basic(name,a,.69);p=pos(m)
 t=node(m,'TexBrick',(-932,380));link(m,p,t.inputs[0]);t.offset=off
 for k,v in [('Color1',color(a)),('Color2',color(b)),('Mortar',color(j)),('Scale',1.),('Brick Width',dx),('Row Height',dy),('Mortar Size',.0039),('Mortar Smooth',.72)]:t.inputs[k].default_value=v
 nu=noise(m,p,3.6,5,.65,x=-979,y=-161)
 r=ramps(m,nu,[(.24,'a9a298'),(.68,'fffefa')],-664,-110)
 link(m,mixc(m,.372,t.outputs[0],r,op='MULTIPLY'),sock(m,'Base Color'))
 relief(m,mult(m,1,t.outputs[1],'SUBTRACT',(-516,-382)),.006,.47)
 return m
avenue=pave('米白火烧面花岗岩','c6beb1','b6afa6','898378',1.21,.65,0)
greyroad=pave('青灰色分带','787775','53575a','434547',.825,.65,0)
border=pave('芝麻灰收边','9a9992','b7ada5','605c58',.736,.474)
setts=pave('庭院烧结砖','a28d7d','bdac98','817d76',.225,.112)
paths=pave('灰砂透水砖','a0968a','b6ac9f','70675d',.49,.256)
asphalt=stri('步行区外缘','8d8d85','999890',6.5,(1,1,1),.76)
earth=stri('花池细土','564631','88765c',3.34)
turf=stri('早夏草地','54662c','a0a844',.37,(.94,1.11,1.),.89,0,.024)
deepGrass=stri('校园远草','506138','809449',.066,(1,1,1),.84)
water=stri('映绿  /  池面','1f4c43','4c7d68',2.2,(.81,2.6,1),.153,.52,.017)
silt=basic('树池','594637',.92)
barkwood=stri('户外木板','66483d','a97d56',3.96,(.197,9.,8.))
field=[basic('矮墙毛石',c,.81)for c in ('806d5e','766958','655e55','746d64','a39482','726452','787166','978778','a19585')]
ls=collection('01  舖地与中轴步道',sites)
courts=collection('02  花池与庭院小径',sites)
props=collection('03  长椅、庭灯与宣传橱窗',sites)
vacant=collection('04  四块预留地  ·  未定',sites)
reserves=[(x,y)for x in (-21.5,21.5)for y in (-21.,21.)]
def freeSite(x,y,extra=0.):
 return not any(abs(x-x0)<5.5+extra and abs(y-y0)<5.5+extra for x0,y0 in reserves)
canopies=[];lowers=[]
def tree(x,y,r=1.,z=0,kind='round',sy=1.):
 if freeSite(x,y,min(3.7,r*2.3)):canopies.append((kind,x,y,z,r,sy,rr(0,tau)))
def tuft(x,y,r=1.,z=.04,kind='ball',sy=1.,angle=None):
 if freeSite(x,y,.32):lowers.append((kind,x,y,z,r,sy,angle if angle is not None else rr(0,tau)))
def hedge(x,y,L,w=.68,h=.66,z=.06,ang=0,tone=0):
 with at(x,y,z,ang):
  B(0,0,h*.47,L,w,h*.825,[hedgebase,limebase,rubybase][tone])
 n=max(1,round(L/1.35))
 for i in range(n):
  u=L*((i+.5)/n-.5)
  if freeSite(x+cos(ang)*u,y+sin(ang)*u):lowers.append(('hedge'+str(tone),x+cos(ang)*u,y+sin(ang)*u,z,L/n*1.043,(w,h*rr(.95,1.06)),ang))
hedgebase=stri('深绿冬青','203415','53601d',3.76)
limebase=stri('金边黄杨','697826','9c9e28',3.64)
rubybase=stri('红叶石楠','573124','863931',4.98)
def slab(x,y,w,h,ma,z=0.):
 B(x,y,z-.039,w,h,.078,ma)
def bed(x,y,w,d,z=.12,ma=turf):
 rounded(x,y,z*.5-.015,w,d,z+.024,min(.34,d/3),border,n=4)
 rounded(x,y,z*.5-.002,w-.232,d-.232,z+.024,min(.275,d/4),ma,n=4)
def bench(x,y,a=0):
 with at(x,y,.046,a):
  for i in [-1,1]:
   B(i*.746,0,.205,.131,.424,.41,iron)
   B(i*.746,0,.398,.139,.549,.059,al)
   B(i*.746,.218,.611,.067,.055,.71,iron)
  for k in range(4):B(0,(k-1.5)*.13,.455,1.885,.111,.058,barkwood)
  for k in range(2):B(0,.207,.716+.154*k,1.885,.047,.125,barkwood)
def stonewall(x,y,L,h=.58,ang=0):
 with at(x,y,0,ang):
  B(0,0,h*.47,L,.36,h*.942,rib)
  B(0,0,h,L+.079,.506,.081,stonefloor)
  for k in range(3):
   u=-L/2
   while L/2-u>.012:
    w=min(rr(.27,.69),L/2-u)
    for s in [-1,1]:
     B(u+w*.5,s*rr(.185,.207),(k+.5)*h*.311,w-.008,.046,h*.306,pick(field))
    u+=w
def lightpost(x,y,ang=0):
 with at(x,y,.033,ang):
  Z(0,0,.198,.148,.398,al,9)
  Z(0,0,2.192,.088,4.287,iron,10,.066)
  C((0,0,4.24),(.46,0,4.24),.064,iron)
  Z(.43,0,4.173,.087,.148,al)
  oval(.43,0,3.929,.213,.215,.254,white,10)
  Z(.43,0,4.037,.226,.074,iron,12,.177)
  Z(.43,0,3.903,.216,.028,iron,12)
  Z(.43,0,3.717,.147,.052,iron,10,.168)
with Batch('地形  /  远处低差',beyond):
 B(0,0,-.388,1540,1540,.51,deepGrass)
 B(0,0,-.217,258.,233.,.33,turf)
 for s in [-1,1]:
  slab(s*90,0,6.5,232,asphalt,-.021)
  slab(0,s*(83 if s>0 else 105),273,6.72,asphalt,-.024)
  slab(s*97,0,1.8,229,paths,-.012)
with Batch('主轴树阵  /  青灰镶边石道',ls):
 slab(0,0,12.67,362.,avenue,.014)
 slab(0,0,1.651,362.,greyroad,.024)
 for s in [-1,1]:
  slab(s*1.156,0,.642,362.,border,.023)
  slab(s*4.645,0,.12,362.,greyroad,.023)
  slab(s*6.234,0,.21,362.,border,.028)
  for y in range(-96,97,5):
   if abs(y)<7:continue
   slab(s*2.996,y,3.078,.147,border,.027)
  for sg in [-1,1]:
   for j in range(13):
    y=(11.5+5.238*j)*sg;x=s*5.526
    if south and y>45:continue
    B(x,y,.017,1.456,1.423,.093,stone)
    B(x,y,.049,1.324,1.312,.058,silt)
    for d in [-1,1]:
     for k in range(9):
      B(x+d*.466,y+(k-4)*.134,.085,.283,.054,.032,iron)
    tree(x,y,rr(.827,1.06),.06,'avenue',rr(.9,1.14))
   for y in [15.4,35.65,54.23,71.2]:
    if not(south and sg*y>45):lightpost(s*6.057,sg*y,pi if s>0 else 0)
 for sy in [-1,1]:
  slab(0,sy*11.168,70.461,4.981,paths,-.008)
  slab(0,sy*11.309,67.3,.679,border,-.003)
  slab(0,sy*38.15,173.,4.012,paths,-.008)
  slab(0,sy*65.05,174.75,4.913,border,-.016)
 for s in [-1,1]:
  slab(s*81.294,0,3.786,142.812,paths,.001)
  slab(s*31.1,0,3.274,99.14,paths,.003)
  slab(s*25.72,0,39.62,17.59,paths,-.012)
  slab(s*9.096,0,5.51,121.833,paths,.009)
  for sy in (-1,1):slab(s*17.031,sy*43.32,1.545,11.11,border,-.011)
 for code,s,y,r,L,post,c in blocks:
  l=inner if L else stub
  slab(s*(l+edgeX)*.5,y,edgeX-l+3.76,15.037,paths,.017)
  for i in [-1,1]:
   slab(s*(l+edgeX)*.5,y+i*7.203,edgeX-l+3.75,.346,border,.024)
   for dx in [-1,1]:B(s*spine+dx*.998,y+i*(front+.33),.063,1.958,.788,.178,stonefloor)
 for s in [-1,1]:
  slab(s*spine,0,6.74,99.,border,.031)
  for sy in [-1,1]:slab(s*spine,sy*37.5,8.912,13.41,paths,.038)
with Batch('北侧格栅与框景  /  参考航拍',ls):
 for s in (-1,1):
  B(s*6.974,-53.578,2.738,.673,.844,5.476,pier)
  B(s*6.974,-53.578,.499,.758,.969,.998,tower)
  B(0,-53.578+s*1.107,5.46,15.916,.116,.317,iron)
 B(0,-53.578,5.547,15.037,2.53,.116,glassSet[2])
 for i in range(41):
  with at((i-20)*.385,-53.578,5.733,-.21,'Y'):B(0,0,0,.066,3.198,.39,grey)
for k,(x,y) in enumerate(reserves):
 with Batch('预留 %02d  /  未建构筑物'%(k+1),vacant) as o:
  slab(x,y,11.,11.,turf,.003)
 o.obj['状态']='保留空地，等待确定';o.obj['示意边长']=11.
with Batch('东西庭院  /  毛石坐墙与花池',courts):
 for s in [-1,1]:
  for sy in [-1,1]:
   bed(s*20.217,sy*10.258,18.63,1.836,.174,earth)
   for j in range(12):tuft(s*(11.98+1.48*j),sy*10.29,rr(.6,1.038),.19)
   hedge(s*20.298,sy*10.998,17.72,.46,.451,.182,tone=1)
   bed(s*13.613,sy*24.529,3.617,20.683,.154)
   for i in range(4):tree(s*13.79,sy*(16.181+i*5.574),rr(.68,.961),.14,'round')
   for dy in [18.04,23.51,29.05,33.44]:
    tuft(s*13.001,sy*dy,1.2,.188)
    tuft(s*14.407,sy*(dy+.61),.784,.177)
   bed(s*23.672,sy*31.755,10.898,7.974,.248)
   stonewall(s*23.63,sy*27.688,10.731,.422)
   bench(s*21.24,sy*27.039,pi if sy<0 else 0)
   for i in range(3):
    tree(s*(20.+i*3.343),sy*(32.3+rr(-.83,.88)),rr(.58,.976),.272,pick(['round','magnolia']))
   hedge(s*24.06,sy*34.987,9.381,.772,.74,.26,tone=0)
   bed(s*20.12,sy*44.072,17.197,7.282,.153)
   for i in range(6):
    tree(s*(13.6+i*2.62),sy*(44.014+rr(-1.54,1.64)),rr(.44,.964),.169,pick(['round','blue','magnolia']))
   hedge(s*20.22,sy*41.105,15.273,.806,.771,.168,tone=2)
   for k in range(10):
    tuft(s*(12.45+1.568*k),sy*46.891,rr(.514,1.321),.136)
   hedge(s*28.524,sy*19.971,9.88,.69,.854,.012,pi/2)
   for xx in (20,28):tree(s*xx,sy*13.519,.639,.0,'blue')
   for x in [30.14,12.445]:lightpost(s*x,sy*38.45,0 if s==-1 else pi)
   for yy in [12.24,37.64,62.53]:
    if not (south and sy*yy>58):bench(s*6.842,sy*yy,pi/2*(-s))
  for bay,yy in enumerate([-37.5,0.,37.5]):
   depth=9.54 if yy==0 else 7.046
   spread=6.831 if yy==0 else 5.188
   slab(s*58.525,yy,39.404,2*spread+depth+2.336,setts,-.006)
   slab(s*58.953,yy,2.484,2*spread+depth+1.011,border,.0)
   slab(s*58.94,yy,41.537,.441,avenue,.013)
   for a in [-1,1]:
    for idx,xmid in enumerate([49.215,68.329]):
     x=s*xmid;y=yy+a*spread
     bed(x,y,16.13,depth,.183)
     hedge(x,y+a*(depth*.5-.594),15.388,.931,rr(.505,.858),.196,tone=2 if idx==bay and a==1 else 0)
     hedge(x+s*(6.973 if idx==0 else -6.876),y,depth-1.825,.753,.58,.19,pi/2,tone=1)
     for j in range(3):
      tree(x+s*(-5.349+4.721*j+rr(-.88,.88)),y+rr(-1.73,1.73),rr(.539,1.087),.182,pick(['round','magnolia','round','blue','magnolia']))
     for j in range(6):
      tuft(x+s*(j-2.5)*2.161,y-a*(depth*.5-.723),rr(.484,1.179),.182)
     if (s*bay+a+idx)%2==1:bench(x+.074,y-a*(depth*.5+.47),pi if a<0 else 0.)
     else:stonewall(x+s*4.39,y-a*depth*.51,5.713,.374)
     if idx==1:
      for i in range(7):slab(x+1.203+.731*i,y+sin(.7*i),.48,.55,stonefloor,.202)
   lightpost(57.487*s,yy+1.079,pi if s<0 else 0)
   lightpost(76.704*s,yy-1.086,pi if s>0 else 0)
  for y in [-55,-20,20,55]:
   start=inner if abs(y)>45 else stub
   x0=43.013
   for q in [-1,1]:
    if q==-1:
     bed(s*59.065,y-6.547,35.626,1.253,.161,earth)
     hedge(s*59.06,y-6.472,35.205,1.139,.829,.176)
     if start==inner:
      bed(s*21.53,y-6.54,22.967,1.23,.156,earth)
      hedge(s*21.579,y-6.53,22.685,1.011,.689,.173)
    else:
     for j in range(4):tuft(s*(45.317+9.024*j),y+6.57,rr(.426,.716),.024)
  for j in range(24):
   y=-72.569+6.298*j
   tree(s*85.+rr(-.412,.389),y,rr(.736,1.198),0.,'round')
   tree(s*94.+rr(-.819,.689),y+2.757,rr(.921,1.2),0.,'avenue')
  # south campus, glimpses of water and weeping willows
  rounded(s*47.5,-83.76,.006,57.246,24.021,.068,9.435,stone,n=14)
  rounded(s*47.5,-83.76,.025,56.879,23.644,.052,9.325,water,n=14)
  for i in range(14):tree(s*(18.+i*4.494),-69.23+rr(-1.289,1.248),rr(.827,1.171),0,'willow')
  for i in range(12):
   tree(s*rr(9.2,16.15),-68.-i*2.73,rr(.705,1.087),0,'willow')
   if not south:tree(s*rr(8.06,18.),64.+i*3.8,rr(.72,1.09),0,pick(['round','magnolia']))
  for i in range(30):
   if not south or i>=14:tree(s*(11.+i*2.45),rr(68.,79.),rr(.615,1.247),0,pick(['magnolia','round']))
with Batch('阅报栏  /  公告与橱窗',props):
 for s in [-1,1]:
  for sy in [-1,1]:
   with at(s*19.778,sy*11.779,.07,pi if sy==1 else 0):
    for j in range(5):
     x=(j-2)*2.255
     B(x,0,1.436,2.282,.207,1.314,umber)
     B(x,-.108,1.445,2.169,.079,1.192,pick([white,ivory,ivory,red]))
     for k in range(3):
      B(x+.697*(k-1),-.152,1.442,.647,.018,.924,pick(boards))
      for r in range(8):B(x+.697*(k-1),-.171,1.131+r*.073,.526,.012,.019,white)
     B(x,-.142,1.962,1.896,.033,.089,red)
    B(0,0,2.145,11.43,.525,.159,umber)
    for k in range(6):B((k-2.5)*2.253,0,1.077,.088,.268,2.146,iron)
log(f'Grounds ready. Trees {len(canopies)}, shrub units {len(lowers)}')


# 13  南广场  ──────────────────────────────────────
# Local +Y of the existing scene is the side that carries the school name.
R.seed(500)
southzone=collection('09  南门  ·  教学区正入口')
gatecol=collection('01  灰砖门楼与门楹',southzone)
stonecol=collection('02  踏實  ·  题石与花境',southzone)
wcol=collection('03  广场两侧配楼外观',southzone)
landcol=collection('04  广场  ·  地面与绿化',southzone)
streetcol=collection('05  广场  ·  灯具和橱窗',southzone)
entrycol=collection('06  外门与值班室',southzone)
lamps=collection('10  夜色  ·  轮廓灯与庭院照明')
southzone['朝向']='由入口向主楼观察，模型坐标为从 +Y 向 -Y。'
southzone['说明']='南广场两侧配楼单列为外观环境，原九栋教学区独立保留。'
sand=pave('广场  /  浅沙米色石材','dcc6ab','ccbbab','958575',.784,.563,0)
band=pave('广场  /  灰色铺地','aab0b4','aca9ac','686969',.604,.464,0)
shaft=pave('步道  /  浅花岗岩','d4cfc7','c2bfc0','858683',.577,.641,0)
jet=pave('轴线  /  深灰荔枝面','525150','373a3d','81858b',.281,.228,.5)
sock(jet,'Roughness').default_value=.375
rim=basic('花坛浅色收口','bcb7b2',.49)
coin=basic('暗铜','9c7650',.39,.63)
globe=mat('广场  /  磨砂灯罩','f5f0e3',.45,.044,emit=.1)
tilebase=basic('青砖踢脚','454445',.57)
carpark=pave('停车嵌草砖','646b57','768164','3d4f2b',.42,.248,.5)
hedgegold=mat('石畔  /  金丝桃','f9c629',.54,.0,.17)
with Batch('同轴石道、铺装分带与嵌地灯',landcol):
 slab(0,96.82,101,76.4,sand,.036)
 slab(0,136.05,280,11.855,asphalt,.013)
 slab(0,95.42,13.53,69.49,shaft,.048)
 slab(0,95.44,1.345,70.19,band,.055)
 for s in (-1,1):
  for x,w in [(1.045,.747),(5.79,.397),(6.446,.279)]:
   slab(s*x,95.54,w,69.96,jet,.062)
  for x in [8.89,14.89,19.05,33.75,44.4]:
   slab(s*x,96.54,.282,68.126,band,.048)
  for y in [67.45,71.3,77.47,84.48,91.49,98.5,105.51,112.52,119.54,126.55]:
   slab(s*24.42,y,35.49,.287,band,.053)
   slab(s*3.604,y,4.218,.235,band,.054)
   for x in [5.798,15.68]:
    Z(s*x,y,.064,.109,.019,al,16)
    Z(s*x,y,.079,.068,.012,globe,16)
  # Return the two dark parallel strips all the way to the opening of the main tower
  slab(s*1.024,30.55,.612,61.15,jet,.033)
  slab(s*.338,30.55,.677,61.15,band,.032)
  for j in range(6):
   y=12.66+j*5.239;x=s*5.506
   slab(x,y,1.524,1.537,rib,.063)
   for v in (-1,1):
    for a in range(7):
     B(x+.724*v,y+(a-3)*.21,.099,.081,.183,.083,grey)
  slab(s*38.455,91.585,8.591,56.081,asphalt,.047)
  slab(s*33.24,90.466,4.86,46.23,carpark,.052)
  for j in range(16):
   slab(s*33.158,69.+j*2.833,4.771,.049,ivory,.058)
  for j in range(21):
   slab(s*38.938,65.+j*2.72,.109,1.23,trim,.054)
  for yy in (79,107.99):
   slab(s*56.5,yy,25.6,5.683,asphalt,.045)
  for j in range(30):
   slab(s*(2+j*3.38),136,.4*4,.141,ivory,.025)
 # Upper landing. Two shallow steps and a sloping strip on either side.
 slab(0,63.767,14.998,4.74,shaft,.31)
 for i in range(2):
  slab(0,66.212+.329*i,12.039,.337,shaft,.31-.126*i)
 for s in (-1,1):
  with at(s*6.687,66.934,.155,-.15,'X'):
   B(0,0,0,1.35,1.717,.088,band)
   for j in range(23):B(0,(j-11)*.069,.044,1.11,.019,.007,grey)
  slab(s*1.02,63.79,.635,4.777,jet,.316)
 slab(0,63.79,1.346,4.777,band,.318)
 with at(0,59.582,.147,.069,'X'):
  B(0,0,0,14.998,3.719,.083,shaft)
  for s in [-1,1]:B(s*1.017,0,.044,.628,3.737,.014,jet)
  B(0,0,.047,1.34,3.737,.013,band)
def braced(x,y,z,d=1):
 for j in range(3):
  a=j*tau/3+.218
  C((x+1.236*d*cos(a),y+1.236*d*sin(a),z),(x+.096*cos(a),y+.096*sin(a),z+2.822*d),.044,wood,7)
  C((x+.88*d*cos(a),y+.88*d*sin(a),z+.819*d),(x+.88*d*cos(a+tau/3),y+.88*d*sin(a+tau/3),z+.819*d),.023,grey,6)
 Z(x,y,z+2.756*d,.199,.138,iron,10)
with Batch('南广场  /  对植树池、红叶带和外围绿地',landcol):
 for s in [-1,1]:
  for i,y in enumerate([71.6,84.334,97.45,110.587]):
   x=s*(12.82+.43*(i%2));w=4.32
   bed(x,y,w,3.959,.322,earth)
   for q in (-1,1):
    hedge(x+1.487*q,y,3.354,.809,.51,.334,pi/2,2 if i%2==0 else 0)
    hedge(x,y+1.419*q,2.265,.817,.476,.337,tone=2 if i%2==0 else 0)
   braced(x,y,.312)
   tree(x,y,rr(.923,1.152),.322,'round' if i in (1,3) else 'avenue',.946 if i%2 else .818)
   if i in (0,3):
    bed(s*17.368,y+.83,1.724,7.263,.22)
    hedge(s*17.368,y+.803,6.83,1.216,.83,.239,pi/2,0)
  for y in [65.84,90.,115.2]:
   bed(s*24.37,y,11.217,3.52,.244)
   hedge(s*24.35,y+1,10.91,.943,.83,.27,0,2)
   for i in (-1,0,1):tree(s*(24.44+i*3.527),y-.43,rr(.61,1.05),.243,'magnolia' if i==0 else 'round')
  for k in range(9):
   y=67.18+6.327*k
   bed(s*44.2,y,4.442,5.33,.159)
   tree(s*43.66,y,.94,.172,pick(['round','magnolia','avenue']))
   hedge(s*42.68,y,4.616,.852,.85,.17,pi/2,tone=2)
   if k in [0,3,6]:
    bed(s*32.891,y+2.17,4.841,2.2,.156)
    tree(s*32.929,y+2.18,.856,.158,'round')
    hedge(s*32.86,y+2.25,4.11,1.597,.524,.174,tone=1)
  bed(s*35.07,123.482,44.712,12.514,.178)
  for i in range(11):
   tree(s*(15.187+i*3.923),rr(120.86,126.722),rr(.789,1.29),.183,pick(['round','magnolia','blue','round','avenue']))
   tuft(s*(14.47+i*3.849),128.12,rr(.788,1.31),.178)
  for j in range(10):
   tree(s*(45.+j*3.747),rr(121,128),rr(.964,1.314),.14,'round')
  for j in range(3):
   for k in range(11):
    x=49.21+j*7.212+rr(-2,2)
    tree(s*x,73.832+k*4.041,rr(.823,1.314),.037,pick(['round','magnolia','blue']))
  for yd in [16.163,26.515,36.972,47.172]:
   Z(s*8.6,yd,.464,.074,.886,iron)
   Z(s*8.6,yd,.881,.081,.173,globe)
   Z(s*8.6,yd,.984,.089,.032,al)
# Soft central island
with Batch('题石台地  /  低矮绿篱与花丛',stonecol):
 bed(0,rockY,14.193,10.43,.208)
 for a in [1,-1]:
  hedge(0,rockY+2.422*a,9.28,1.166,.555,.241,tone=0)
  for sx in [-1,1]:
   if a<0:tuft(sx*5.517,rockY+a*3.232,1.424,.222,sy=.932)
   x=sx*6.316;y=rockY+4.4*a
   Z(x,y,.401,.078,.436,al,12);Z(x,y,.565,.073,.121,globe);Z(x,y,.634,.096,.039,iron)
   with at(sx*3.911,rockY+a*3.738,.23,pi if a<0 else 0):
    B(0,0,.116,.224,.138,.24,al)
    with at(0,0,.321,.79,'X'):
     B(0,0,0,.511,.179,.319,iron);B(0,-.097,0,.457,.019,.238,globe)
 hedge(0,rockY+3.404,8.716,.893,.234,.226,tone=1)
 for s in (-1,1):
  for i in range(6):
   tuft(s*(i+.5)*.784,rockY-3.862,rr(.69,.854),.213,'ball',.87)
 for s in (-1,1):
  for j in range(6):
   x=(.756+j*1.471)*s
   Z(x,108.28,.089,.194,.075,stone,16)
   oval(x,108.28,.292,.208,.208,.208,stonefloor,18)


# 14  树冠、枝干与叶片  ──────────────────────────────────────
# Procedural foliated trees on linked mesh datablocks.
U=V((0,0,1))
def vd(a,r,z):return V((cos(a)*r,sin(a)*r,z))
def randshift(radius,height=None):
 if height is None:height=radius
 return V((rr(-radius,radius),rr(-radius,radius),rr(-height,height)))
def leafmaterial(n,h):
 m=mat(n,h,.56,emit=.068,coef=.29)
 old=m.node_tree.nodes.get('Principled BSDF')
 add=node(m,'MixShader',(362,227));add.inputs[0].default_value=.265
 t=node(m,'BsdfTranslucent',(0,475));t.inputs[0].default_value=color(h)
 link(m,old.outputs[0],add.inputs[1]);link(m,t.outputs[0],add.inputs[2])
 dst=m.node_tree.nodes.get('Material Output');dst.location=(615,271);link(m,add.outputs[0],dst.inputs[0])
 return m
shadeSets=[
 ['254321','375126','4b6628','648234','809d40','94a953','bdc765'],
 ['1a3225','213f22','305024','405e2b','5c7734','819349','99a755'],
 ['254c23','486629','627f28','759135','96ae3f','a1b959','cbd96a'],
 ['393025','4a2925','6f2e25','913e30','ad4436','b06545','c58864'],
 ['1c3818','364c1c','456423','677b27','748e24','97ac32','b5c062'],
 ['56781b','6e8a19','859728','99a931','abbe43','bfcd45','d4df66']]
palettes=[[leafmaterial(name+'  ·  '+str(i),h) for i,h in enumerate(l)] for name,l in zip(['香樟','广玉兰','银杏','红叶李','黄杨','新梢'],shadeSets)]
bark=stri('行道树  /  褐灰树皮','3e3329','776452',4.66,(3.1,3.1,.68),.94,0,.024)
twig=[basic('细枝',s,.84) for s in ['45392b','423834','615341','574a3e','615545','756453']]
wash=stri('树干刷白','afa9a1','dbd9c9',12.8)
class PlantMesh:
 def __init__(self,swatch):
  self.v=[];self.f=[];self.ma=[];self.s=[];self.n=[];self.ids={};self.pal=palettes[swatch]
 def face(self,ii,ma,sm=False):
  self.f.append(ii)
  if ma not in self.ids:
   self.ids[ma]=len(self.ma);self.ma.append(ma)
  self.n.append(self.ids[ma]);self.s.append(sm)
 def poly(self,p,ma):
  i=len(self.v);self.v.extend(p);self.face((i,i+1,i+2,i+3),ma)
 def mesh(self,name):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f)
  for m in self.ma:me.materials.append(m)
  me.polygons.foreach_set('material_index',self.n);me.polygons.foreach_set('use_smooth',self.s);me.update()
  return me
 def limb(self,p,q,r,r1,mat=None,n=4):
  d=(q-p).normalized()
  if d.length<.001:return
  a=d.orthogonal().normalized();b=d.cross(a)
  if not mat:mat=bark if r>.022 else twig[1]
  if r<.009:
   self.poly([p-a*r,p+a*r,q+a*r1,q-a*r1],mat)
   self.poly([p-b*r,p+b*r,q+b*r1,q-b*r1],mat)
   return
  start=len(self.v)
  for i in range(n):
   angle=i*tau/n;k=a*cos(angle)+b*sin(angle)
   self.v.append(p+k*r);self.v.append(q+k*r1)
  for i in range(n):
   j=start+i*2;k=start+(i+1)%n*2
   self.face((j,k,k+1,j+1),mat,True)
 def green(self,b):
  return self.pal[max(0,min(6,int(b+rr(-1.6,1.66))))]
 def leaf(self,p,a,d,L,m,w=.279):
  vec=vd(a,1,d).normalized()*L;side=vd(a+pi/2,w*L,rr(-.18,.18)*L)
  self.poly([p-vec*.08,p+vec*.411-side,p+vec+U*rr(-.151,.023)*L,p+vec*.435+side],m)
 def stem(self,h,r,tall=False):
  root=V((0,0,-.04));p=root;points=[p.copy()]
  for i in range(4):
   self.limb(root+U*.267,root+vd(1.57*i,.32,.03),.113,.048,wash,5)
  for i in range(13):
   if i==0:z=.42
   elif i==1:z=1.246
   else:z=1.246+(h-1.246)*(i-1)/11
   q=p+randshift(.046 if (i<4 or tall) else .144,.0);q.z=z
   self.limb(p,q,r*1.39 if i==0 else r*(1-.071*(i-1)),r*(1-.071*i),wash if i<2 else bark,8)
   p=q;points.append(p)
  return points
 def cluster(self,p,L,shade,count=17):
  a=rr(0,tau)
  for k in range(count):
   a+=2.398
   u=rr(-.97,.98);r=(1-u*u)**.5
   q=p+vd(a,r,u)*rr(.03,.267)*L
   self.leaf(q,a+rr(-.96,.96),rr(-.581,.472)+u*.69,rr(.162,.343)*L,self.green(shade+u*1.08))
 def tree(self,kind):
  slim=kind=='avenue';mag=kind=='magnolia';plum=kind=='blue'
  H=11.59 if slim else (8.8 if mag else 5.35 if plum else 7.937)
  l=1.74 if slim else 2.583 if mag else 2.4 if plum else 3.23
  pts=self.stem(H,.145 if slim else .179,slim)
  a=rr(0,tau);count=35 if slim or mag else 29;minh=4 if mag else 5 if slim else 4
  for k in range(count):
   t=k/count;idx=min(13,round(minh+t*(13-minh)));base=pts[idx];a+=rr(1.632,2.747)
   radial=(1-.799*t**2.37) if mag else (1.-t**4)**.582
   if slim:radial*=.66+.412*sin(t*pi)
   spread=l*radial*rr(.694,1.185)
   rise=rr(.52,2.22) if slim or not mag else rr(-.029,1.312)
   if idx==13:spread*=.42
   end=base+vd(a,spread,rise)
   elbow=base.lerp(end,.512)+randshift(.251)
   self.limb(base,elbow,.081*(1-.71*t),.052*(1-.631*t),n=6)
   self.limb(elbow,end,.053*(1-.59*t),.015)
   for j in range(6):
    ch=rr(.225,1)
    b=base.lerp(elbow,ch*2) if ch<.5 else elbow.lerp(end,(ch-.5)*2)
    ang=a+(-1)**j*rr(.578,1.99)
    q=b+vd(ang,rr(.236,.91)*l*.34,rr(-.29,1.01))
    self.limb(b,q,.028*(1-t*.497),.011)
    direction=rr(0,tau)
    for u in range(3):
     p=q+vd(direction+u*2.331,rr(.14,.527) if not slim else rr(.134,.36),rr(-.292,.453))
     self.limb(q,p,.011,.004)
     self.cluster(p,rr(.853,1.294) if not slim else rr(.704,1.11),2.255+.661*t+1.156*ch+rr(-.649,.414),18 if mag else 16)
  self.cluster(pts[-1],1.4,4.1,33)
 def salix(self):
  pts=self.stem(6.751,.228);a=0
  for i in range(22):
   a+=2.465;idx=ri(5,13)
   p=pts[idx];r=rr(1.805,3.576)*(1.14-.036*idx);q=p+vd(a,r,rr(.58,2.377))
   b=p.lerp(q,.528)+randshift(.347)
   self.limb(p,b,.078,.049);self.limb(b,q,.049,.019)
   for j in range(6):
    t=b.lerp(q,rr(.2,1.));ang=a+(-1)**j*rr(.164,1.823)
    u=t+vd(ang,rr(.33,1.616),rr(-.5,.86))
    self.limb(t,u,.027,.011)
    self.cluster(u,1.,3.64,14)
    for k in range(5):
     p=u+randshift(.254);self.limb(u,p,.008,.005)
     steps=ri(6,12);L=min(u.z-.38,rr(2.156,4.74))/steps
     for n in range(steps):
      q=p+vd(ang+.213*k,.098*(1-n/steps),-L)+randshift(.062,.047)
      self.limb(p,q,.007,.003)
      for s in [-1,1]:self.leaf(p.lerp(q,rr(.07,.82)),ang+s*1.236,-1.64,rr(.272,.469),self.green(rr(2.26,4.37)),.199)
      p=q
 def hedge(self):
  for j in range(785):
   a=rr(0,tau)
   if j<360:
    x=rr(-.469,.47);y=rr(-.506,.505);z=rr(.829,1.056)
   elif j<664:
    x=rr(-.486,.474);y=pick([1,-1])*rr(.424,.49);z=rr(.114,1.)
   else:
    x=pick([-1,1])*rr(.449,.495);y=rr(-.49,.492);z=rr(.183,1.0)
   self.leaf(V((x,y,z)),a,rr(-.5,1),rr(.09,.182),self.green(1.98+z*2.33),.394)
 def bush(self):
  origin=V((0,0,-.011))
  for i in range(61):
   a=i*2.387;d=rr(-.704,.976);q=vd(a,.622*sqrt(1-d*d),.633+d*.525)
   self.limb(origin,q,.018,.006)
   self.cluster(q,rr(.451,.664),3.46+d*.954,17)


# 15  乔木与灌木布置  ──────────────────────────────────────
R.seed(4336)
bank={}
def asset(key,title,swatch,style='tree'):
 if key not in bank:bank[key]=[]
 plant=PlantMesh(swatch)
 if style=='tree':plant.tree(key)
 else:getattr(plant,style)()
 bank[key].append(plant.mesh(title+'  /  '+str(len(bank[key])+1)))
for k in range(2):
 asset('round','香樟',0);asset('magnolia','广玉兰',1);asset('blue','红叶李',3);asset('avenue','银杏',2)
 asset('ball','海桐球',k if k==1 else 4,'bush')
asset('willow','垂柳',2,'salix')
for i in range(3):asset('hedge'+str(i),'修剪篱',[4,5,3][i],'hedge')
tallcol=collection('01  中轴行道树',greenery)
tcols=collection('02  两翼庭院树',greenery)
shrubs=collection('03  花坛灌木',greenery)
ring=collection('04  池畔与外围',greenery)
for ty,x,y,z,r,sy,ang in canopies:
 if abs(x)>81 or abs(y)>64:
  c=ring
 elif ty=='avenue':c=tallcol
 else:c=tcols
 mesh=pick(bank[ty]);ob=put(mesh.name.split('  /')[0],c,mesh,(x,y,z),(r*rr(.91,1.11),r*rr(.88,1.08),r*sy),ang)
 if c==tallcol:
  sz=.863 if y<0 or y>49 else .763 if y<24 else .581 if y<36.54 else .369
  ob.scale.z*=sz;ob.scale.x*=sz*.794;ob.scale.y*=sz*.812
 if c==tcols:
  if -61<x<-39 and -47<y<-28:ob.scale*=.543
  if 17<x<28 and 26<y<37:ob.scale*=.655
  if x>40 and 28<y<34:ob.scale*=.72
 if ty=='willow' and abs(x)>22 and round(abs(x))%4==0:ob.scale*=.831
for ty,x,y,z,r,sy,ang in lowers:
 mesh=pick(bank[ty])
 sz=(r,sy[0],sy[1]) if ty.startswith('hedge') else (r,r*rr(.81,1.04),r*sy)
 put(mesh.name.split('  /')[0],shrubs,mesh,(x,y,z),sz,ang)
# Far trees continue the green belt around the campus
def groveplant(x,y,h=1.):
 if south and y>80 and y<153 and abs(x)<54:return
 ty=pick(['round','magnolia','round','avenue'])
 if abs(x)<62. and y<-107.:h*=.674
 if abs(x)<6.1 and abs(y)>125.:h*=.46
 ob=put('远处林带',beyond,pick(bank[ty]),(x,y,-.12),(h*1.324,h*1.323,h*rr(.79,1.11)),rr(0,tau))
 return ob
for s in [-1,1]:
 for j in range(3):
  for i in range(40):
   x=rr(102,121)+j*11.741
   groveplant(x*s,-138+i*7.2+rr(-2.33,2.91),rr(.861,1.997))
 for j in range(4):
  for i in range(35):
   x=(i-17)*6.015+rr(-2.556,3.021)
   if abs(x)<5.541 and j<3:continue
   y=rr(94,110)+j*11.27+(13.447 if s==-1 else 0)
   groveplant(x,y*s,rr(.965,2.094))
 for i in range(18):
  groveplant(s*(14.2+i*3.81),rr(-100.516,-97.594),rr(.74,1.236))
log('Linked tree assets '+str(len(bank)))


# 16  远处建筑  ──────────────────────────────────────
R.seed(8376)
city=collection('城市剪影  /  航拍远景示意',beyond)
def haze0(name,tint,amount):
 m=mat(name,tint,.64,.055)
 t=node(m,'Emission',(0,567));t.inputs[0].default_value=color('deedf9');t.inputs[1].default_value=2.09
 mn=node(m,'MixShader',(316,314));mn.inputs[0].default_value=amount
 link(m,m.node_tree.nodes.get('Principled BSDF').outputs[0],mn.inputs[1]);link(m,t.outputs[0],mn.inputs[2])
 link(m,mn.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
 return m
def skyline(i):
 t=.125 if not i else .24 if i==1 else .465
 return [haze0('退远  /  '+name,c,t)for name,c in [('素灰','b6bab6'),('幕墙','445967'),('深色玻璃','253e51'),('塔冠','99a6ad'),('铝板','d8d4c9'),('工地围网','328372'),('砌体','a2978e'),('塔吊','9a7655')]]
haze=[skyline(i)for i in range(3)]
def distant(x,y,w,d,h,pal,kind,frontDir=0):
 wall,blue0,marine,mste,wh,mesh,light,crane=haze[pal]
 with at(x,y,0,frontDir):
  B(0,0,h/2-.15,w,d,h+.3,wall if kind!=2 else light)
  B(0,0,h+.41,w*.617,d*.819,1.83,mste)
  ny=int(h/3.32)
  for u in [-1,1]:
   fy=u*(d/2+.09)
   if kind==0:
    B(0,fy,h*.501,w-1.169,.219,h-.136,marine)
    for i in range(12):
     if i in [5,6]:continue
     B((i-5.5)*(w-2.206)/11,fy+u*.236,h*.5,.65,.361,h-.015,wh)
    for i in range(ny):B(0,fy+u*.163,i*3.32,w,.13,.081,mste)
    for k in (-1,1):
     B(k*w*.484,fy+u*.35,h*.54,1.112,.51,h*.963,wh)
    for k in range(9):B((k-4)*w*.095,fy,h+1.77,.158,.16,3.571,mste)
    B(0,fy,h+3.544,w*.824,.205,.159,mste)
   elif kind==1:
    for i in range(ny):
     B(0,fy,1.669+i*3.32,w*.88,.169,1.58,blue0)
    for k in range(9):
     B((k-4)*w/10,fy+u*.117,h*.5,.343,.192,h,wall)
   elif kind==2:
    for k in range(6):
     B((k-2.5)*w*.159,fy,h*.493,w*.099,.186,h*.953,blue0)
    for i in range(ny):
     B(0,fy+u*.103,1.368+i*3.32,w+.179,.296,.72,light if i%5 else mste)
    for k in [-1,1]:B(k*w*.38,fy+u*.447,h*.5,w*.087,.729,h,light)
   if kind==3:
    for i in range(ny):
     B(0,fy,1.112+i*3.32,w-.427,.183,2.03,marine)
    for k in range(12):B((k-5.5)*(w-.625)/11,fy+u*.073,h*.497,.457,.242,h*.987,wall)
    B(0,fy+u*.272,h*.86,w+.867,.31,h*.325,mesh)
    for k in range(6):B(0,fy+u*.476,h*.70+k*h*.064,w+.912,.081,.157,wh)
   for k in range(4):B(u*(w*.5+.119),(k-1.5)*d*.213,h*.5,.303,d*.124,h*.978,blue0)
  if kind==3:
   Z(w*.26,d*.17,h+8,.296,17.366,crane,7)
   with at(w*.26,d*.17,h+13,rr(-.91,.61)):
    for j in [-.298,.298]:B(-13,0,j,39.9,.435,.198,crane)
    B(5.004,0,-.43,3.783,.982,1.02,mste)
    for kk in range(35):
     bar((-32.91+kk*1.142,0,.271*(-1)**kk),(-32.91+(kk+1)*1.142,0,-.271*(-1)**kk),.083,.087,crane)
    bar((0,0,3.5),(-25.,0,.251),.058,.038,crane)
with Batch('浅雾  /  参考图七的城市天际线',city):
 distant(-88.,213,40.62,25.048,77.214,0,0)
 distant(119.,226.483,42.267,32.15,63.276,1,3)
 distant(167.,231.669,34.824,30.153,63.276,0,3)
 for i in range(18):
  x=-322.+i*37.155
  if -131<x<-54 or 95<x<203:continue
  distant(x,rr(179,239),rr(21,33),rr(15.4,28.92),rr(13,32.46),1,1)
 for j in range(2):
  for i in range(16+j*5):
   x=-352.+i*(47.1-j*11)+rr(-5,5)
   distant(x,rr(285.,335.)+116*j,rr(16.,29.1),rr(17.,25.66),rr(46.,87.19),min(j+1,2),pick([1,2,2,3,2]))
 for i in range(10):distant(-174.+i*39.,rr(-252,-218),rr(19,30),22,rr(14,39),2,1,pi)
 for k in [-1,1]:
  for i in range(10):
   distant(k*rr(206,257),-187.+i*38,rr(21,33),19,rr(25,66),2,2,-k*pi*.5)
# Layered low skyline. Silhouettes are outside the nine-building model.
if 'bank' in globals():
 for sy in [-1,1]:
  for i in range(58):
   x=(i-29)*6.964+rr(-4,4)
   groveplant(x,sy*rr(147,166),rr(1.123,2.163))
  for i in range(35):
   groveplant(sy*rr(143,168),-151+i*8.63,rr(1.375,2.167))


# 17  天空和日光  ──────────────────────────────────────
try:
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 for device in prefs.devices:device.use=(device.type=='OPTIX')
 scene.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
except Exception as ex:log(str(ex));scene.cycles.device='CPU'
scene.render.engine='CYCLES'
cy=scene.cycles;ren=scene.render
cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transparent_max_bounces=5
cy.use_denoising=True;cy.preview_samples=12;cy.sample_clamp_indirect=4.
cy.use_adaptive_sampling=True;cy.adaptive_threshold=.036;cy.samples=48
if cy.device=='GPU':cy.denoiser='OPTIX'
ren.image_settings.file_format='PNG';ren.image_settings.compression=22;ren.image_settings.color_mode='RGB'
ren.resolution_x=2400;ren.resolution_y=1500;ren.resolution_percentage=100
ren.filepath='//九栋教学区预览/'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.19
world=bpy.data.worlds.new('初夏  ·  透云天光');world.use_nodes=True;scene.world=world
bg=world.node_tree.nodes.get('Background')
TC=node(world,'TexCoord',(-1680,100));SkyDir=TC.outputs['Normal']
sp=node(world,'SeparateXYZ',(-1410,80));link(world,SkyDir,sp.inputs[0])
hm=mult(world,sp.outputs[2],-1.,'MULTIPLY',(-1160,100))
sky=ramps(world,hm,[(0,'f5f7f7'),(.14,'b5d6f4'),(.48,'78a8db'),(1,'5380c0')],-852,350)
pn=vec(world,SkyDir,(1.7,1.51,4.715),(-1370,-544))
nu=noise(world,pn,2.42,6,.64,-960,-379)
nv=ramps(world,nu,[(.442,.021),(.593,.55),(.711,.95)],-721,-331)
skycol=mixc(world,nv,sky,'fffaf5',-440,140)
link(world,skycol,bg.inputs[0])
lp=node(world,'LightPath',(-1142,-926))
sth=mult(world,lp.outputs['Is Camera Ray'],1.39,'MULTIPLY',(-852,-784))
link(world,mult(world,sth,1.16,'ADD',(-478,-523)),bg.inputs[1])
def sun(name,v,power,angle,col):
 data=bpy.data.lights.new(name,'SUN');data.energy=power;data.color=col;data.angle=angle
 ob=bpy.data.objects.new(name,data);views.objects.link(ob);ob.location=V(v)*60;ob.rotation_euler=(-V(v)).to_track_quat('-Z','Y').to_euler();ob.hide_set(True);return ob
key=sun('午后斜阳',(-.66,-.852,1.44),3.72,.096,(1,.9,.773))
fill=sun('暖墙反光',(.14,.94,.86),1.103,.85,(1.,.937,.851))


# 18  教学区机位  ──────────────────────────────────────
def photo(name,p,t,f,shift=0.,orth=0):
 co=bpy.data.cameras.new(name);co.clip_start=.08;co.clip_end=1300;co.passepartout_alpha=1
 ob=bpy.data.objects.new(name,co);views.objects.link(ob)
 ob.location=p;ob.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler() if not orth else (0,0,0)
 co.lens=f;co.shift_y=shift
 if orth:co.type='ORTHO';co.ortho_scale=orth
 return ob
cameras=[
 photo('01 · 九栋全景',(91,-242,165),(0,0,9),45.1),
 photo('02 · 清颍楼正门',(1.85,49.9,1.66),(0,0,12.57),19.04,.122),
 photo('03 · 百年名校',(0,-214,52),(0,0,13),39.36,.006),
 photo('04 · 高考寄语',(-56.14,-47.34,10.36),(-51.49,-20,10.15),19.38,.022),
 photo('05 · 天井与连廊',(15.18,37.35,1.72),(36.41,34.97,6.32),16.54,.091),
 photo('06 · 檐下望主楼',(54.61,-46.29,16.21),(41.5,-21.9,15.761),20.55,.115),
 photo('07 · 校名一侧全景',(-78,235,139),(0,0,10),42.52),
 photo('08 · 正投影总平面',(0,0,220),(0,0,0),50,0,215.2),
 photo('09 · 教学楼背廊',(55.93,13.48,9.5),(58.4,-21.38,9.494),22.27,.022),
 photo('10 · 中轴穿堂',(-1.2,25.8,1.66),(0,0,3.7),26.1,.087),
 photo('11 · 连廊转折',(12.46,-37.63,6.77),(36.294,-34.605,8.48),17.56,.074),
 photo('12 · 连廊菱格',(28.22,-37.808,3.96),(37.32,-26.85,6.95),18.16,.087),
 photo('13 · 课间树荫',(.16,-72.204,6.018),(0,0,11.65),23.782,.123),
 photo('14 · 纵横廊交汇',(49.49,-9.773,13.513),(23.727,3.6,14.762),21.661,.029)]
for idx,co in enumerate(cameras):
 mk=scene.timeline_markers.new(co.name,frame=idx+1);mk.camera=co
scene.frame_start=1;scene.frame_end=len(cameras);scene.frame_set(1);scene.camera=cameras[0]


# 19  广场两侧配楼  ──────────────────────────────────────
# Inward faces of the two supplementary blocks along the forecourt
R.seed(207)
terracotta=stri('陶砖色竖向壁柱','874332','bf7654',4.5,(1,1,.16))
posterred=mat('门厅  /  校园红','851f2c',.39,.2)
greentint=mat('青绿隔热玻璃','284451',.166,.568)
SX=19.62;SY=89.64;flankL=3*rw+2*sw
def annex(s):
 with at(s*SX,SY,0,-s*pi/2):
  with Batch('南广场  /  五层配楼柱网与陶砖线脚',wcol):
   B(0,5.669,.154,flankL+.629,11.998,.254,stone)
   for f in range(6):
    z=Z0+f*D
    B(0,.131,z-.082,flankL+.02,.524,.363,trim)
    B(0,-.203,z-.191,flankL,.099,.102,ivory)
    B(0,9.919,z-.103,flankL,3.19,.237,plaster,stonefloor)
    B(0,11.33,z-.219,flankL,.436,.495,trim)
    if f<5:
     B(0,11.238,z+.087,flankL,.31,.159,stone)
     for k in range(11):
      xx=(k-5)*pitch
      if f:rail(xx,11.244,z+.133,3.276)
      B(xx,9.87,z+3.441,.303,3.072,.498,plaster)
      Z(xx+.991,9.811,z+3.425,.134,.078,globe,10)
   for x in [-flankL/2,flankL/2]+[(i-4.5)*pitch for i in range(10)]:
    B(x,-.082,H0*.5,.688,.778,H0,pier)
    B(x,11.259,H0*.5,.521,.672,H0,pier)
    B(x,-.485,H0*.5,.447,.089,H0,ash)
   for side in (-1,1):
    x=side*(flankL/2-sw)
    B(x,-.738,H0*.5,.737,1.109,H0,terracotta)
    for j in (-1,1):
     B(x+.443*j,-.788,H0*.5,.118,1.156,H0,coin)
     Z(x+.578*j,-.422,H0*.5,.065,H0,grey,8)
    for k in range(5):
     z=Z0+k*D
     B(x,-1.336,z+.041,.933,.102,.051,dirt)
   B(0,5.588,H0-.077,flankL,11.466,.151,plaster)
  with Batch('南广场  /  灰瓦挑檐与屋面',wcol):
   with at(0,lane/2):pitched(flankL+.46,lane,H0,1.34)
  for f in range(5):
   for sid in [-1,1]:
    with at((flankL/2-sw/2)*sid,0,Z0+f*D):
     inst('南配楼  /  菱格梯窗',wcol,stairMesh[f])
   for j in (-1,0,1):
    with at(j*rw,0,Z0+f*D):inst('南配楼  /  三开间窗墙',wcol,pick(roomMesh))
  for sid in [-1,1]:
   with at(sid*flankL*.5,5.75,0,sid*pi/2):
    with Batch('配楼  /  青玻璃转角与进厅',wcol):
     B(0,.042,H0*.5,11.797,.468,H0,tower)
     for xx in [-2.441,2.441]:
      B(xx,-.237,H0*.5,1.671,.312,H0-.193,al)
      for j in range(5):
       z=Z0+j*D+1.926
       for p in [-1,1]:B(xx,-.414,z+.95*p,1.572,.139,1.839,greentint)
       B(xx,-.484,z,1.627,.133,.061,alu)
       B(xx,-.512,z,.048,.057,3.82,iron)
     for x in [-5.579,-3.633,0,3.633,5.579]:B(x,-.471,H0*.5,.427 if x else 2.976,1.089,H0,pier)
     for x in (-4.621,4.621):
      for j in range(5):
       z=Z0+j*D+1.966
       B(x,-.354,z,1.438,.226,2.874,al)
       B(x,-.468,z,1.289,.075,2.735,glassSet[1])
       B(x,-.522,z+.505,1.305,.087,.066,alu)
       B(x,-.517,z-1.438,1.629,.551,.184,trim)
     B(0,-.477,19.563,7.569,1.913,.549,pier)
     B(0,-.774,3.946,7.468,1.26,1.894,posterred)
     B(0,-.534,2.953,7.542,2.967,.173,al)
     B(0,-1.139,1.576,4.714,.161,2.803,iron)
     for j in range(4):
      x=(j-1.5)*1.13
      B(x,-1.235,1.577,1.067,.098,2.578,greentint)
      B(x+.438*(-1)**j,-1.319,1.313,.052,.083,.579,edge)
     B(0,-1.471,.116,5.784,1.146,.182,stone)
     caption('踏实向上　做到极致　超越自己',0,-1.45,4.032,6.621,.462,white,2,False,.015)
     B(4.57*s,-.616,14.21,1.242,.096,4.038,brass)
     caption('阜阳三中',4.57*s,-.695,14.21,.756,3.499,signblack,0,True)
annex(-1);annex(1)


# 20  教学区门楼  ──────────────────────────────────────
R.seed(16845)
doorbrick=bond('南门  /  暖灰条砖','88817e','a09996','564e4c',.225)
eaves=basic('垂瓦  /  青灰釉','586066',.342,.113)
eaves1=basic('檐下  /  哑银包边','8d979f',.39,.368)
eaves2=basic('瓦陇  /  灰蓝','637079',.39,.23)
cedar=stri('南门木扇','522a1d','9a5432',3.42,(10.,9.,.115),.504,.0,.0018)
cert=mat('金色铜字','ffc043',.275,.64,emit=.191)
cedarg=basic('门楹绿字','197139',.544,.021)
ruby=mat('印章  /  朱砂','b33621',.48,.104)
def ridge(L,d,z,rise,n,style=0):
 # Double pitched pantiles with bent lips and lifted outer corners.
 half=d/2;dx=(L-.15)/(n-1)
 def arch(x,u):
  return z+rise*(1-u)**1.24+.206*(abs(x)*2/L)**6*(1-.27*u)+.065*(u**7)
 for q in [-1,1]:
  for j in range(9):
   a,b=j/9,(j+1)/9
   for k in range(10):
    m=L*(k/10-.5);x=m+.1*L
    ps=[(m,half*a*q,arch(m,a)),(x,half*a*q,arch(x,a)),(x,half*b*q,arch(x,b)),(m,half*b*q,arch(m,b))]
    quad(ps if q>0 else ps[::-1],eaves)
   for sign in [-1,1]:
    m=sign*L/2
    quad([(m,half*a*q,arch(m,a)),(m,half*b*q,arch(m,b)),(m,half*b*q,z-.135),(m,half*a*q,z-.135)],doorbrick)
  for i in range(n):
   x=(i-(n-1)*.5)*dx
   m=pick([eaves1,eaves2,eaves2,eaves2])
   for j in range(5):
    a=j*.2;b=(j+1)*.2
    C((x,q*half*a,arch(x,a)+.051),(x,q*half*b,arch(x,b)+.051),.071 if style else .083,m,8)
   zz=arch(x,1)+.051
   C((x,q*half,zz),(x,q*(half+.127),zz+.024),.093 if style else .102,eaves1,10)
   C((x,q*(half+.13),zz+.022),(x,q*(half+.142),zz+.022),.064,eaves,10)
  for k in range(20):
   x1=(k/20-.5)*L;x2=x1+.05*L
   bar((x1,q*half,arch(x1,1)-.046),(x2,q*half,arch(x2,1)-.046),.195,.117,eaves)
  for i in range(11):
   x=(i-5)*L*.0969
   B(x,q*(half-.48),z-.164,.127,.896,.18,barkwood)
   B(x,q*(half-.83),z-.324,.133,.266,.393,wood)
   bar((x,q*(half-.83),z-.508),(x,q*(half-.286),z-.163),.111,.129,wood)
 for j in range(23):
  a=(j/23-.5)*L;b=a+L/23
  C((a,0,arch(a,0)+.09),(b,0,arch(b,0)+.09),.149,eaves1,10)
 B(0,0,z-.121,L,d-.27,.179,tilebase)
def poster(x,y,z,w,h,style):
 with at(x,y,z):
  B(0,0,0,w+.08,.118,h+.06,umber)
  B(0,-.081,0,w,.045,h,white)
  frame(0,-.107,0,w-.038,h-.038,.034,coin,.016)
  for j in range(3):B((j-1)*w*.232,-.122,-.009,.105*w,.014,h*.716,(maroon,red,maroon)[j])
  for j in range(7):B(0,-.133,h*(j-3)*.099,w*.721,.01,h*.029,ivory)
with at(0,gateY,0,pi):
 with Batch('教学区正门  /  灰砖门洞与白色套口',gatecol):
  B(0,2.823,5.618,20.86,5.586,1.617,doorbrick)
  B(0,2.789,4.789,15.2,5.388,.168,plaster)
  for s in [-1,1]:
   B(s*9.062,2.814,2.491,2.768,5.566,4.868,doorbrick)
   B(s*9.056,2.86,.266,2.807,5.734,.421,tilebase)
   B(s*7.431,2.78,2.564,.471,5.559,4.497,plaster)
   B(s*7.629,0,2.627,.431,.276,5.171,white)
   B(s*7.294,.051,2.522,.258,.325,4.695,stonefloor)
   B(s*6.216,5.327,2.538,2.074,.354,4.493,ash)
   B(s*6.218,5.326,.421,2.1,.425,.221,rib)
   poster(s*6.163,5.123,2.91,.894,1.316,0)
   B(s*7.379,-.172,2.435,.676,.117,3.895,cedar)
   frame(s*7.379,-.238,2.435,.652,3.811,.024,coin,.016)
   for zz in [.714,4.171]:
    for xx in (-.244,.244):oval(s*7.379+xx,-.241,zz,.024,.022,.024,brass,6)
   for m in (1,2):
    Z(s*3.511,1.64*m,4.626,.232,.174,iron,16)
    Z(s*3.511,1.64*m,4.535,.185,.042,globe,16)
  for y in [-.02,5.622]:
   B(0,y,4.994,15.644,.212,.447,white)
   B(0,y,4.711,14.745,.238,.21,stonefloor)
   for k in range(155):
    B((k-77)*.131,y,5.332,.128,.088,.208,gable)
  for s in (-1,1):
   # Turned-up gable cheeks and cap bricks
   for i in range(2):
    a=2.816+(i*2-1)*3.417
    x=s*10.214
    p1=(x,a,7.529);p2=(x,2.816,8.353)
    for q in [-1,1]:
     m=x+.219*q
     quad([(m,a,6.112),(m,a,7.526),(m,2.816,8.353),(m,2.816,6.112)],doorbrick)
    B(x,(a+2.816)*.5,6.824,.437,3.417,1.4,doorbrick)
    bar(p1,p2,.442,.092,doorbrick)
    bar((x,a,7.604),(x,2.816,8.428),.544,.105,eaves)
    for k in range(9):
     d0=k/9;t=d0+1/18
     B(x,a+(2.816-a)*t,7.484+.414*t,.433,.382,.828*t+.091,doorbrick)
  B(0,2.841,6.415,20.519,5.442,.192,doorbrick)
 with Batch('瓦檐  /  筒瓦、滴水和木挑梁',gatecol):
  ridge(20.123,7.315,6.71,1.179,53)
 with Batch('安徽省阜阳市第三中学  /  金属立字',gatecol):
  for i,letter in enumerate('安徽省阜阳市第三中学'):
   caption(letter,-.237+(i-4.5)*1.283,-.097,5.795,.688 if letter in '中省学' else .831,.448 if letter=='三' else .918,cert,0,False,.043)
  for k in range(2):
   B(6.517,-.099,5.536+k*.222,.172,.13,.18,ruby)
   frame(6.518,-.172,5.534+k*.222,.166,.169,.014,cert,.016)
  caption('题',6.262,-.114,5.793,.136,.241,cert,0,False,.021)
 with Batch('门联  /  右  ·  素养为体，个性为用',gatecol):
  caption('素养为体个性为用',7.379,-.258,2.446,.394,3.364,cedarg,2,True,.013)
 with Batch('门联  /  左  ·  暂用教室墙上文字',gatecol) as ob:
  caption('自主自律自强自信',-7.379,-.258,2.446,.393,3.364,cedarg,2,True,.013)
 ob.obj['说明']='左联难以辨认，暂用教室照片上的八字，独立可换。'
 for s in (-1,1):
  with at(s*14.61,.33,0):
   with Batch('南门  /  东西木屏与侧檐',gatecol):
    B(0,0,4.878,8.678,1.13,.863,doorbrick)
    for i in range(5):
     B((i-2)*2.074,0,2.361,.319,1.111,4.647,doorbrick)
     B((i-2)*2.074,0,.317,.347,1.138,.585,tilebase)
    for i in range(4):
     x=(i-1.5)*2.074
     B(x,.132,2.236,1.873,.33,4.438,umber)
     for j in range(10):B(x+(j-4.5)*.176,-.048,2.266,.172,.116,4.318,cedar)
    ridge(8.635,2.837,5.406,.674,23,1)
  with Batch('南门  /  低围墙、方格洞与宣传橱窗',gatecol):
   for x,y,ang,l in [(s*16.11,-2.335,s*pi/2,4.649),(s*17.887,-4.584,0,3.762),(s*24.37,1.731,0,11.46)]:
    with at(x,y,0,ang):
     B(0,0,1.02,l,.357,1.962,doorbrick)
     B(0,0,2.052,l+.084,.477,.119,eaves)
     B(0,0,.218,l,.441,.368,tilebase)
     if l<6:
      B(0,-.211,1.183,l-.456,.116,1.351,al)
      B(0,-.288,1.183,l-.62,.084,1.22,white)
      B(0,-.336,1.676,l-.916,.01,.108,maroon)
      for i in range(3):
       w=(l-.94)/3
       B((i-1)*w,-.337,1.448,w*.943,.023,.129,boards[i])
       for j in range(8):B((i-1)*w,-.341,.724+j*.081,w*rr(.663,.933),.025,.019,grey)
     else:
      for i in range(13):
       x=(i-6)*.86
       B(x,-.191,1.14,.249,.052,.658,dark)
       B(x,-.223,.826,.276,.166,.067,stone)
  with Batch('盆景托座',gatecol):
   for i in range(2):
    x=s*(8.529+i*1.386)
    Z(x,-.784,.238,.259,.358,wood if i else umber,14,.389)
    Z(x,-.784,.391,.397,.101,cedar,14)
    Z(x,-.784,.444,.338,.033,earth,14)
  for i in range(2):
   x=s*(8.529+i*1.386)
   put('门柱两旁盆栽',gatecol,pick(bank['ball']),(x,-.784,.417),(.62,.598,.616 if i else .885))
# Entrance row end faces. Set back two dark openings with an ochre cantilever.
for s in [-1,1]:
 with at(s*inner,55.53,0,-s*pi/2):
  with Batch('南排长楼  /  门楼上方的橙色挑台',gatecol):
   x=-s*2.047
   for zz in [10.137,13.861]:
    B(x,-.252,zz,2.115,.149,2.604,al)
    B(x,-.349,zz,1.935,.081,2.444,screen[2])
    B(x,-.411,zz,.048,.069,2.451,alu)
    B(x,-.411,zz+.573,2.022,.091,.098,alu)
    for q in (-1,1):B(x+q*1.097,-.394,zz,.199,.522,2.713,gable)
    B(x,-.426,zz+1.38,2.336,.573,.141,tower)
   B(x,-.929,12.821,2.474,1.554,.923,ochre)
   B(x,-.914,13.292,2.417,1.449,.042,stone)
   rail(x,-1.636,13.275,2.397,.415,iron,.22)
   for q in [-1,1]:
    with at(x+q*1.173,-1.047,13.273,pi/2):rail(0,0,0,1.176,.415)
# The still photos also include a split sign and a version with a red cloth over the lintel.
def showon(obj,keys):
 for k,shown in keys:
  obj.hide_render=not shown;obj.hide_viewport=not shown
  obj.keyframe_insert(data_path='hide_render',frame=k)
  obj.keyframe_insert(data_path='hide_viewport',frame=k)
obj0=next(o for o in signs.objects if '阜阳市第三中学' in o.name)
showon(obj0,[(6,True),(7,False),(8,False),(9,True)])
with at(a=pi):
 with Batch('另一版  /  百年名校　阜阳三中',signs) as alt:
  for s,label in [(-1,'百年名校'),(1,'阜阳三中')]:
   x=s*10.494
   for k in range(5):
    B(x+2.551*(k-2),-6.108,47.61,.054,.102,4.463,iron)
   for z in (45.585,49.863):B(x,-6.097,z,10.229,.077,.054,iron)
   caption(label,x,-6.182,47.774,10.107,3.669,maroon,0,False,.099)
 showon(alt.obj,[(6,False),(7,True),(8,True),(9,False)])
with at(0,gateY,0,pi):
 def roll(x):return 4.85+.249*(x/8.971)**2
 def foldgate(x,z):return -.342-.177*(1-(x/8.941)**2)+.032*sin(3.35*x+1.663*z)
 with Batch('门楼节日红幅  /  第八机位',gatecol) as localflag:
  grid(144,8,lambda u,v: ((u-.5)*17.996,foldgate((u-.5)*17.996,roll((u-.5)*17.996)+.66*(v-.5)),roll((u-.5)*17.996)+.66*(v-.5)),silk)
  line='富强 民主 文明 和谐 自由 平等 公正 法治 爱国 敬业 诚信 友善'
  for i,ch in enumerate(line):
   if ch==' ':continue
   x=(i-(len(line)-1)*.5)*.498
   caption(ch,x,-.021,roll(x),.391,.428,white,1,False,.007,foldgate)
  for s in (-1,1):
   for q in (-1,1):C((s*8.992,-.347,roll(8.992)+q*.286),(s*9.136,-.039,roll(8.992)+q*.316),.013,white,6)
 showon(localflag.obj,[(7,False),(8,True),(9,False)])
scene.frame_set(1)


# 21  踏實景石与花坛  ──────────────────────────────────────
from mathutils import noise as mn
R.seed(9371)
def granite():
 m=mat('踏實石  /  石英、赭带与云母','b29b7d',.724,.018)
 v=pos(m)
 skew=vec(m,v,(.43,.66,.76),(-1384,575))
 n=node(m,'TexNoise',(-1130,757));link(m,skew,n.inputs[0])
 n.inputs['Scale'].default_value=2.62;n.inputs['Detail'].default_value=6.7
 n.inputs['Roughness'].default_value=.535;n.inputs['Distortion'].default_value=.488
 a=ramps(m,n.outputs[0],[(.149,'685748'),(.342,'887562'),(.439,'a18871'),(.495,'b8a38c'),(.546,'c2b19a'),(.615,'9f9684'),(.68,'7d7569'),(.74,'d7cbb1')],-772,630)
 k=noise(m,v,163.1,3,.65,-1175,229)
 b=ramps(m,k,[(.245,'383129'),(.422,'776655'),(.48,'c1aa93'),(.61,'ecdec9'),(.696,'fff6ed')],-848,221)
 q=mixc(m,.61,a,b,-347,521,'MULTIPLY')
 den=noise(m,v,8.55,6,.57,-1180,-244)
 stain=ramps(m,den,[(.17,'44342d'),(.322,'977458'),(.414,'e1ded4'),(.568,'fffcf1'),(.7,'d3cec0')],-835,-184)
 rockbase=mixc(m,.775,q,stain,-92,453,'MULTIPLY')
 v0=vec(m,v,(.95,.323,1.432),(-1332,-648))
 veins=noise(m,v0,1.121,6,.52,-1011,-606)
 streak=ramps(m,veins,[(.153,'685344'),(.321,'cabdae'),(.406,'b89e8e'),(.42,'685046'),(.436,'fcdcb4'),(.467,'fff9e5'),(.545,'f3e3cb'),(.586,'a08f80'),(.66,'817d73'),(.826,'91867b')],-725,-806)
 link(m,mixc(m,.748,rockbase,streak,-84,676,'MULTIPLY'),sock(m,'Base Color'))
 relief(m,mult(m,mult(m,den,2.44,'MULTIPLY'),k,'ADD'),.023,.824)
 return m
gran=granite()
verm=mat('题字  /  朱红矿物漆','b80c1b',.352,.19,emit=.076,bump=(153,.152,.002))
vermd=mat('笔锋  /  阴刻底','530c11',.731)
pearl=stri('落款白石片','c6ad94','ebdfcb',5.63)
def rockrough(x,z,depth=0):
 t=V((x*.666+3.036,depth+.56,z*.919-.88))
 a=mn.fractal(t,1.06,2.11,5,noise_basis='PERLIN_NEW')
 b=mn.noise(t*4.22,noise_basis='PERLIN_NEW')
 return .289*a+.082*b+.021*mn.noise(t*16.32,noise_basis='PERLIN_NEW')
def cap(x):
 vs=[(-6,.353),(-4.42,.743),(-4.09,1.554),(-3.68,2.421),(-3.17,2.84),(-2.76,2.797),(-2.2,2.655),(-.9,2.594),(.261,2.526),(.857,2.425),(1.976,2.26),(2.839,2.013),(3.648,1.549),(4.107,1.032),(4.864,.288)]
 for (xa,a),(xb,b)in zip(vs,vs[1:]):
  if xa<=x<xb:return a+(b-a)*(x-xa)/(xb-xa)
 return .401
def pyrock(x,z,back=-1):
 u=abs((x-.07)/4.419)
 h=(z+.061)/max(.2,cap(x)+.068)
 f=(max(.0,1-min(1,u)**4.88))**.341
 d=1.524*(.886+.136*sin(2.59*h))*f*(max(0,1-h**4.25))**.35
 r=rockrough(x,z,back*.887)
 # localized flattened shelf for the two carved characters
 r*=1-.75*exp(-((x+.597)/2.01)**6-((z-1.358)/.85)**6)
 cr=0.
 for k,ang,amp in [(-2.096,.701,.102),(1.221,-.798,.134),(2.865,.645,.104),(-3.274,-.532,.094)]:
  dx=x-k-ang*(z-1.35)+.061*sin(6*z+k)+.046*sin(13*z)+.146*r
  cr+=amp*exp(-(dx/.031)**2)+amp*.461*exp(-((dx+.041)/.13)**2)
 return back*max(.0001,d*(1+r*.609-cr))
def rockpoint(u,v,q):
 x=(u*2.-1.)*4.419+.07
 z=(cap(x)+.061)*v-.061
 y=pyrock(x,z,q)
 x+=.16*max(0,abs(x)-3.)*sin(z*3.+1.92*x)*v
 if v>.754:z+=.092*mn.noise(V((2.455*x,y*.85,2.366*z)),noise_basis='PERLIN_NEW')*((v-.754)/.246)**2
 return (x,y,z)
with at(0,rockY,.217,pi):
 with Batch('踏實  /  不规则花岗岩与石脉',stonecol) as rock:
  for q in [-1,1]:
   grid(211,94,lambda u,v:rockpoint(u if q<0 else 1.-u,v,q),gran)
  for v in [0,1]:
   for n in range(211):
    a=n/211;b=(n+1)/211
    quad([rockpoint(a,v,-1),rockpoint(b,v,-1),rockpoint(b,v,1),rockpoint(a,v,1)],gran)
 def inscription(letter,x0,z0,w,h,font,ma,raise_,depth=0):
  vv,ff=glyphs(letter,font,False,depth)
  offset=len(G.v)
  for x1,z1,extr in vv:
   x=x0+x1*w;z=z0+z1*h
   G.vert((x,pyrock(x,z)-extr-raise_,z))
  for f in ff:G.face([offset+i for i in f],ma)
 with Batch('踏實  /  随石面起伏的朱红书法',stonecol) as let:
  for char,x,w in [('踏',-1.458,.729),('實',.422,.642)]:
   inscription(char,x,1.406,w+.032,.896,2,vermd,.018,.014)
   inscription(char,x,1.417,w,.886,2,verm,.037,.012)
  for k in range(4):
   u=.126-.224
   for j in range(3):
    x=1.49+j*.082
    z=.91+k*.166
    quad([(a,pyrock(a,b)-.028,b)for a,b in [(x,z),(x+.082,z),(x+.082,z+.166),(x,z+.166)]],pearl)
  for i,a in enumerate('三中'):
   inscription(a,1.61,1.392-.207*i,.133,.152,2,ruby,.066,.004)
  B(1.61,pyrock(1.61,.999)-.066,.999,.082,.052,.087,ruby)
 let.obj['释文']='踏實'
 # flanking ornamentals
 for s in [-1,1]:
  with at(5.162*s,-.421,.239):
   with Batch('两侧  /  造型松与枯枝',stonecol):
    C((0,0,0),(-.228*s,0,.715),.097,bark,9,.074)
    C((-.228*s,0,.715),(.119*s,.051,1.594),.069,bark,8,.047)
    for j in range(7):
     a=1.772*j+s
     x=.803*cos(a)*(1.-.081*j);y=.73*sin(a)
     h=1.064+j*.264
     C((-.207*s,0,.841),(.6*x,.74*y,h-.231),.051,bark,8,.029)
     C((.6*x,.74*y,h-.231),(x,y,h),.033,bark,7,.021)
   for j in range(7):
    a=1.772*j+s
    x=.803*cos(a)*(1.-.081*j);y=.73*sin(a)
    h=1.064+j*.264
    put('景石  /  造型松云片',stonecol,pick(bank['ball']),(x,y,h-.132),(.827,.782,.319),a)
# High-density leaves on the near shrubs. Stems, flowers and lawn are separate meshes.
R.seed(7402)
moss=PlantMesh(1)
for j in range(9231):
 a=j*2.3998;t=rr(-.812,1.)
 r=sqrt(1.-t*t)
 p=vd(a,r,t*.926)*rr(.884,1.031)+V((0,0,.789))
 ink1=pick(palettes[3][:5]) if t>.38 and rr(0,1)>.832 else moss.green(2.916+t*1.67)
 moss.leaf(p,a+rr(-1.68,1.68),rr(-.4,1.445)+.52*t,rr(.053,.121),ink1,.331)
nearleaf=moss.mesh('小叶红尖  /  球形修剪')
for s in (-1,1):
 put('石前红叶石楠',stonecol,nearleaf,(5.58*s,rockY+3.312,.242),(1.032,.987,1.028),s*2.672)
 with Batch('石楠球暗部',stonecol):
  oval(s*5.58,rockY+3.312,1.,.946,.882,.847,hedgebase)
petals=PlantMesh(4)
pollen=mat('花芯  /  琥珀','e28414',.57)
for j in range(833):
 a=tau*j/833
 x=rr(-4.258,4.258);y=rr(-.387,.387);z=rr(.196,.398)
 v=V((x,y,z))
 for k in range(4):
  petals.leaf(v-U*rr(.062,.139),rr(0,tau),rr(-.32,1.53),rr(.04,.089),petals.green(3.673))
 for k in range(7):
  d=j+k*tau/7
  petals.leaf(v,d,.363,rr(.028,.05),hedgegold if k%2 else pollen,.402)
put('细叶与金黄小花',stonecol,petals.mesh('近景花带'),(0,rockY+3.381,.226))
lawn=PlantMesh(4)
for j in range(16913):
 x=rr(-6.898,6.898);y=rr(3.743,5.033)
 lawn.leaf(V((x,y,.222)),rr(0,tau),rr(1.082,3.262),rr(.034,.112),lawn.green(rr(1.2,5.3)),.091)
put('石畔草尖',stonecol,lawn.mesh('草尖与杂色地被'),(0,rockY,0))


# 22  外门、值班室和街灯  ──────────────────────────────────────
# Exterior square. Architectural details from the first seconds of the clip.
R.seed(265)
pewter=basic('伸缩门  /  不锈钢','8c9397',.33,.782)
lightalloy=basic('伸缩门  /  暖铝','c2ac72',.293,.592)
powder=basic('电泳褐色铝框','412f2a',.392,.38)
blacktop=basic('黑橡胶','232328',.672)
opal=mat('外门  /  乳白条板','cdc5b6',.429,.306,emit=.157)
signal=mat('灯箱  /  绯红','ea1420',.39,.094,emit=1.203)
placard=mat('灯箱  /  蓝底','123568',.542,.066)
with at(0,fenceY,0,pi):
 with Batch('南外门  /  双扇细槽挡板',entrycol):
  for s in (-1,1):
   with at(s*2.123):
    B(0,0,.876,4.183,.179,1.291,powder)
    for i in range(41):
     x=(i-20)*.098
     B(x,-.106,.871,.094,.073,1.129,opal)
    B(0,-.121,1.502,4.177,.167,.088,powder)
    B(0,-.178,1.422,3.934,.054,.023,globe)
    B(0,0,.176,4.062,.145,.076,al)
    for k in [-1,1]:
     B(k*2.047,0,.831,.078,.307,1.456,powder)
     C((k*1.932,-.085,.118),(k*1.932,.074,.118),.089,blacktop,12)
   with at(s*4.412):
    rounded(0,0,.791,.529,.653,1.496,.069,al)
    B(0,-.321,.805,.423,.071,1.212,pewter)
    B(0,-.373,1.321,.329,.042,.126,powder)
    B(0,-.396,1.325,.207,.01,.031,signal)
    B(0,-.014,.116,.548,.72,.134,al)
 with Batch('南外门  /  两侧折叠斜撑与轮组',entrycol):
  for s in [-1,1]:
   B(s*5.386,0,.897,.472,.729,1.628,al)
   B(s*5.386,-.4,.854,.425,.087,1.391,lightalloy)
   B(s*5.386,-.46,1.351,.337,.089,.387,placard)
   for j in range(3):
    B(s*5.386,-.508,1.246+.102*j,.28-.037*j,.014,.067,[globe,signal,globe][j])
   for j in range(15):
    x=s*(5.703+j*.358)
    for dy in [-.261,.26]:
     C((x,dy,.211),(x,dy,1.795),.027,pewter,7)
     Z(x,dy,1.834,.056,.114,lightalloy,8,.044)
     for side in (-1,1):
      y=dy+.041*side
      bar((x,y,.236 if side==1 else 1.729),(x+s*.717,y,1.729 if side==1 else .236),.028,.037,pewter if side==1 else lightalloy)
    C((x,-.269,1.77),(x,.27,1.77),.039,lightalloy,7)
    C((x,-.248,.211),(x,.248,.211),.022,pewter,7)
    if j%2==0:
     C((x,-.315,.136),(x,-.198,.136),.097,blacktop,12)
     C((x,-.332,.136),(x,-.313,.136),.042,alu,12)
 for s in (-1,1):
  with at(s*12.045,.498,0):
   with Batch('广场外缘  /  灰砖门房与平屋面花池',entrycol):
    B(0,0,.686,3.706,4.57,1.366,doorbrick)
    B(0,.7,2.181,3.684,3.233,1.732,doorbrick)
    B(0,0,3.26,4.437,5.224,.531,tower)
    B(0,0,3.546,4.49,5.304,.068,trim)
    B(0,0,3.599,4.081,4.891,.116,turf)
    B(0,-2.14,2.15,3.562,.082,1.614,greentint)
    for j in range(4):B((j-1.5)*1.167,-2.236,2.193,.075,.081,1.781,alu)
    B(0,-2.276,1.297,3.812,.354,.135,stonefloor)
    B(0,-2.252,2.728,3.6,.095,.076,alu)
    for q in [-1,1]:B(q*1.823,-1.814,2.16,.286,.481,1.756,tower)
   for i in range(8):put('低矮屋面种植',entrycol,pick(bank['ball']),(rr(-1.53,1.537),rr(-1.832,1.861),3.571),(.677,.747,.326))
  with Batch('南围墙  /  小青瓦与间隔墙垛',entrycol):
   B(s*49.146,0,1.071,70.6,.449,2.191,doorbrick)
   B(s*49.146,0,2.194,70.6,.711,.181,eaves)
   for i in range(17):
    B(s*(13.952+4.264*i),0,1.183,.698,.681,2.353,pier)
    B(s*(13.952+4.264*i),0,2.419,.861,.815,.104,eaves)
with Batch('广场  /  四面灯箱、路灯与悬挂小牌',streetcol):
 for s in [-1,1]:
  for y in [70.54,83.021,95.837,109.134,116.58]:
   x=s*(9.14 if y<73 else 9.863)
   with at(x,y,.059,pi):
    B(0,0,.081,.445,.445,.152,stone)
    B(0,0,1.243,.141,.142,2.474,grey)
    B(0,0,2.166,.579,.587,.898,al)
    B(0,0,2.673,.666,.664,.122,iron)
    for j in range(4):
     with at(a=j*pi/2):
      B(0,-.3,2.163,.514,.023,.788,white)
      B(0,-.321,2.164,.474,.015,.722,red if (j+int(y))%2 else boards[j])
      B(0,-.338,2.342,.382,.014,.218,ivory)
      for k in range(4):B(0,-.335,1.931+k*.055,.347-.048*(k==0),.023,.019,white)
  for y in [77.116,90.04,103.111,118.05]:
   x=s*16.983
   Z(x,y,.341,.167,.586,al,10)
   Z(x,y,3.361,.082,6.684,iron,12,.059)
   C((x,y,6.407),(x-s*2.374,y,6.407),.036,grey,8)
   C((x,y,6.486),(x-s*2.374,y,6.486),.021,grey,8)
   B(x-s*1.908,y,6.339,.519,.222,.151,al)
   Z(x-s*2.099,y,6.189,.059,.403,grey)
   oval(x-s*2.099,y,5.958,.198,.199,.241,globe,12)
   Z(x-s*2.099,y,6.066,.201,.111,grey,12,.143)
   Z(x-s*2.099,y,5.918,.201,.028,grey,12)
  for y in [73.8,96.87,114.37]:
   bench(s*16.96,y,-pi/2*s)
  for y in [71.486,96.364]:
   B(s*18.886,y,.523,.441,1.107,.978,iron)
   for j in (-1,1):
    B(s*18.886,y+j*.259,.496,.469,.462,.814,grey if j>0 else green)
    B(s*18.886,y+j*.26,.792,.483,.311,.174,dark)
   B(s*18.886,y,1.111,.633,1.121,.113,grey)
for s in [-1,1]:
 # Rooftop red lettering, seen in the aerial reference
 with at(s*(SX+5.53),SY,0,-pi/2*s):
  with Batch('配楼  /  金属标语支架',wcol):
   for j in range(2):
    x=(2*j-1)*8.118
    B(x,-.76,22.252,13.99,.117,.091,grey)
    B(x,-.76,24.125,13.99,.096,.085,grey)
    for i in range(11):
     px=x+(i-5)*1.387
     B(px,-.759,22.931,.041,.062,2.612,al)
     bar((px,-.785,24.031),(px,.715,21.23),.064,.041,grey)
    text0=(['素养为体','个性为用'] if s>0 else ['踏实向上','超越自己'])[j]
    caption(text0,x,-.897,23.236,12.586,1.649,maroon,2,False,.071)
# Low poly cars as secondary scale references for the rear parking aisles
bodym=[basic('车漆  /  '+str(i),u,.235,.442)for i,u in enumerate(['e7e7e4','b6bdc4','223443','79382a','1f2327'])]
for s in (-1,1):
 for j in [1,2,4,5,8,10,11,12,14,15]:
  with at(s*33.275,69.+(j+.5)*2.833,.061,(pi/2 if s>0 else -pi/2)+rr(-.042,.042)):
   with Batch('行道树下  /  停车位',streetcol):
    cm=pick(bodym)
    rounded(0,0,.548,1.849,4.256,.598,.34,cm)
    rounded(0,.193,.963,1.711,2.728,.576,.481,greentint)
    rounded(0,.267,1.282,1.669,2.49,.167,.478,cm)
    B(0,.183,1.02,1.737,.111,.501,al)
    for k0 in [-1,1]:
     B(k0*.636,-2.111,.606,.395,.042,.155,white)
     B(k0*.636,2.113,.627,.434,.042,.145,red)
     for k1 in [-1,1]:
      C((k0*.789,k1*1.411,.308),(k0*.964,k1*1.411,.308),.307,blacktop,12)
      C((k0*.962,k1*1.411,.308),(k0*.975,k1*1.411,.308),.174,grey,12)


# 23  暮色与夜灯  ──────────────────────────────────────
# Keyframed dusk state. No handlers or drivers are required when the file reopens.
night0=27
def switch(prop,path,dayvalue,nightvalue):
 for f,v in [(night0-1,dayvalue),(night0,nightvalue)]:
  setattr(prop,path,v);prop.keyframe_insert(data_path=path,frame=f)
def nsock(sock0,d,n):switch(sock0,'default_value',d,n)
def nightemit(ma,h,e,r=0):
 sock(ma,'Emission Color').default_value=color(h)
 nsock(sock(ma,'Emission Strength'),r,e)
def lum(n,c,power):
 m=mat(n,'cbcabd',.33,.068)
 nightemit(m,c,power)
 return m
traces=[lum('主楼灯槽  /  金橙','ff810a',17.5),lum('主楼灯槽  /  竹青','3ef782',10.0),lum('主楼灯槽  /  米白','daeaff',8.7)]
nightemit(toplett,'ff2b12',8.6)
nightemit(verm,'e71c19',.43,.066)
nightemit(cert,'ffe4ae',.795,.191)
nightemit(globe,'ffeaca',4.6,.1)
nightemit(opal,'ffe0af',.635,.083)
nightemit(signal,'ff0d12',3.6,1.03)
nightemit(glints,'ffeed0',2.06,.545)
# Darken the sky and the generic distant haze at night.
for m in list(bpy.data.materials):
 if m.name.startswith('退远'):
  sn=next((n for n in m.node_tree.nodes if n.type=='EMISSION'),None)
  if sn:nsock(sn.inputs[1],2.09,.042)
 if m.name.startswith('灰绿玻璃'):nsock(sock(m,'Emission Strength'),.151,.071)
if 'bank' in globals():
 for pal0 in palettes:
  for ma0 in pal0:nsock(sock(ma0,'Emission Strength'),.068,.012)
wsky=mixc(world,0,skycol,'4b517c',-126,498)
snode=wsky.node
link(world,wsky,bg.inputs[0])
nsock(snode.inputs[0],0.,.983)
oldbright=bg.inputs[1].links[0].from_socket
bright=mult(world,oldbright,1.,'MULTIPLY',(-221,-533))
link(world,bright,bg.inputs[1]);nsock(bright.node.inputs[1],1.,.177)
switch(key.data,'energy',3.72,.055);switch(fill.data,'energy',1.84,.065)
switch(key.data,'color',(.998,.914,.809),(.57,.653,1.))
switch(fill.data,'color',(1.,.945,.872),(.511,.667,1.))
# Materials are separate from the indoor lights to preserve daylight colours.
with Batch('清颍楼  /  三层轮廓灯带',lamps):
 for s in [-1,1]:
  for idx,(x1,x2,h,y) in enumerate([(6.091,11.62,45.4,7.28),(11.691,15.91,42.866,7.977),(16.054,27.196,39.99,8.969)]):
   if idx==0:x2=12.002
   if idx==1:x2=16.077
   ma0=traces[idx];px=x1*s
   B((x1+x2)*s*.5,y,h,x2-x1+.137,.117,.123,ma0)
   B(px,y,h/2+.235,.121,.117,h-.451,ma0)
   if idx<2:
    z=[42.866,39.99][idx]
    B(x2*s,y,(h+z)/2,.107,.117,h-z,ma0)
    B(x2*s,y+.363,z,.116,.825,.114,ma0)
   else:B(x2*s,y,h/2+.135,.115,.119,h-.274,ma0)
def area(n,p,t,energy,size,tint='ffe1b0',day=0.):
 d=bpy.data.lights.new(n,'AREA');d.shape='DISK';d.size=size;d.color=color(tint)[:3]
 o=bpy.data.objects.new(n,d);lamps.objects.link(o)
 o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
 switch(d,'energy',day,energy)
 o.hide_set(True)
 return o
# under-eave lamps, portal, canopy, stone uplights, corridor troffers and planting
for s in [-1,1]:
 area('校名铜字暖光',(s*4.21,69.015,4.382),(s*3.169,65.933,5.982),39,5.731,'ffd096',48)
 area('门洞筒灯',(s*3.541,63.962,4.513),(s*3.541,63.962,.15),87,1.37,'ffe4bb')
 area('景石投光',(s*3.911,rockY+3.547,.857),(s*1.964,rockY,1.45),63,1.2,'ffe3b7')
 area('石前柔光',(s*1.104,rockY+5.413,4.63),(s*.96,rockY,1.123),46,2.5,'fff3c3')
 area('围墙景观灯',(s*6.89,128.94,5.621),(s*5.801,120.266,1.311),175,4.61,'ffe9c2')
 area('檐下暖光',(s*3.114,120.91,3.793),(s*3.324,122.374,0),61,3.41,'ffdda7')
 area('楼顶校名红光',(s*6.16,7.776,48.324),(s*6.086,5.921,48.),422,6.15,'ff2033')
 area('楼顶灯带反射',(s*8.616,9.35,43.714),(s*8.722,7.08,43.76),172,3.622,'ff791e')
 for y in [77.116,90.04,103.111,118.05]:
  xx=s*(16.983-2.1)
  area('广场庭灯',(xx,y,5.659),(s*12.87,y,.02),162,1.75,'ffe3c1')
 for y in [15.42,35.64]:
  area('中轴散射灯',(5.438*s,y,3.63),(s*1.876,y,.04),91,1.169,'ffdbad')
 for f in [0,1,2,3,4]:
  z=Z0+f*D
  for x in [12.38,23.57,32.457,58.796]:
   if (f+int(x)+s)%4==0:continue
   area('南排走廊  /  顶灯',(s*x,59.351,z+3.294),(s*x,58.2,z+.512),59 if f%2 else 83,1.512,'dfeaff')
  area('主楼  /  廊内反光',(s*3.822,4.036,8.038+f*3.907),(s*3.68,4.262,4.89+f*3.907),12.87,1.43,'ffce94')
 area('台阶引导光',(s*6.47,67.853,2.825),(s*5.09,65.069,.21),27,1.16,'ffecec')
for i in (-1,1):
 area('正门广场漫反射',(i*4.5,92.1,16.794),(0,92.47,.1),862,12.6,'b6c6ff')
 area('高位补光',(i*26,70,30),(i*12,40,16),2066,16.98,'c5daff')
mixgroup=bpy.data.node_groups.new('南门夜色  /  灯带柔光','CompositorNodeTree')
scene.compositing_node_group=mixgroup
mixgroup.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
nd0=mixgroup.nodes.new('CompositorNodeRLayers');nd0.location=(-471,0)
nd1=mixgroup.nodes.new('CompositorNodeGlare');nd1.location=(-106,0)
nd1.inputs['Type'].default_value='Fog Glow'
nd1.inputs['Quality'].default_value='High'
nd1.inputs['Threshold'].default_value=1.17
nd1.inputs['Size'].default_value=.481
nd1.inputs['Saturation'].default_value=1.334
nsock(nd1.inputs['Strength'],0.,1.056)
nd2=mixgroup.nodes.new('NodeGroupOutput');nd2.location=(267,0)
mixgroup.links.new(nd0.outputs['Image'],nd1.inputs[0])
mixgroup.links.new(nd1.outputs['Image'],nd2.inputs[0])
scene.render.use_compositing=True
scene.frame_set(1)


# 24  南门机位和时间轴  ──────────────────────────────────────
# Keep the original teaching district viewpoints with long-axis views added up front.
for mk in list(scene.timeline_markers):scene.timeline_markers.remove(mk)
extra=[
 photo('01 · 南门中轴',(.097,94.274,2.039),(0,65.78,5.344),26.784,.087),
 photo('02 · 门楼金字',(0.,85.631,2.521),(0,66,4.239),25.325,.059),
 photo('03 · 踏實景石',(.14,112.472,2.314),(0,101,2.801),24.941,.106),
 photo('04 · 南广场鸟瞰',(0.,162.651,22.314),(0,81.47,6.173),19.12,.046),
 photo('05 · 南门与九栋',(-126.1,281.6,191.21),(0,29.691,6.),36.6),
 photo('06 · 从外门看门楼',(0,130.73,2.832),(0,72.42,4.27),21.569,.024),
 photo('07 · 走近景石',(-2.566,108.44,2.223),(.135,100.714,1.975),21.686,.104),
 photo('08 · 红幅迎风',(0.,91.96,1.512),(0,65.82,3.98),27.236,.113),
 photo('09 · 穿过门洞',(-.3,68.493,2.023),(0,20,2.313),19.883,.033),
 photo('10 · 教学楼南廊',(-12.963,74.171,4.431),(-30.779,54,9.061),20.479,.031),
 photo('11 · 南区总平面',(0,31.914,256),(0,0,0),50,0,337.9),
 photo('12 · 金字与瓦当',(7.341,79.826,5.12),(2.185,66.016,5.44),25.319,.033)
]
for i,c in enumerate(cameras):
 c.name=c.data.name=('%02d'% (len(extra)+i+1))+c.name[2:]
evening=[
 photo('27 · 薄暮亮灯',(0.,94.822,2.022),(0,65.724,5.344),27.108,.097),
 photo('28 · 南门夜色',(.087,137.478,1.864),(0,63.4,7.564),34.44,.085),
 photo('29 · 晚自习时',(-5.346,87.873,1.608),(0,66.028,5.729),20.64,.092),
 photo('30 · 石畔灯影',(.35,114.385,3.546),(0,100.935,3.946),24.114,.09)]
cameras=extra+cameras+evening
for idx,co in enumerate(cameras):
 mk=scene.timeline_markers.new(co.name,frame=idx+1);mk.camera=co
scene.frame_start=1;scene.frame_end=len(cameras);scene.frame_set(1);scene.camera=cameras[0]


# 25  工程内说明和保存  ──────────────────────────────────────
# The captions are mesh data in this scene. Remove the unused typeface links.
for ft in list(bpy.data.fonts):
 if ft.name!='Bfont' and ft.filepath and ft.filepath!='<builtin>':bpy.data.fonts.remove(ft,do_unlink=True)
for obj in beyond.all_objects:
 if obj.name.startswith('远处林带'):obj.hide_set(True)
scene['版本']='外观模型  01   /   2026.12'
scene['连廊']='五层同高，左右翼各设纵廊，横向接入主楼'
scene['预留位']='主楼四角共四块，暂以平草地表示'
scene['尺寸']='参照照片与手稿估算，单位米，不作施工依据'
scene['使用']='切换时间轴第 1 至 14 帧可选镜头，F12 出图'
doc=bpy.data.texts.new('读我  ·  阜阳三中教学区')
doc.write("""阜阳市第三中学    /    教学区外观模型    01

从时间轴第 1–14 帧切换机位，在相机视图中按 F12 渲染。
这是十四个定点视角，不是连续动画。小键盘 0 进入或离开相机视图。
远处的林带已在工作视图中暂时隐藏，渲染时会正常出现。

"""+'\n'.join(cam.name for cam in cameras)+"""

A 侧和 B 侧分别对应从“百年名校 千年文脉”方向看过去的左翼和右翼。
各侧自近至远依次为长楼、短楼、短楼、长楼，代号用于定位。
八栋教学楼均为五层，以每间教室三组窗为单位。
短楼三间、两处楼梯。长楼向内延伸两间，增加一处楼梯。
中轴主楼按正面照片中的十排窗估算，门洞贯通，保留双面屋顶校名。
四处未定区域没有放置建筑，在 05 集合中独立标记。

04 为整组高考竖幅。关闭集合的视图和渲染开关后可恢复日常外观。
窗、楼梯与树木采用关联副本。单独修改一个时请先将其网格设为独立副本。
标牌和文字均为网格，贴砖、屋面、天空等均在文件内生成。
外部环境用作陪景。尺寸和不可见立面按照片估算，无实测数据。
竖幅部分文字及校名字形为参照照片重排，室内陈设未包含在本文件中。""")
bpy.context.view_layer.update()
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  space=ar.spaces.active;space.camera=cameras[0]
  space.overlay.show_overlays=False;space.region_3d.view_perspective='CAMERA'
  space.region_3d.view_camera_zoom=8;space.clip_end=1400;space.clip_start=.09
  space.region_3d.view_location=V((0,0,9));space.region_3d.view_distance=173.
  space.shading.light='STUDIO';space.shading.color_type='MATERIAL'
  space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
  space.shading.show_specular_highlight=False
scene.frame_set(1);scene.camera=cameras[0]
if south:
 scene['版本']='南门扩建  02   /   2026.12'
 scene['使用']='1–12 南门，13–26 教学区，27–30 夜景。切换帧后按 F12 渲染。'
 ren.filepath='//三中南门预览/'
 notice=doc.as_string().replace('教学区外观模型    01','南门与教学区    02').replace('1–14','1–30').replace('这是十四个定点视角，不是连续动画。','这里列出三十个定点视角。')
 doc.clear();doc.write(notice+"""

南门扩建
01–12 为门前广场与中轴，13–26 为九栋教学区，27–30 为夜景。
第 7 和 8 帧展示照片里的分体屋顶字，第 8 帧另有门楼横幅。
夜景的灯光、文字和天空随时间轴切换。使用渲染视图或 F12 查看。
第 9 组收纳门楼、广场、踏實石、配楼与外门，第 10 组为灯光。
由外门向教学区走，模型坐标 Y 减小。两侧配楼独立于最初的九栋。
左门联暂借教室标语，部分匾额、楼顶字和宣传栏为示意。
右门联按可见笔画和学校公开办学理念补齐。
光照为建模演示，庭院采用有叶季节。屋顶高度和门间距为照片估算。
""")
 for ar in bpy.context.screen.areas:
  if ar.type=='VIEW_3D': ar.spaces.active.camera=cameras[0]
bpy.context.preferences.filepaths.save_version=0

scene['许可']='antonic841 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/'
ren.filepath='//renders/'
assert not list(bpy.utils.blend_paths()), "生成结果应无外部依赖"
assert len(scene.timeline_markers)==30
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log(f'完成 {target.name} · {len(scene.objects)} 个对象')
