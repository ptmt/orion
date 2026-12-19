"""Tour-only refit for the H2 detail set. Coordinates are local to each deck."""
from math import pi
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

basis = Matrix(((0,0,-1),(-1,0,0),(0,1,0)))


def panorama(orbit):
    """Packed, procedural display artwork. Pixel rows start at the bottom."""
    w, h = 2048, 640
    rng = np.random.default_rng(42)
    x, y = np.meshgrid(np.linspace(0,1,w), np.linspace(0,1,h))

    def noise(n):
        return np.interp(x[0], np.linspace(0,1,n), rng.normal(size=n))

    def mix(a,b,t):
        return a + (np.array(b)-a)*np.clip(t,0,1)[...,None]

    if orbit:
        d = y - .49 + .65*(x-.35)**2
        rgb = mix([.003,.009,.027],[.045,.22,.52],np.exp(-abs(d)*14))
        rgb[rng.random(d.shape) < .00065] = .8
        clouds = sum(np.sin(x*n*2.4 + y*n + 2*np.sin(y*n*.8+x*n*1.3)+noise(n//3)) / n**.32
                     for n in (13,24,53,95,160,358,750))
        ocean = mix([.01,.087,.23],[.66,.86,1], clouds+.12)
        rgb = np.where((d<0)[...,None],ocean,rgb)
        rgb += np.exp(-abs(d)*110)[...,None]*[.44,.88,1]
    else:
        rgb = mix([1,.56,.27],[.055,.26,.48],(y-.36)*1.58)
        r = np.hypot((x-.59)*w/h,y-.64)
        rgb += np.exp(-r*6)[...,None]*[.59,.41,.19]
        rgb[r<.065] = [1,.96,.72]
        for j,c in enumerate(([.41,.32,.38],[.19,.25,.34],[.045,.15,.21],[.012,.07,.095])):
            ridge = sum(noise(n)*.055*(9/n)**.58 for n in (9,25,78,230,880))
            top = .53-.085*j + ridge + .29*abs(x-.56)
            if j == 3:
                top += rng.exponential(.013,w)
            rgb[y<top] = c
        lake = y<.27
        wave = rng.normal(0,.009,(h,w))
        reflection = ((.54-y+wave)*h).astype(int).clip(0,h-1)
        rgb[lake] = rgb[reflection,np.arange(w)][lake]*.71 + [.025,.063,.085]
        rgb[lake] += (np.exp(-abs(x-.59)*20)*rng.random(y.shape))[lake,None]*[.68,.37,.11]
    name = 'Orbit archive' if orbit else 'Lake archive'
    img = bpy.data.images.new(name,w,h)
    rgba = np.ones((h,w,4),dtype='f')
    rgba[:,:,:3] = np.clip(rgb,0,1)**(1/2.2)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = img
    nodes.active = tex
    mat.node_tree.links.new(tex.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def refit():
    lake, orbit = panorama(False), panorama(True)
    for deck in (1,2,3,5,6):
        col = next(c for c in bpy.data.collections if c.name.startswith(f'D{deck}   ') and 'Detail' not in c.name)
        if deck == 1:
            col.name = 'D1   Focus room'
            bpy.data.objects['FLIGHT'].data.body = 'FOCUS'
        for o in list(col.objects):
            kind = o.name.split('.')[0]
            if ((deck == 1 and kind in ('Console','Fascia','Switch','Console bridge','Input shelf',
                                        'Key','Joystick grip','Joystick cap','NAV','ORION','LINK'))
                    or (deck == 5 and kind == 'TRAIN')
                    or (deck in (1,5) and kind in ('Display','Line','Channel') and o.location.z>3)):
                bpy.data.objects.remove(o,do_unlink=True)

        def put(name,data,x,y,z,mat,side=1):
            o = bpy.data.objects.new(name,data)
            col.objects.link(o)
            o.location = Vector((23.3+3*(deck-1)-z,-x,y))
            o.rotation_euler = (basis @ Matrix.Diagonal((side,side,1))).to_euler()
            data.materials.append(bpy.data.materials[mat] if isinstance(mat,str) else mat)
            return o

        def box(name,x,y,z,w,d,h,mat,bevel=.012):
            mesh = bpy.data.meshes.new(name)
            bm = bmesh.new()
            bmesh.ops.create_cube(bm,size=1)
            bmesh.ops.scale(bm,vec=(w,d,h),verts=bm.verts)
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(bevel,.4*min(w,d,h)),segments=3)
            bm.to_mesh(mesh)
            bm.free()
            put(name,mesh,x,y,z,mat)

        def label(title,x,y,z,size,side=1):
            font = bpy.data.curves.new(title,'FONT')
            font.body = title
            font.size = size
            font.align_x = font.align_y = 'CENTER'
            o = put(title,font,x,y,z,'Lettering',side)
            o.rotation_euler = (o.rotation_euler.to_matrix() @ Matrix.Rotation(pi/2,3,'X')).to_euler()

        def window(x,y,z,w,h,mat,side=1):
            box('Window surround',x,y,z,w+.14,.12,h+.18,'Carbon',.05)
            box('Window sill',x,y-.05*side,z-h/2-.085,w+.18,.22,.045,'Bamboo laminate')
            mesh = bpy.data.meshes.new('OLED')
            mesh.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)])
            uv = mesh.uv_layers.new()
            span = min(1,w/h*640/2048)
            for loop,(u,v) in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):
                loop.uv = (.5+span*(u-.5),v)
            put('Virtual window',mesh,x,y-.062*side,z,mat,side)
            label('SIM   /   '+('ORBIT' if mat==orbit else 'LAKE'),x,y-.063*side,z-h/2-.032,.036,side)

        if deck == 1:
            window(0,4.14,1.81,5.54,1.43,lake)
            for x in (-1.9,0,1.9):
                box('Desk',x,3.54,.82,1.83,.82,.075,'Bamboo laminate')
                for s in (-1,1):
                    box('Leg',x+s*.74,3.6,.39,.07,.6,.78,'Stone')
                box('Writing pad',x,3.5,.87,1.26,.62,.02,'Spruce')
                box('Wired dock',x,3.68,.912,.57,.12,.064,'Brushed alloy')
                box('Notebook',x,3.46,.905,.52,.33,.028,'Carbon')
                box('Personal computer',x,3.625,1.094,.52,.028,.35,'Carbon')
                for i in range(7):
                    box('Notes',x-.065,3.609,1.195-i*.028,.29-(i%3)*.035,.004,.006,
                        'Telemetry' if i==0 else 'Stone')
                for i in range(4):
                    box('Keyboard row',x,3.53-i*.035,.922,.46,.021,.005,'Stone')
            for x in (-.95,.95):
                box('Acoustic divider',x,3.48,1.125,.065,1.06,.62,'Sand textile',.03)
            box('Terminal base',-2.51,3.86,.884,.44,.17,.052,'Brushed alloy')
            box('Backup terminal cover',-2.51,3.86,1.055,.41,.1,.38,'Carbon')
            label('FALLBACK',-2.51,3.8,1.11,.052)
            box('Release',-2.51,3.79,.98,.17,.036,.032,'Marigold')
        elif deck == 2:
            for x in (-1.8,1.8):
                for side in (-1,1):
                    window(x,3.94*side,2.34,1.93,.48,lake,side)
        elif deck == 3:
            window(0,-4.18,2.08,3.75,.91,lake,-1)
        elif deck == 5:
            for x in (-1.49,1.49):
                window(x,3.82,1.82,1.32,1.02,orbit)
        elif deck == 6:
            box('Repair mat',-.36,1.97,1.045,1.57,.71,.03,'Spruce')
            for x in (-.87,-.57,.27):
                box('Camera cartridge',x,1.95,1.165,.227,.28,.21,'Stone')
                box('Seal',x,1.82,1.165,.208,.045,.192,'Marigold')
                for r,y,m in [(.084,1.775,'Carbon'),(.058,1.74,'Water jacket'),(.039,1.715,'Carbon')]:
                    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=.055,
                        location=(38.3-1.165,-x,y))
                    lens = bpy.context.object
                    lens.name = 'Camera optics'
                    lens.data.materials.append(bpy.data.materials[m])
            box('Test cradle',-.15,2.17,1.27,.49,.11,.42,'Carbon')
            label('CAM   /   08',-.15,2.11,1.37,.066)
            label('OPTICS TEST',-.15,2.11,1.25,.046)
            box('Status',-.15,2.11,1.17,.32,.012,.014,'Telemetry')
