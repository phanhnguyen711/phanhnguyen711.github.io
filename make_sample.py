"""Generate an original procedural 3DGS-style cactus model (not trained)."""
import numpy as np
from pathlib import Path
rng=np.random.default_rng(42); pieces=[]
def ellipsoid(center,axes,n,color,rough=.022):
    axes=np.array(axes); center=np.array(center); z=rng.uniform(-1,1,n);theta=rng.uniform(0,2*np.pi,n);r=np.sqrt(1-z*z);unit=np.column_stack([r*np.cos(theta),z,r*np.sin(theta)]); pos=center+unit*axes
    normals=unit/axes; normals/=np.linalg.norm(normals,axis=1,keepdims=True); q=np.column_stack([-normals[:,1],normals[:,0],np.zeros(n),1+normals[:,2]]);q/=np.linalg.norm(q,axis=1,keepdims=True)
    shade=(.89+.14*unit[:,1]+.06*np.cos(theta*9)+rng.normal(0,.045,n))[:,None];rgb=np.clip(np.array(color)*shade,0,1);sc=np.tile([rough,rough,rough*.35],(n,1))*rng.uniform(.8,1.25,(n,1));op=rng.uniform(.65,.98,n);pieces.append(np.column_stack([pos,np.log(sc),q[:,3],q[:,:3],np.log(op/(1-op)),(rgb-.5)/.28209479177]))
def pot(n):
    t=rng.uniform(0,2*np.pi,n); y=rng.uniform(-.72,-.12,n); radius=.40+(y+.72)*.23; pos=np.column_stack([radius*np.cos(t),y,radius*np.sin(t)]);normals=np.column_stack([np.cos(t),np.full(n,-.23),np.sin(t)]);normals/=np.linalg.norm(normals,axis=1,keepdims=True);q=np.column_stack([-normals[:,1],normals[:,0],np.zeros(n),1+normals[:,2]]);q/=np.linalg.norm(q,axis=1,keepdims=True);rgb=np.clip(np.array([.88,.43,.25])*(.9+.08*np.sin(t*5)+rng.normal(0,.045,n))[:,None],0,1);sc=np.tile(np.log([.024,.024,.008]),(n,1));op=rng.uniform(.7,.98,n);pieces.append(np.column_stack([pos,sc,q[:,3],q[:,:3],np.log(op/(1-op)),(rgb-.5)/.28209479177]))
pot(2500);ellipsoid([0,-.12,0],[.54,.085,.54],1800,[.92,.52,.32],.023);ellipsoid([0,-.09,0],[.45,.035,.45],800,[.28,.19,.12],.027)
ellipsoid([0,.43,0],[.25,.64,.24],4200,[.24,.70,.38],.019);ellipsoid([-.26,.31,0],[.32,.14,.13],1400,[.26,.72,.40],.019);ellipsoid([-.47,.48,0],[.13,.29,.13],1700,[.25,.74,.40],.018);ellipsoid([.25,.52,0],[.30,.12,.12],1300,[.24,.68,.36],.019);ellipsoid([.46,.65,0],[.12,.28,.12],1600,[.28,.75,.40],.018)
for i in range(5):
    a=i*2*np.pi/5;ellipsoid([.10*np.cos(a),1.08,.10*np.sin(a)],[.085,.065,.085],220,[.98,.49,.59],.014)
ellipsoid([0,1.12,0],[.066,.054,.066],240,[1,.79,.27],.012)
a=np.concatenate(pieces).astype('<f4');rng.shuffle(a);names='x y z scale_0 scale_1 scale_2 rot_0 rot_1 rot_2 rot_3 opacity f_dc_0 f_dc_1 f_dc_2'.split(); header='ply\nformat binary_little_endian 1.0\ncomment Procedural cactus, not a trained reconstruction\nelement vertex '+str(len(a))+'\n'+''.join('property float '+s+'\n' for s in names)+'end_header\n';Path('assets/cactus.ply').write_bytes(header.encode()+a.tobytes());print(len(a))
