import bpy,numpy as np,json,sys
B=bpy.data
def f(points, paths):
 out=np.zeros_like(points)
 for path in paths:
  p=np.array(path);q=np.roll(p,-1,axis=0)
  for t in (1/6,.5,5/6):
   r=points[:,None,:]-(p+t*(q-p))[None,:,:]
   d=np.linalg.norm(r,axis=-1)
   out+=1e-7*(np.cross((q-p)[None,:,:]/3,r)/d[:,:,None]**3).sum(axis=1)
 return out
x=np.arange(-80,-4.62+.00001,.02)
point=np.array([[-4.62,0,0],[0,0,0]])
p=np.c_[x,np.zeros(len(x)),np.zeros(len(x))]
r={}
for a in 'ABCD':
 paths=[]
 for b in ['upper','lower']:
  o=B.objects[f'{a} {b} / racetrack cryostat flange']
  paths.append([list(o.matrix_world @ v.co.xyz) for v in o.data.splines[0].points])
 fields=f(point,paths)
 z=f(p,paths)[:,2]
 area=np.sum(.5*(z[:-1]+z[1:])*np.diff(x))
 r[a]={'Bz_nose_T_per_Aturn':float(fields[0,2]),'Bz_x0_T_per_Aturn':float(fields[1,2]),'upstream_integral_Tm_per_Aturn':float(area)}
print(json.dumps(r,indent=2))
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
with open(args[0] if args else 'field-probe.json','w') as f:json.dump(r,f,indent=2)
