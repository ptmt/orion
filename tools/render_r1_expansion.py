"""Render one reversible eight-blade trial on the R1 hull."""
import math,sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
from check_r1_expansion import hot_name, profiles, rz

s=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(parents=True,exist_ok=True)
for o in s.objects:
    if hot_name(o.name):
        o.hide_render=True
        o.hide_set(True)
col=bpy.data.collections.new('Area trial / eight blades / not selected')
s.collection.children.link(col)

def add(name,v,f,mat):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
    o=bpy.data.objects.new(name,m);col.objects.link(o);o.data.materials.append(mat)
    return o

mats=[bpy.data.materials[n] for n in ('SiC look / dark ribbed panel','SiC look / alternate panel',
        'Heat loop / insulated header appearance','Dark hot-end ceramic look')]
# Render the same L/r envelope as the analyzed candidate, with superficial tile colors.
for name,v,f in profiles(8,35,2.0,.2):
    if not name.startswith('plate'):
        add(name,v,f,mats[2 if 'header' in name else 3])
for j in range(8):
    a=math.radians(35+45*j)
    for k in range(16):
        lo=26.2+25*k/16+(.009 if k else 0)
        hi=26.2+25*(k+1)/16-(.009 if k<15 else 0)
        w=lambda x:3.70-.45*(x-26.2)/25
        v=[rz(x,r,a,z) for z in (-.023,.023) for x,r in ((lo,2.),(hi,2.),(hi,w(hi)),(lo,w(lo)))]
        add(f'blade {j+1} tile {k+1}',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mats[(k+j)%2])
n=144
v=[rz(x,r,k*math.tau/n) for x,r in ((-.10,4.10),(-.10,4.30),(.10,4.30),(.10,4.10)) for k in range(n)]
f=[(j*n+k,j*n+(k+1)%n,((j+1)%4)*n+(k+1)%n,((j+1)%4)*n+k) for j in range(4) for k in range(n)]
add('Rim reservation / not a shield design',v,f,mats[2])
s.timeline_markers.clear()
cam=bpy.data.objects['R1 / aft quarter']
cam.location=(85,-53,36)
cam.rotation_euler=(Vector((28,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=62
s.camera=cam
s.render.resolution_x,s.render.resolution_y=2240,1020
s.render.resolution_percentage=100
s.cycles.samples=48
s.cycles.adaptive_threshold=.03
s.render.filepath=str(out/'Orion-R1-Area-Trial.png')
bpy.ops.render.render(write_still=True)
