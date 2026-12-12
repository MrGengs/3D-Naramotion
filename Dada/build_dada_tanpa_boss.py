# Casing dada: buang 4 tiang/lubang sekrup di bagian atas (sudut) agar rangkaian mudah masuk.
import trimesh, numpy as np, os, time
HERE=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(HERE,'Casing_Tinggi_plus_Holder_Dada.stl')
t0=time.time(); res=trimesh.load(F)
BOSS=[(-38.2,18.4),(-8.2,18.4),(-38.2,-30.4),(-8.2,-30.4)]
cav=trimesh.creation.box(bounds=[[-40.5,-32.3,17.0],[-6.52,20.38,23.0]])
for bx,by in BOSS:
    cyl=trimesh.creation.cylinder(radius=3.1,height=6.0,sections=64); cyl.apply_translation((bx,by,20.2))
    cyl=trimesh.boolean.intersection([cyl,cav],engine='manifold')
    res=trimesh.boolean.difference([res,cyl],engine='manifold')
res.export(F); print(res.bounds.tolist(),res.is_watertight,time.time()-t0)
