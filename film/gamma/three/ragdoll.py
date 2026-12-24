"""Bake the 0.1 g stunt and retrieval from the actual Three.js rig into local transforms."""
import argparse
import base64
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

import mujoco as mj
import numpy as np
from scipy.spatial import ConvexHull, QhullError
from scipy.spatial.transform import Rotation as R

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[2]
BUILD = ROOT/'renders/gamma/build'
# The order matches person().bones. Swing and twist use intrinsic rotation axes.
NAMES = ['pelvis','spine','head'] + [s + n for s in ('L','R') for n in
                                     ('arm','fore','palm','thigh','shin','foot')]
PARENTS = [-1,0,1,1,3,4,0,6,7,1,9,10,0,12,13]
MASS = [11,25,5.1]+[2.2,1.35,.49,7.7,3.55,1.1]*2
# Axis, angular limits (rad), viscous damping, soft tissue stiffness (Nm/rad), neutral angle.
def joints(i):
    if i == 1:
        return [('Z',-.42,.42,3,1,0),('X',-1.09,.46,3.2,1.3,-.08),('Y',-.53,.53,2,1,0)]
    if i == 2:
        return [('X',-.91,.66,.28,.36,-.17),('Y',-1.13,1.13,.14,.12,.15),('Z',-.6,.6,.18,.21,0)]
    side = -1 if i < 9 else 1
    return [
        [('X',-.85,2.95,.58,.23,.09),('Z',*sorted((-.34*side,2.17*side)),.65,.45,side*.08),
         ('Y',-1.38,1.38,.22,.11,0)],
        [('X',-.03,2.48,.29,.19,.29)],
        [('X',-1,1,.045,.045,-.2),('Z',-.48,.48,.05,.06,0)],
        [('X',-.47,2.15,1.4,.74,.15),('Z',*sorted((-.25*side,.91*side)),1.6,1.45,side*.04),
         ('Y',-.56,.56,.58,.39,0)],
        [('X',-2.46,.01,.68,.5,-.23)],
        [('X',-.72,.68,.11,.21,-.19)]
    ][(i-3)%6]

RATE = 48
STEPS = 10
DT = 1/(RATE*STEPS)
AXIS = dict(X='1 0 0',Y='0 1 0',Z='0 0 1')
def vec(a):
    return ' '.join(f'{v:.7g}' for v in a)

def quat(q):
    return q.as_quat(scalar_first=True)

def rotation(d,i):
    return R.from_quat(d.body(NAMES[i]).xquat,scalar_first=True)

def smooth(t,a,b):
    f = min(1,max(0,(t-a)/(b-a)))
    return f*f*(3-2*f)

def blend(a,b,t):
    return a+(b-a)*t

def turn(a,b,t):
    return a*R.from_rotvec((a.inv()*b).as_rotvec()*t)

def model(rig,room,medical=False):
    stage = rig['stages'][room]
    xml = ET.Element('mujoco')
    sub = ET.SubElement
    sub(xml,'compiler',angle='radian',autolimits='true')
    sub(xml,'option',gravity=vec([0,-rig['gravity'],0]),timestep=str(DT),
        integrator='implicitfast',cone='elliptic',iterations='40',tolerance='1e-8')
    defaults = sub(xml,'default')
    sub(defaults,'geom',solref='.005 1',solimp='.95 .99 .003',friction='.57 .002 .001')
    sub(defaults,'joint',solreflimit='.012 1',armature='.0015')
    asset = sub(xml,'asset')
    world = sub(xml,'worldbody')
    eq = sub(xml,'equality')
    # The scene is in metres with +Y up. Keep hulls in their bone's local frame.
    def hull(parent,name,points,**attrs):
        p = np.unique(points,axis=0)
        if len(p)<4:
            return
        try:
            hull = ConvexHull(p)
        except QhullError:
            return
        if hull.volume < 1e-9:
            return
        sub(asset,'mesh',name=name,vertex=vec(p[hull.vertices].ravel()),inertia='convex')
        sub(parent,'geom',type='mesh',mesh=name,name=name,**attrs)
    bodies = []
    for i,name in enumerate(NAMES):
        node = sub(world if not i else bodies[PARENTS[i]],'body',name=name,
                   pos=vec(rig['offsets'][i]) if i else '0 0 0')
        bodies.append(node)
        if not i:
            sub(node,'freejoint')
        else:
            for axis,lo,hi,damp,k,ref in joints(i):
                sub(node,'joint',name=name+axis,axis=AXIS[axis],range=vec([lo,hi]),
                    damping=str(damp),stiffness=str(k),springref=str(ref))
        hull(node,name,rig['hulls'][i],mass=str(MASS[i]),margin='.004')
    # Upper thighs meet the lower edge of the torso at the flexion crease.
    contact = sub(xml,'contact')
    for s in 'LR':
        sub(contact,'exclude',body1='spine',body2=s+'thigh')
    if medical:
        # Work in the berth frame. Mattress, webbing, pillow and side rail (D4).
        for pos,size in [([0,.63,0],[.44,.085,1.06]),([0,.76,.701],[.385,.065,.24]),
                         ([0,.73,-.549],[.44,.017,.034]),([0,.73,.361],[.44,.017,.034])]:
            sub(world,'geom',type='box',size=vec(size),pos=vec(pos))
        sub(world,'geom',type='box',size='.079 .016 .455',pos='0 .732 -.049')
        for side in (-1,1):
            sub(world,'geom',type='box',size='.078 .021 .058',pos=vec([side*.38,.736,-.049]))
            # Reserve the rail and medical kit envelopes for either handedness of the berth.
            sub(world,'geom',type='box',size='.026 .024 .76',pos=vec([side*.426,.81,-.09]))
            sub(world,'geom',type='box',size='.075 .14 .215',pos=vec([side*.394,.95,.641]))
    else:
        for j,g in enumerate(stage['geometry']):
            hull(world,'deck'+str(j),g,contype='2',conaffinity='1')
    sub(world,'geom',type='plane',size='6 6 .1',quat='.70710678 -.70710678 0 0')
    # Kinematic mattress travels with the carriage. The gantry couples to two suit hardpoints.
    bed = sub(world,'body',name='bed',mocap='true',pos='0 -5 0')
    sub(bed,'geom',name='pad',type='box',size='.364 .052 1.013',pos='0 .013 0')
    # Catch a dangling boot on the chassis/wheel envelope before it clips the carrier.
    sub(bed,'geom',name='carriage',type='box',size='.365 .208 .79',pos='0 -.209 0')
    for x in (-.357,.357):
        for z in (-.586,.586):
            sub(bed,'geom',type='box',size='.009 .031 .25',pos=vec([x,.089,z]))
    for name in NAMES[:2]:
        sub(world,'body',name='lift'+name,mocap='true')
        sub(eq,'weld',body1=name,body2='lift'+name,relpose='0 0 0 1 0 0 0',
            torquescale='.39',active='false',solref='.015 1',solimp='.96 .99 .005')
    m = mj.MjModel.from_xml_string(ET.tostring(xml,encoding='unicode'))
    d = mj.MjData(m)
    d.qpos[:3] = stage['position']
    d.qpos[3:7] = [1,0,0,0]
    for i in range(1,len(NAMES)):
        axes = ''.join(v[0] for v in joints(i))
        q = R.from_quat(stage['quats'][i])
        angles = q.as_euler((axes+''.join(a for a in 'XYZ' if a not in axes))[:3])
        for a,v in zip(axes,angles):
            d.joint(NAMES[i]+a).qpos[0] = v
    mj.mj_forward(m,d)
    return m,d

def frame(d):
    # Store local rotations only. FK in the player keeps every bone connected on subframes.
    q = [rotation(d,i) for i in range(len(NAMES))]
    return np.concatenate([d.qpos[:3]]+[(v if not i else q[PARENTS[i]].inv()*v).as_quat()
                                         for i,v in enumerate(q)])

def run(m,d,seconds,drive=None):
    rows = [frame(d)]
    count = round(RATE*seconds)*STEPS
    for step in range(1,count+1):
        if drive:
            drive(step/count)
        mj.mj_step(m,d)
        if step%STEPS == 0:
            mj.mj_forward(m,d)
            rows.append(frame(d))
    assert np.isfinite(rows).all() and not np.any(d.warning.number)
    return np.asarray(rows)

def fall(m,d,room):
    # Momentum at loss of tone. No animation targets or hoist forces during the fall.
    d.qvel[:6] = [
        [-.34,.01,.01,.06,-.22,.95],
        [0,0,0,0,0,0],
        [0,0,-.19,-1.20,0,0],
        [.018,.04,.32,.78,.06,-.06]
    ][room]
    d.joint('spineX').qvel[0] = [.07,-.99,-.22,.25][room]
    d.joint('headX').qvel[0] = -.56
    d.joint('LshinX').qvel[0] = [-1,0,0,-.25][room]
    d.joint('RshinX').qvel[0] = [-.61,0,0,-.51][room]
    if room == 1:
        m.geom_friction[:,0] = .22
        for side in 'LR':
            d.joint(side+'armX').qvel[0] = 1.4
            d.joint(side+'foreX').qvel[0] = -.756
    if room == 2:
        d.joint('LarmX').qvel[0] = 2.
    return run(m,d,4)

# Passive joint resistance of the suit increases as its supports tension for transport.
# The hands and head always remain free. Only the two harness welds follow the crane.
def supports(m):
    base_k,base_b = m.jnt_stiffness.copy(),m.dof_damping.copy()
    k,b = base_k.copy(),base_b.copy()
    for side,sign in zip('LR',[-1,1]):
        for key,angle,stiff,damp in [
            ('thighX',.064,86,22),('thighZ',.054*sign,77,19),('thighY',.01,17,3.8),
            ('shinX',-.086,34,6),('footX',.04,3,.54),
            ('armX',-.063,19,4.7),('armZ',.084*sign,25,5.2),('armY',0,4,.83),
            ('foreX',.18,7,1.36)]:
            j = m.joint(side+key).id
            k[j],b[m.jnt_dofadr[j]] = stiff,damp
            m.qpos_spring[m.jnt_qposadr[j]] = angle
    def tension(f):
        m.jnt_stiffness[:] = blend(base_k,k,f)
        m.dof_damping[:] = blend(base_b,b,f)
    return tension

def lift(m,d,room,stage):
    x,z,yaw = stage['pickup']
    base = R.from_euler('y',yaw)
    d.mocap_pos[0] = [x,.445,z]
    d.mocap_quat[0] = quat(base)
    goal = base*R.from_euler('x',np.pi/2)
    tension = supports(m)
    seat = room == 1
    height = [1.01,1.42,1.81,1.16][room]
    duration = [5,6,6,5][room]
    def drive(u):
        if u < .18:
            return
        if not hasattr(drive,'start'):
            drive.start = d.qpos[:3].copy()
            drive.pelvis = rotation(d,0)
            drive.spine = rotation(d,1)
            d.eq_active[:] = 1
        slide = smooth(u,.30,.48)
        rise = smooth(u,.46 if seat else .18,.62 if seat else .48)
        shift = smooth(u,.56 if seat else .42,.70)
        lower = smooth(u,.69,.85)
        p = drive.start.copy()
        if seat:
            p[0] = blend(p[0],-1.71,slide)
        if room == 2:
            p[2] += .35*np.sin(np.pi*smooth(u,.18,.61))
        p[0] = blend(p[0],x,shift)
        p[2] = blend(p[2],z,shift)
        p[1] = blend(blend(p[1],height,rise),.665,lower)
        if seat:
            upright = smooth(u,.18,.30)
            roll = smooth(u,.48,.66)
            root = turn(turn(drive.pelvis,R.identity(),upright),goal,roll)
            chest = turn(turn(drive.spine,R.identity(),upright),goal,roll)
        else:
            roll = smooth(u,.37 if room==2 else .21,.64)
            root = turn(drive.pelvis,goal,roll)
            # Rotate both grabs along the same arc, even across a 180 degree prone roll.
            chest = root*turn(drive.pelvis.inv()*drive.spine,R.identity(),roll)
        d.mocap_pos[1:] = p
        d.mocap_quat[1:] = [quat(root),quat(chest)]
        tension(smooth(u,.48 if seat else .31,.70))
        if u >= .85:
            d.eq_active[:] = 0
    return run(m,d,duration,drive)

def dock(rig,room,loaded):
    # The strapped shaft ride and lateral insertion are rigid. Simulate the handover
    # once the stretcher is over the bunk, including the drop onto the raised pillow.
    m,d = model(rig,room,medical=True)
    x,z,yaw = rig['stages'][room]['pickup']
    inv = R.from_euler('y',-yaw)
    d.qpos[:] = loaded.qpos
    d.qpos[:3] = inv.apply(d.qpos[:3]-[x,.445,z])+[0,.838,0]
    d.qpos[3:7] = quat(inv*rotation(loaded,0))
    d.mocap_pos[0] = [0,.838,0]
    tension = supports(m)
    tension(1)
    mj.mj_forward(m,d)
    def drive(u):
        d.mocap_pos[0,1] = .838-.42*smooth(u,.03,.43)
        tension(1-.8*smooth(u,.25,.97))
    return run(m,d,1.5,drive)

def pack(rows):
    # Signed 16-bit metres (0.125 mm) and unit quaternions. Header is in motion.json.
    scale = np.array([8000]*3+[32000]*60)
    values = np.rint(rows*scale)
    assert np.abs(values).max()<32768
    return base64.b64encode(values.astype('<i2').tobytes()).decode()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rooms',nargs='*',type=int)
    args = parser.parse_args()
    subprocess.run(['node',SRC/'contacts.mjs','--export'],cwd=ROOT,check=True)
    rig = json.loads((BUILD/'rig.json').read_text())
    path = BUILD/'motion.json'
    result = json.loads(path.read_text()) if args.rooms else dict(rate=RATE,gravity=rig['gravity'],stages=[None]*4)
    for room in args.rooms or range(4):
        m,d = model(rig,room)
        falling = fall(m,d,room)
        carry = lift(m,d,room,rig['stages'][room])
        landing = dock(rig,room,d)
        result['stages'][room] = dict(fall=pack(falling),lift=pack(carry),dock=pack(landing))
        print('station',room,'hip heights at rest, stretcher and bunk',
              np.round([falling[-1,1],carry[-1,1],landing[-1,1]],3))
    path.write_text(json.dumps(result,separators=(',',':')))

if __name__ == '__main__':
    main()
