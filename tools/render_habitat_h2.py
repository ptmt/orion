"""Orion H2 interior. Run with Blender in background, -- <repository root>."""
from pathlib import Path
import math
from math import sin, cos, pi, sqrt
import sys
import json
import bpy
import bmesh
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--')+1:]
root = Path(args[0]).resolve()
rooms = '--rooms' in args
deep = rooms or '--20cm' in args
out = root / 'docs/evidence/habitat-h2'
models = root / 'models/habitat-h2'
if deep:
    out = out / '20cm'
if rooms:
    sys.path.insert(0,str(Path(__file__).parent))
    import deck_details
    out = root / 'docs/evidence/deck-briefs'
    models = root / 'models/deck-briefs'
for path in [out, models]:
    path.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.render.engine = 'CYCLES'
sc.cycles.samples = 12
sc.cycles.max_bounces = 3
sc.cycles.use_denoising = True
sc.render.resolution_percentage = 100
sc.world = bpy.data.worlds.new('Studio')
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.012,.024,.044,1)
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
# Local right, back and up correspond to -Y, +Z and -X on the spacecraft.
basis = Matrix(((0,0,-1),(-1,0,0),(0,1,0)))
decks = ['Flight & communications','Private quarters','Galley & mess',
         'Medical shelter','Exercise & hygiene','Life support & repair']
groups = {}
hidden = []
mesh_cache = {}
eyes = []
signs = []
section_lights = []
for i,n in enumerate(decks):
    col = bpy.data.collections.new(f'D{i+1}   {n}')
    sc.collection.children.link(col)
    groups[i] = col

def mat(name, color, rough=.42, metal=0, emit=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    m.diffuse_color = (*color,1)
    for k,v in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal),
                ('Emission Color',(*color,1)),('Emission Strength',emit)]:
        b.inputs[k].default_value = v
    return m

pearl = mat('Porcelain',(.71,.74,.72))
mist = mat('Stone',(.39,.48,.52))
iron = mat('Deck',(.12,.165,.20),.71)
ink = mat('Carbon',(.018,.035,.053),.6)
alloy = mat('Brushed alloy',(.35,.46,.54),.34,.66)
rust = mat('Marigold',(.98,.27,.035))
red = mat('Vermilion',(.76,.035,.012))
sea = mat('Spruce',(.012,.19,.23),.68)
cloth = mat('Sand textile',(.69,.53,.32),.86)
birch = mat('Bamboo laminate',(.59,.325,.135),.51)
ice = mat('Water jacket',(.049,.30,.42))
light = mat('Diffuser',(1,.82,.59),emit=3)
lcd = mat('Telemetry',(.12,.85,1),emit=1.6)
white = mat('Lettering',(.94,.97,.99),emit=.34)
sign_white = mat('Legend',(.66,.8,.93),emit=1.5)
sign_gold = mat('Index',(1,.35,.05),emit=1.25)
font = bpy.data.fonts.get('Bfont Regular')
def pos(x,y,h):
    return Vector((floor-h,-x,y))

def obj(n,data,p,rotation=None,cut=False):
    o = bpy.data.objects.new(n,data)
    col.objects.link(o)
    o.location = pos(*p)
    o.rotation_euler = (basis @ (rotation or Matrix.Identity(3))).to_euler()
    if cut or p[1] < -.85:
        hidden.append(o)
    return o

def box(n,x,y,h,w,d,z,m,b=.015,a=0,cut=False):
    key = (w,d,z,m,b)
    if key not in mesh_cache:
        data = bpy.data.meshes.new(n)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm,size=1)
        bmesh.ops.scale(bm,vec=(w,d,z),verts=bm.verts)
        if b:
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(b,.42*min(w,d,z)),segments=3,
                             affect='EDGES',profile=.5)
        bm.to_mesh(data)
        bm.free()
        data.materials.append(m)
        mesh_cache[key] = data
    return obj(n,mesh_cache[key],(x,y,h),Matrix.Rotation(a,3,'Z'),cut)

def bar(n,p,q,r,m,cut=False):
    v = Vector(q)-Vector(p)
    key = (r,round(v.length,6),m)
    if key not in mesh_cache:
        data = bpy.data.meshes.new(n)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=r,radius2=r,depth=v.length)
        bm.to_mesh(data)
        bm.free()
        data.materials.append(m)
        mesh_cache[key] = data
    return obj(n,mesh_cache[key],(Vector(p)+Vector(q))/2,v.to_track_quat('Z','Y').to_matrix(),cut)

def text(s,x,y,h,size,m=white,cut=False):
    c = bpy.data.curves.new('Type','FONT')
    if font: c.font=font
    c.size = size
    c.body = s
    c.align_x = 'CENTER'
    c.align_y = 'CENTER'
    c.materials.append(m)
    return obj(s,c,(x,y,h),Matrix.Rotation(pi/2,3,'X'),cut)

def area(p,t,w,power,color):
    d = bpy.data.lights.new('Softbox','AREA')
    d.energy = power
    d.color = color
    d.shape = 'DISK'
    d.size = w
    return obj('Wash',d,p,(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix())

def slab(h,depth,opening):
    # Tile the exact trunk boundaries into chord strips. Spine passes through
    # a square service clearance. The forward slice is removable for section.
    ys = [-5.78,-.85,-.8,-.75,.75,.8,5.78]
    for lo,hi in zip(ys,ys[1:]):
        runs = [(-6,6)]
        if lo>=-.8 and hi<=.8:
            runs = [(-6,-.8),(.8,6)]
        if opening and lo==-.75:
            runs = [(-6,-2.82),(-1.58,-.8),(.8,1.58),(2.82,6)]
        for x0,x1 in runs:
            steps = 42
            vertices = []
            faces = []
            for j in range(steps+1):
                y=lo+(hi-lo)*(.5-.5*cos(pi*j/steps))
                r=sqrt(max(0,5.78**2-y*y))
                l,u=max(x0,-r),min(x1,r)
                vertices.extend([(l,y,h),(u,y,h),(u,y,h-depth),(l,y,h-depth)])
                if j:
                    for k in range(4):
                        t=4*j+k
                        u=4*j+(k+1)%4
                        faces.append((t-4,t,u,u-4))
            faces.extend([(3,2,1,0),tuple(range(len(vertices)-4,len(vertices)))])
            data=bpy.data.meshes.new('Deck')
            data.from_pydata(vertices,[],faces)
            data.materials.append(iron)
            obj('Transverse slab',data,(0,0,0),cut=hi<=-.85)

def architecture(i):
    slab(0,.2,i<5)
    if i==0: slab(3,.2,False)
    bar('Spine',(0,0,-.2),(0,0,2.8),.78,alloy)
    for z in [.08,.22,1.42,2.58,2.72]:
        bar('Collar',(0,0,z-.045),(0,0,z+.045),.796,ink if z!=1.42 else rust)
    text('0'+str(i+1),0,-.788,1.79,.38)
    for j in range(48):
        a=j*pi/24
        x,y=5.63*sin(a),5.63*cos(a)
        box('Acoustic liner',x,y,1.4,.726,.098,2.77,pearl,.022,-a)
        for h in [.23,2.57]:
            box('Service seam',x*.988,y*.988,h,.726,.04,.075,ink,.006,-a)
            if j%3==0: box('Light strip',x*.982,y*.982,h,.57,.03,.046,light,.004,-a)
    for s in [-1,1]:
        t=2.2*s
        for x in [t-.62,t+.62]:
            for y in [-.75,.75]:
                bar('Trunk post',(x,y,0),(x,y,2.8),.042,alloy)
            for h in [.24,1,1.8,2.56]:
                bar('Handrail',(x,-.75,h),(x,.75,h),.028,rust)
        for x in [t-.29,t+.29]:
            bar('Ladder upright',(x,-.68,0),(x,-.68,2.8),.025,rust,True)
        for j in range(10):
            bar('Rung',(t-.29,-.68,.14+.28*j),(t+.29,-.68,.14+.28*j),.023,alloy,True)
        if i<5:
            for h in [.19,.61,.99]:
                bar('Gate proxy',(t-.62,.75,h),(t+.62,.75,h),.021,rust,True)
        for h in [.012,2.788]:
            for y in [-1.22,1.02]:
                box('Restraint track',s*2.35,y,h,4.35,.055,.021,alloy,.004)
            for j in range(5 if i!=3 else 0):
                box('Floor cassette',s*(.47+.93*j),2.02,h,.918,1.77,.018,mist,.005)
        for y in [-2.7,2.7]:
            if i==3 and y>0: continue
            box('Light cove',s*1.65,y,2.758,2.86,.24,.078,ink)
            box('Diffuser',s*1.65,y,2.715,2.7,.175,.02,light)
            area((s*1.65,y,2.65),(s*1.65,y,.3),2.3,78,(1,.85,.67))
        area((s*3.95,.1,2.51),(s*3.45,0,.25),1.9,68,(.68,.86,1))

def screen(x,y,z,w,h,tag):
    box('Display',x,y,z,w,.07,h,ink,.035)
    text(tag,x,y-.038,z+h*.32,h*.135,lcd)
    for j in range(14):
        h1=(.08+.22*(.5+.5*sin(j*2.41+x)))*h
        box('Channel',x+w*(j-6.5)/17,y-.04,z-h*.27+h1/2,w/27,.008,h1,
            rust if j in [3,6] else lcd,.001)
    for j in [-1,1]:
        box('Line',x,y-.041,z+j*.40*h,w*.83,.008,.009,lcd,.001)

def locker(x,y,w,n=4,m=pearl):
    box('Locker shell',x,y,1.4,w,.56,2.56,ink)
    for j in range(n):
        z=.14+2.52*(j+.5)/n
        box('Drawer',x,y-.29,z,w-.027,.078,2.52/n-.03,m,.024)
        box('Recess',x,y-.333,z+.73/n,.24,.014,.053,ink,.006)
        box('Latch',x,y-.346,z+.73/n,.16,.022,.021,alloy,.003)
        box('Inventory tab',x-w*.31,y-.336,z,.08,.008,.03,rust,.002)

def chair(x,y,sign,m=sea):
    bar('Seat pedestal',(x,y,0),(x,y,.42),.095,alloy)
    box('Seat pan',x,y,.46,.62,.56,.14,m,.06)
    box('Seat back',x,y-sign*.27,.84,.59,.12,.76,m,.055)
    box('Head pad',x,y-sign*.27,1.24,.42,.14,.21,m,.056)
    for dx in [-.20,.20]:
        box('Restraint',x+dx,y-sign*.20,.87,.045,.02,.69,ink,.008)
        box('Anchor',x+dx,y-sign*.18,.59,.062,.025,.07,rust,.006)

def flight():
    for x in (-1.9,0,1.9):
        box('Console',x,3.8,.93,1.77,.68,.94,mist,.06)
        box('Fascia',x,3.45,1.19,1.67,.14,.42,ink)
        for j in range(9):
            box('Switch',x+(j-4)*.154,3.36,1.26,.084,.056,.046,lcd if j%3 else rust)
        box('Console bridge',x,3.96,1.52,1.42,.09,.63,alloy)
        box('Input shelf',x,3.31,1.06,1.57,.32,.067,ink)
        for k in range(3):
            for j in range(15):
                box('Key',x+(j-7)*.077,3.29+.066*(k-1),1.106,.054,.047,.022,mist)
        screen(x,3.92,1.92,1.74,.94,['NAV','ORION','LINK'][round(x/1.9)+1])
        chair(x,2.83,1)
        for dx in [-.381,.381]:
            bar('Joystick grip',(x+dx,3.22,1.10),(x+dx,3.14,1.30),.033,alloy)
            bar('Joystick cap',(x+dx,3.14,1.30),(x+dx,3.13,1.34),.043,rust)
    for x in (-3.82,3.82):
        locker(x,2.32,1,6)
    for x in [-2.6,-1.5,1.5,2.6]:
        locker(x,-3.22,.93,5,mist)
    box('Flight data vault',0,-4,1.4,1.84,.72,2.57,sea)

def bunks():
    for y in [1,-1]:
        for s in [-1,1]:
            x=1.80*s
            for edge in ([0,3.48] if s>0 else [-3.48]):
                box('Cabin partition',edge,2.71*y,1.4,.09,2.97,2.8,mist)
            box('Sliding screen',s*1.05,1.28*y,1.4,1.98,.09,2.8,sea,cut=True)
            box('Sleep platform',x,3.57*y,.38,2.23,.99,.67,birch,.049)
            box('Quilt',x,3.57*y,.81,2.16,.94,.25,pearl,.095)
            box('Pillow',x+s*.79,3.57*y,.97,.48,.83,.15,cloth,.069)
            for k in [-.35,.35]:
                box('Sleep belt',x+k,3.57*y,.948,.075,.94,.032,sea)
            box('Cabin back',x,4.12*y,1.45,2.7,.09,2.56,birch)
            for k in range(15):
                box('Acoustic groove',x+(k-7)*.17,4.066*y,2.29,.033,.019,.49,cloth,.008)
            box('Reading light',x,4.05*y,1.79,1.22,.04,.068,light)
            box('Desk',x-s*.98,2.31*y,.82,.88,.86,.06,birch)
            if y>0:
                area((x,1.71,2.27),(x,3.44,1),1.2,38,(1,.82,.59))
                bar('Monitor arm',(x-s*.98,2.75,.85),(x-s*.98,2.75,1.35),.029,alloy)
                box('Keyboard',x-s*.98,2.36,.865,.66,.23,.031,ink)
                for j in range(4):
                    for k in range(12):
                        box('Key',x-s*.98+.05*(k-5.5),2.36+.05*(j-1.5),.887,.042,.042,.015,mist,.003)
                for j in [-1,0,1]:
                    box('Footlocker',x+j*.71,3.062,.37,.681,.055,.49,cloth,.035)
                    box('Pull',x+j*.71,3.021,.46,.18,.033,.036,ink)
                screen(x-s*.98,2.72,1.32,.81,.51,'PERSONAL')
                locker(x+s*1.25,2.93,.61,3)

def mess():
    for s in [-1,1]:
        for z in [.42,2.25]:
            box('Cabinet',s*1.61,4.27,z,1.67,.61,.8,pearl,.057)
            for k in [-1,1]:
                box('Door',s*1.61+.41*k,3.951,z,.792,.054,.76,mist)
                box('Grip',s*1.61+.41*k,3.91,z,.23,.04,.034,ink)
        box('Worktop',s*1.61,4.2,.89,1.81,.81,.085,birch)
        box('Splash',s*1.61,4.56,1.4,1.75,.09,.96,sea)
        box('Task strip',s*1.61,4.02,1.82,1.55,.09,.03,light)
        locker(s*3.13,3.28,.78,5)
        for t in [-1,1]:
            x,y=t*.75,2.5+s*.84
            chair(x,y,-s,sea if t>0 else cloth)
            box('Tray',x,2.5+s*.27,.818,.60,.37,.025,iron)
            bar('Bowl',(x,2.5+s*.27,.83),(x,2.5+s*.27,.90),.113,pearl)
            bar('Cup',(x+.22,2.5+s*.27,.83),(x+.22,2.5+s*.27,.96),.046,rust)
        bar('Table leg',(s*.88,2.5,.04),(s*.88,2.5,.75),.081,alloy)
        for j in range(6):
            x=s*(1+j*.21)
            bar('Canister',(x,4.2,.94),(x,4.2,1.14+.09*(j%3)),.085,pearl if j%2 else rust)
        locker(s*2.7,-3.22,1,6)
    for s in [-1,1]:
        for j in range(4):
            box('Storage ID',s*(1.12+.32*j),4.49,1.55,.18,.04,.16,pearl)
        for j in range(6):
            x=s*(1+j*.21)
            bar('Canister lid',(x,4.2,1.14+.09*(j%3)),(x,4.2,1.18+.09*(j%3)),.088,ink)
        for t in [-1,1]:
            x=t*.75
            bar('Meal',(x,2.5+s*.27,.90),(x,2.5+s*.27,.906),.096,birch)
            bar('Drink',(x+.22,2.5+s*.27,.96),(x+.22,2.5+s*.27,.964),.040,ink)
    box('Mess table',0,2.5,.76,2.47,1.16,.093,birch,.044)
    screen(0,4.36,1.83,1.32,.82,'03   /   MESS')
    box('Service tower',0,4.79,1.38,1.45,.78,2.64,ink)
    box('Sofa',0,-3.82,.41,3.89,.97,.56,sea,.12)
    box('Back',0,-4.24,.96,3.89,.2,1.15,cloth,.08)

def shelter():
    # Keep the outside, door locations and cot lengths fixed for both liners.
    t = .2 if deep else .1
    delta = t - .1
    for h in [t/2,2.8-t/2]:
        box('Jacket cap',0,2.5,h,6.4,2.7,t,ice,.005)
    for s in [-1,1]:
        box('Jacket end',s*(3.2-t/2),2.5,1.4,t,2.7,2.8-2*t,ice,.005)
        box('Return',s*(2.875-delta/2),1.15+t/2,1.4,.45-delta,t,2.8-2*t,ice,.004,cut=True)
        for h in [.25+delta/2,2.55-delta/2]:
            box('Jamb',s*2.2,1.15+t/2,h,.9,t,.30-delta,ice,.005,cut=True)
        box('Closed plug',s*2.2,1.15+t/2,1.4,.9,t,2,ice,.004,cut=True)
        for h in [.47,1.63]:
            box('Shelter cot',s*(1.94-delta),3.18,h,2.18,.92,.19,alloy,.049)
            box('Pad',s*(1.94-delta),3.18,h+.16,2.12,.88,.17,pearl,.077)
            box('Pillow',s*(2.69-delta),3.18,h+.29,.48,.77,.13,cloth,.057)
            for dx in [-.5,.41]:
                box('Webbing',s*(1.94-delta)+dx,3.18,h+.26,.068,.88,.03,red)
            bar('Cot rail',(s*1.05,2.72,h+.34),(s*(2.65-delta),2.72,h+.34),.023,alloy)
            box('Reading bar',s*(1.94-delta),3.676-delta,h+.82,1.78,.047,.05,light)
        for x in [s*.85,s*(3.02-delta)]:
            bar('Berth post',(x,2.74,t),(x,2.74,2.8-t),.033,alloy)
        for h in [.35,2.4]:
            bar('Aid rail',(s*.21,1.33+delta,h),(s*1.55,1.33+delta,h),.024,rust,True)
        locker(s*4.09,2.05,.94,6)
        locker(s*3.13,-2.61,1.02,4)
        area((s*1.45,2.13,2.54-delta),(s*1.45,3,.78),1.6,69,(.72,.89,1))
        box('Medical light',s*1.48,2.04,2.64-delta,2.28,.29,.085,light)
    for s in [-1,1]:
        bar('Plug handle',(s*2.50,1.29+delta,1.09),(s*2.50,1.29+delta,1.78),.028,alloy,True)
        box('Plug centre',s*2.2,1.26+delta,1.4,.78,.02,1.9,mist,.01,cut=True)
        for h in [.6,2.2]:
            box('Plug catch',s*2.2,1.284+delta,h,.34,.04,.055,rust,cut=True)
        box('End panel',s*(3.06-delta),2.04,1.44,.065,1.33,2.31,pearl,.024)
        for j in range(7):
            box('Vent',s*(3.02-delta),1.98,.54+j*.035,.024,.81,.018,ink,.005)
        for z in [.54,1.7]:
            box('Medical kit',s*2.53,3.64-delta,z+.48,.43,.15,.28,red)
            for w,h in [(.15,.047),(.047,.15)]:
                box('Aid mark',s*2.53,3.56-delta,z+.48,w,.01,h,white,.002)
    box('Jacket wall',0,1.15+t/2,1.4,3.50,t,2.8-2*t,ice,.005,cut=True)
    box('Jacket wall',0,3.85-t/2,1.4,6.4-2*t,t,2.8-2*t,ice,.005)
    before = set(col.objects)
    locker(0,3.37-delta,1.32,6)
    if deep:
        for part in set(col.objects)-before:
            part.scale.z *= .90
            part.location.x = floor-1.4 + (part.location.x-floor+1.4)*.90
    screen(0,2.98-delta,1.47,1.29,.74,'04    /    MEDICAL')
    box('Patch',0,2.99-delta,2.15,.42,.04,.42,red)
    for w,h in [(.29,.084),(.084,.29)]:
        box('Aid',0,2.959-delta,2.15,w,.018,h,white,.004)
    box('Care bench',0,-3.65,.73,2.32,1,.26,pearl)
    box('Pedestal',0,-3.65,.31,.74,.72,.62,alloy)

def exercise():
    for s in [-1,1]:
        box('Wet cell',s*3.74,2.09,1.4,1.33,1.87,2.79,mist,.12)
        box('Door',s*3.74,1.14,1.4,1.14,.074,2.33,sea,.032)
        box('Grip',s*3.74+.37,1.08,1.4,.04,.047,.63,rust)
        box('Run deck',s*1.49,2.82,.14,1.07,2.47,.26,alloy,.064)
        box('Belt',s*1.49,2.82,.27,.87,2.32,.046,ink)
        for k in [-1,1]:
            x=s*1.49+k*.5
            bar('Brace',(x,3.67,.2),(x,3.67,2.75),.054,alloy)
            bar('Grip',(x,2.78,1.26),(x,3.67,1.26),.035,rust)
            bar('Tether',(x,2.8,.33),(s*1.49+k*.25,2.8,1.29),.014,ink)
        screen(s*1.49,3.6,1.74,1.02,.52,'TRAIN')
        locker(s*2.35,-3.42,1.39)
    locker(0,4.42,1.19,7)

def repair():
    for s in [-1,1]:
        for x in [1.01,1.7,2.39]:
            x*=s
            bar('Process column',(x,3.37,.19),(x,3.37,2.57),.309,alloy)
            for h in [.24,.49,1.78,2.29,2.51]:
                bar('Band',(x,3.37,h),(x,3.37,h+.075),.324,sea if h<1.6 else rust)
            bar('Line',(x,2.98,.12),(x,2.98,2.72),.04,ice)
        locker(s*3.69,2.44,1,6)
        for j in range(4):
            locker(s*(.55+j*.98),-2.67,.93,6,mist)
    box('Workbench',0,1.96,.97,2.62,.92,.12,birch)
    for x in [-1,1]:
        box('Bench pedestal',x,1.96,.45,.42,.79,.91,iron)
    screen(0,3.29,1.71,1.18,.82,'ECLSS')
    locker(0,3.72,1.24,4)

for i,fn in enumerate([flight,bunks,mess,shelter,exercise,repair]):
    col = groups[i]
    floor = 23.3 + i*3
    architecture(i)
    fn()
    if rooms and i in (1,2,3):
        col = bpy.data.collections.new(f'D{i+1}   Detail pass')
        groups[i].children.link(col)
        deck_details.furnish(i+1, sys.modules[__name__])
    section_lights.append(area((0,-4,1.89),(0,1,1),5,240,(.74,.88,1)))
    legend = ['FLIGHT','QUARTERS','MESS','MEDICAL','EXERCISE','SYSTEMS'][i]
    signs.extend([text('0'+str(i+1),7.05,-1,1.7,.67,sign_gold),
                  text(legend,7.05,-1,1,.31,sign_white)])

def camera(n,p,t,lens,ortho=0):
    data=bpy.data.cameras.new(n)
    data.lens=lens
    data.clip_start=.025
    cam=bpy.data.objects.new(n,data)
    sc.collection.objects.link(cam)
    cam.location=p
    look=(t-p).normalized()
    right=look.cross(Vector((-1,0,0))).normalized()
    cam.rotation_euler=Matrix((right,right.cross(look),-look)).transposed().to_euler()
    if ortho:
        data.type='ORTHO'
        data.ortho_scale=ortho
    return cam

section=camera('Section',Vector((25,-5,-49)),Vector((29.5,-1,0)),48,21.2)
floor=23.3
pilot=camera('Flight',pos(-2.87,1.02,1.62),pos(.16,3.54,1.29),20)
floor=26.3
cabin=camera('Cabin',pos(2.34,1.41,1.60),pos(1.48,3.3,1.08),18)
floor=29.3
if rooms:
    galley=camera('Mess',pos(-2.95,1.04,1.60),pos(-.21,3.16,1.13),19)
else:
    galley=camera('Mess',pos(-2.87,.96,1.56),pos(.24,2.95,1.17),19)
floor=32.3
med=camera('Shelter',pos(-2.89,1.49,1.58),pos(.02,3.12,1.37),18)
for o in signs+section_lights:
    o.hide_render=True
    o.hide_set(True)
sc.camera=galley
sc.render.resolution_x=1440
sc.render.resolution_y=900
sc.render.image_settings.file_format='PNG'
bpy.context.preferences.filepaths.save_version=0
filename = 'Orion-H2-20cm.blend' if deep else 'Orion-H2.blend'
if rooms:
    filename = 'Orion-D2-D4.blend'
    sc.cycles.samples = 16
    floor = 32.3
    station=camera('Medical watch',pos(.15,1.44,1.61),pos(0,2.89,1.37),23)
    floor = 29.3
    service=camera('Meal service',pos(-2.51,2.18,1.52),pos(-1.36,4.14,1.25),29)
bpy.ops.wm.save_as_mainfile(filepath=str(models/filename),compress=True)
views = [(section,'section',1280,1600),(galley,'mess',1440,900),
         (med,'shelter',1440,900),(pilot,'flight',1440,900),(cabin,'cabin',1440,900)]
if rooms:
    views = [(cam,name,1600,1000) for cam,name in [
        (cabin,'cabin'),(galley,'mess'),(service,'service'),
        (med,'shelter'),(station,'station')]]
elif deep:
    views = [views[2]]
for cam,name,w,h in views:
    if 'quick' in args:
        sc.render.resolution_percentage=42
        sc.cycles.samples=3
    sc.camera=cam
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    for o in hidden:
        o.hide_render=(cam==section)
    for o in signs+section_lights:
        o.hide_render=(cam!=section)
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)

# Check the actual transverse slabs (not loose furnishings) along ship X.
from mathutils.bvhtree import BVHTree
surfaces = []
for i in groups:
    slabs = [o for o in groups[i].objects if o.name.startswith('Transverse slab')]
    trees = [BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices],
                                   [tuple(p.vertices) for p in o.data.polygons]) for o in slabs]
    def hit(y):
        return min((t.ray_cast(Vector((22+3*i,y,0)),Vector((1,0,0)),2)[0].x
                    for t in trees if t.ray_cast(Vector((22+3*i,y,0)),Vector((1,0,0)),2)[0]),default=None)
    walk = hit(3.4)
    openings = [hit(y) for y in (-2.2,2.2)]
    assert abs(walk-(23.3+3*i)) < 1e-4
    assert all((v is None)==(i<5) for v in openings)
    surfaces.append(dict(deck=i+1,name=decks[i],floor_x_m=round(walk,4),
                         trunk_centres_open=[v is None for v in openings]))
result = dict(water_depth_m=.2 if deep else .1, decks=surfaces, departure_down='+X', braking_down='-X',
              coast_down=None,trunk_y_m=[-2.2,2.2],trunk_width_depth_m=[1.24,1.50],
              shelter_bounds_m=[[29.5,32.3],[-3.2,3.2],[1.15,3.85]],
              plug_centres_y_m=[-2.2,2.2],plug_x_m=[29.9,31.9],
              scope='Slab centre rays only. No path, fit, pressure or dose verification.')
(out/'layout.json').write_text(json.dumps(result,indent=2)+'\n')
