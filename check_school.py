# SPDX-License-Identifier: MIT
# Copyright (c) 2026 antonic841
"""在 Blender 后台检查 build_school.py 生成的教学区。"""
# Geometry audit in a fresh Blender process, excluding landscaping and context.
import bpy,os,sys,math,time
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
collections=list(s.collection.children)
master,wings,bridges,flags,sites,land=collections[:6]
assert len(wings.children)==8
print('loaded',bpy.data.filepath,'objects',len(s.objects),'cameras',len(s.timeline_markers),'frames',s.frame_end,flush=True)
print('external files',list(bpy.utils.blend_paths()),flush=True)
assert len([i for i in bpy.data.images if i.source=='FILE' and not i.packed_file])==0
for f in range(1,s.frame_end+1):
 s.frame_set(f)
 assert s.camera and s.camera.name.startswith('%02d'%f)
num=0;groups=0;mf=0
for c in wings.children:
 n=c['每层教室数'];g=c['楼梯数']
 assert c['层数']==5
 for f in range(1,6):
  for tag,expected in [('双跑楼梯',g),('教室外壳',n)]:
   entries=[o for o in c.all_objects if o.get('类型')==tag and o.get('层')==f]
   assert len(entries)==expected
   if tag=='双跑楼梯':
    groups+=int(f==1)*expected
    assert all( (len(o.data.vertices)>1100 if f<5 else len(o.data.vertices)>150)for o in entries)
   else:num+=expected
print('structures',len(wings.children),num,groups,'bridges',sum('跨度(m)' in o for o in bridges.all_objects),'banners',len(flags.all_objects),'reserve',len(sites.children[3].objects),flush=True)
assert num==160 and groups==20 and len(flags.all_objects)==56
assert sum('跨度(m)' in o for o in bridges.all_objects)==14 and len(sites.children[3].objects)==4
assert not any(abs(abs(o.location.x)-21.5)<5.5 and abs(abs(o.location.y)-21)<5.5 for o in land.all_objects)
x0=36.13
def BVH():
 verts=[];faces=[]
 for o in list(wings.all_objects)+list(bridges.all_objects)+list(master.all_objects):
  if o.type!='MESH' or o.get('类型')=='教室外壳':continue
  T=o.matrix_world
  bb=[T@V(v)for v in o.bound_box]
  if max(p.x for p in bb)<-37.4 or min(p.x for p in bb)>37.4:continue
  if max(p.z for p in bb)<-.1 or min(p.z for p in bb)>20:continue
  j=len(verts);coords=[T@v.co for v in o.data.vertices]
  verts.extend(coords)
  for p in o.data.polygons:
   pts=[coords[i]for i in p.vertices]
   if all(abs(v.y)>2 and abs(abs(v.x)-x0)>2 for v in pts) and all((v.x>0)==(pts[0].x>0) and (v.y>0)==(pts[0].y>0) and(abs(v.x)>x0)==(abs(pts[0].x)>x0)for v in pts):continue
   faces.append(tuple(j+i for i in p.vertices))
 print('BVH',len(verts),len(faces),flush=True)
 return BVHTree.FromPolygons(verts,faces)
tree=BVH()
total=0;gaps=[];walls=[]
def check(p,q):
 global total
 v=(q-p);L=v.length;v.normalize()
 for h in [.37,1.012,1.593,2.17]:
  start=p+V((0,0,h))
  hit=tree.ray_cast(start,v,L)[0]
  if hit is not None:walls.append((tuple(p),tuple(hit)))
 n=math.ceil(L/.115)
 for k in range(n+1):
  u=p.lerp(q,k/n);total+=1
  hit=tree.ray_cast(u+V((0,0,2.23)),V((0,0,-1)),2.35)[0]
  if hit==None or abs(hit.z-u.z)>.088:gaps.append((tuple(round(q,3)for q in u),round(hit.z-u.z,3) if hit else None))
for sign in (-1,1):
 for f in range(5):
  z=.24+3.9*f
  for offset in [-.951,0,.951]:
   xx=x0*sign+offset
   check(V((xx,-59.91,z)),V((xx,59.91,z)))
   check(V((27.556*sign,offset,z)),V((x0*sign,offset,z)))
print('Surface test points',total,'gaps',len(gaps),gaps[:5],'obstructions',len(walls),walls[:3],flush=True)
if gaps or walls:
 print('other problems',gaps[-6:]);sys.exit(2)
print('OK',flush=True)
