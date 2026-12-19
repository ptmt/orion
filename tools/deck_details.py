"""Interior details in H2 deck coordinates. Called by render_habitat_h2 --rooms."""
from math import sin, cos, pi
from random import Random

import bpy

def furnish(deck, h):
    box, bar, label = h.box, h.bar, h.text
    tan, teal, metal, dark = h.cloth, h.sea, h.alloy, h.ink
    amber, white, led = h.rust, h.white, h.lcd

    def cord(name, path, radius, material):
        data = bpy.data.curves.new(name, 'CURVE')
        data.dimensions = '3D'
        data.bevel_depth = radius
        data.bevel_resolution = 3
        data.materials.append(material)
        spline = data.splines.new('BEZIER')
        spline.bezier_points.add(len(path)-1)
        for key,p in zip(spline.bezier_points,path):
            key.co = p
            key.handle_left_type = key.handle_right_type = 'AUTO'
        return h.obj(name,data,(0,0,0))

    def grain(mat, scale, strength, distance):
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = scale
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = strength
        bump.inputs['Distance'].default_value = distance
        links.new(noise.outputs['Fac'],bump.inputs['Height'])
        links.new(bump.outputs['Normal'],nodes['Principled BSDF'].inputs['Normal'])

    if deck == 2:
        grain(h.birch, 64, .18, .001)
        grain(tan, 200, .55, .003)
        wool = h.mat('Indigo wool',(.038,.095,.16),.93)
        grain(wool, 170, .65, .004)
        for s in (-1,1):
            x = s*1.80
            # Personal rail with a restrained keepsake and loose-leaf notebook.
            box('Cabin rail',x,4.027,1.51,2.38,.05,.055,metal)
            for k in range(13):
                box('Rail key',x+.181*(k-6),3.999,1.51,.075,.006,.02,dark,.003)
            box('Padded pocket',x-.61*s,3.951,1.345,.445,.115,.29,wool,.04)
            box('Field notebook',x-.61*s,3.932,1.512,.264,.04,.113,tan,.007)
            box('Binding',x-.61*s,3.887,1.435,.444,.026,.034,amber)
            for k in range(15):
                box('Lock stitch',x-.61*s+.025*(k-7),3.891,1.255,.012,.007,.006,white,.002)
            # Tiny layered landscape postcard, no screen illumination.
            for j in range(2):
                u=x+s*(.05+j*.32)
                box('Print border',u,3.97,1.384,.288,.012,.208,h.pearl,.002)
                box('Sky',u,3.96,1.39,.26,.008,.17,teal if j else h.ice,.002)
                bar('Sun',(u+.066,3.95,1.424),(u+.066,3.956,1.424),.031,amber)
                box('Horizon',u,3.945,1.34,.26,.005,.067,wool,.001)
                box('Clip',u,3.948,1.507,.04,.062,.064,metal,.004)
            box('Lamp shade',x,3.981,1.85,1.31,.187,.055,wool)
            box('Vent',x+s*.91,4.047,1.89,.364,.038,.29,dark)
            for k in range(8):
                box('Louver',x+s*.91,4.02,1.79+.029*k,.32,.034,.013,metal,.004)
            box('Switch bezel',x+s*.91,4.018,1.59,.138,.049,.10,dark)
            box('Lamp switch',x+s*.91,3.982,1.59,.065,.037,.046,amber)
            h.area((x,3.92,1.76),(x,3.43,.97),.9,14,(1,.63,.36))
            box('Folded throw',x-s*.821,3.57,.984,.41,.88,.089,wool,.041)
            for k in range(8):
                box('Woven stripe',x-s*(.71+.027*k),3.57,1.029,.01,.81,.005,tan,.002)
            for k in [-.35,.35]:
                box('Belt buckle',x+k,3.28,.97,.128,.116,.032,metal,.01)
                box('Buckle release',x+k,3.28,.991,.087,.063,.015,amber,.004)
                for i in range(9):
                    box('Webbing',x+k,3.4+.064*i,.966,.06,.008,.004,dark,.001)
            for i in range(9):
                bar('Mended edge',(x-s*.989+.018*i,3.146,.985),
                    (x-s*.989+.018*i+.009,3.134,1.002),.0025,amber)
            for j in range(3):
                label(f'{j+1:02}',x+(j-1)*.71,3.029,.28,.066,dark)
            box('Desk mat',x-s*.98,2.315,.856,.774,.68,.009,wool,.004)
            box('Paper journal',x-s*.98,2.068,.875,.303,.155,.029,tan,.007)
            bar('Pen',(x-s*.98-.123,2.09,.901),(x-s*.98+.067,2.09,.901),.009,dark)
            label('SLEEP   /   0'+str(1 if s==1 else 2),x,4.028,2.001,.066,dark)
    if deck == 3:
        # Keep the far ends of the worktops clear for filling and returns.
        for o in h.groups[2].objects:
            if o.name.startswith('Canister') and abs(o.location.y) > 1.5:
                o.hide_render = True
                o.hide_set(True)
        box('Fill backplate',-1.959,4.412,1.35,.76,.177,.818,metal,.027)
        box('Fill recess',-1.959,4.281,1.33,.628,.11,.647,dark,.026)
        box('Pouch rail',-1.96,4.138,1.617,.59,.22,.076,teal)
        box('Nozzle',-1.98,4.09,1.515,.073,.073,.161,metal)
        box('Pouch',-1.98,4.09,1.254,.26,.071,.383,tan,.029)
        label('H2O   /   03',-1.98,4.05,1.26,.04,dark)
        box('Drip tray',-1.96,4.09,.981,.621,.339,.062,metal)
        for k in range(10):
            box('Drain slot',-2.20+k*.055,4.09,1.013,.026,.228,.006,dark)
        cord('Cap leash',[(-1.91,4.1,1.5),(-1.73,4.06,1.27),(-1.72,4.08,1.36)],.006,amber)
        bar('Dust cap',(-1.72,4.06,1.36),(-1.72,4.11,1.36),.035,amber)
        label('01   /   WATER',-1.96,4.318,1.707,.059,dark)
        box('Drawer pull',-1.59,3.874,.472,.418,.085,.076,amber)
        label('02    WARM',-1.35,3.92,.687,.059,dark)
        box('Return',1.98,4.21,1.22,.705,.475,.541,teal,.032)
        box('Sealed flap',1.98,3.961,1.287,.582,.042,.201,dark)
        box('Push bar',1.98,3.924,1.287,.401,.048,.045,metal)
        label('03   /   RETURN',1.98,3.965,1.082,.054,white)
        box('Wipes',1.98,4.22,1.58,.44,.28,.18,h.mist)
        box('Dispensing slit',1.98,4.072,1.58,.348,.016,.045,dark)
        box('Wipe',1.98,4.042,1.545,.24,.028,.099,h.pearl)
        rng = Random(21)
        greens = [h.mat('Green',(.19,.28,.06)),h.mat('Saffron',(.88,.4,.037)),
                  h.mat('Rice',(.69,.61,.43)),h.mat('Peppers',(.53,.052,.025))]
        for i in range(4):
            x = -.75 if i%2==0 else .75
            s = 1 if i<2 else -1
            y = 2.5+s*.27
            box('Service tab',x-.227,y,.84,.081,.217,.015,[teal,amber,h.red,h.ice][i])
            for k in range(28 if i else 11):
                a, r = rng.random()*2*pi,rng.random()**.5*.075
                box('Portion',x+cos(a)*r,y+sin(a)*r,.915+rng.random()*.013,
                    .028,.027,.023,greens[(k+i)%4 if k%3==0 else i],.008,a)
            bar('Lid',(x+.22,y,.964),(x+.22,y,.978),.051,dark)
            bar('Spout',(x+.24,y,.978),(x+.24,y,1.023),.013,amber)
            bar('Utensil',(x+.143,y-.133,.844),(x+.143,y+.083,.844),.009,metal)
            box('Spoon',x+.143,y+.111,.843,.052,.077,.014,metal,.007)
            box('Grip clip',x+.143,y-.06,.85,.047,.044,.022,teal)
            bar('Toe rest',(x-.24,2.50+s*.57,.15),(x+.24,2.50+s*.57,.15),.026,metal)
            for dx in [-.24,.24]:
                bar('Return bracket',(x+dx,2.5+s*.57,.15),(x+dx,2.5+s*.75,.39),.015,metal)
        h.area((0,2.54,2.53),(0,2.52,.83),1.85,44,(1,.72,.44))
        for x in (-1.6,1.6):
            h.area((x,3.95,1.79),(x,4.2,1.11),1,11,(.8,.94,1))
    if deck == 4:
        for o in h.groups[3].objects:
            if o.name.startswith('Channel'):
                o.hide_render = True
                o.hide_set(True)
        for j in range(3):
            z = 1.295+.092*j
            label(['A','B','C'][j],-.525,2.835,z,.042,white)
            for k in range(12):
                box('Grid tick',-.46+k*.069,2.838,z,.002,.003,.075,h.iron,.0005)
            path = []
            for k in range(89):
                u = k/88
                phase = (u*4+j*.27)%1
                val = .018*sin(2*pi*phase) if j==1 else .027*sin(2*pi*phase)**3
                if j == 2:
                    val = .01*sin(4*pi*phase)+(.046 if .45<phase<.51 else 0)
                path.append((-.46+.793*u,2.833,z+val))
            cord('Illustrative trace',path,.004,[led,amber,white][j])
        label('SIM',.44,2.834,1.51,.048,amber)
        # Project only into the central cabinet bay between the two door lines.
        box('Diagnostic drawer',0,2.73,1.011,1.205,.341,.11,metal)
        box('Key field',0,2.72,1.076,1.13,.293,.023,dark)
        for j in range(4):
            for i in range(12):
                box('Exam key',-.47+.058*i,2.614+.058*j,1.099,.044,.041,.028,
                    [h.mist,teal,amber][i//5],.006)
        for x in (.31,.444):
            bar('Scan dial',(x,2.722,1.073),(x,2.722,1.132),.046,h.mist)
        box('Probe cradle',.5,2.71,1.385,.127,.148,.166,teal)
        bar('Probe',(.5,2.623,1.251),(.5,2.623,1.536),.038,h.pearl)
        box('Transducer',.5,2.623,1.561,.117,.091,.077,h.pearl,.031)
        cord('Probe lead',[(.5,2.623,1.251),(.55,2.48,1.061),(.566,2.495,.63),
                           (.363,2.502,.47),(.19,2.53,.59),(.19,2.92,.839)],.012,dark)
        for s in (-1,1):
            box('Plug status',s*2.2,1.381,2.08,.54,.041,.117,dark)
            # Face the room.
            status = label('LATCHED',s*2.2,1.407,2.08,.058,led)
            status.rotation_euler = (h.basis @ h.Matrix.Rotation(pi,3,'Z') @
                                     h.Matrix.Rotation(pi/2,3,'X')).to_euler()
            for j in range(2):
                z=.47+1.16*j
                x=s*1.84
                box('Cot number',x,2.701,z,.304,.041,.133,teal)
                label('B '+str(j+1+(2 if s>0 else 0)),x,2.677,z,.072,white)
                box('Cross strap',x,3.19,z+.262,.907,.064,.03,teal)
                box('Release',x,2.8,z+.266,.112,.087,.039,amber)
                h.area((x,3.48,z+.793),(x,3.16,z+.26),.8,6,(1,.68,.39))
        box('Dosimeter',0,2.847,2.437,.88,.105,.185,dark)
        label('RAD    •    LOCAL',0,2.787,2.437,.069,led)
        for j in range(4):
            box('Med pouch',-.42+.277*j,2.899,.55,.249,.15,.37,h.cloth,.033)
            box('Tab',-.42+.277*j,2.811,.619,.14,.026,.054,h.red)
