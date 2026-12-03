import numpy as np
import json
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr
import traceback

# A new namespace and a fresh copy of the input are made for every run.
def run_lab(input_buffer, info_json, task, source):
    info = json.loads(info_json)
    original = np.asarray(input_buffer.to_py() if hasattr(input_buffer, 'to_py') else input_buffer, dtype=np.float32).reshape(-1,14).copy()
    positions, scales, rotations, colors, opacities = (original[:,s].copy() for s in (slice(0,3),slice(3,6),slice(6,10),slice(10,13),slice(13,14)))
    env = dict(np=np, positions=positions, scales=scales, rotations=rotations, colors=colors, opacities=opacities, properties=info['properties'], file_count=info['count'], first_vertex=info['firstRaw'])
    meta = {'kind':'model' if task<4 else 'training', 'passed':False, 'log':'', 'history':[]}
    output = original.copy()
    def render(indices=None):
        nonlocal output
        arrays=[np.asarray(env[k]) for k in ('positions','scales','rotations','colors','opacities')]
        if [a.shape for a in arrays] != [(len(arrays[0]),n) for n in (3,3,4,3,1)]: raise ValueError('Arrays benötigen die Formen (N,3), (N,3), (N,4), (N,3), (N,1).')
        result=np.concatenate(arrays,axis=1)
        if indices is not None: result=result[np.asarray(indices)]
        if len(result)>80000: raise ValueError('Maximal 80.000 Splats im Labor.')
        if not np.all(np.isfinite(result)) or np.any(result[:,3:6]<=0): raise ValueError('Werte müssen endlich, Skalen positiv sein.')
        output=result.astype(np.float32,copy=True)
        output[:,3:6]=np.clip(output[:,3:6],np.exp(-12),np.exp(9)); output[:,10:]=np.clip(output[:,10:],0,1)
        norms=np.linalg.norm(output[:,6:10],axis=1,keepdims=True)
        if np.any(norms<1e-8): raise ValueError('Quaternion darf nicht null sein.')
        output[:,6:10]/=norms
    def rotate_z(degrees):
        q=np.asarray(env['rotations']); x,y,z,w=q.T.copy(); t=np.deg2rad(degrees)/2; c,s=np.cos(t),np.sin(t)
        q[:]=np.column_stack((c*x-s*y,c*y+s*x,c*z+s*w,c*w-s*z))
    axis=(np.arange(64)+.5)/64
    X,Y=np.meshgrid(axis,axis)
    def render2d(splats):
        trans=np.ones_like(X)
        for x,y,sigma,opacity in np.asarray(splats).reshape(-1,4):
            if sigma<=0 or not np.isfinite([x,y,sigma,opacity]).all(): raise ValueError('Ungültiger 2D-Gaussian.')
            alpha=np.clip(opacity,0,1)*np.exp(-((X-x)**2+(Y-y)**2)/(2*sigma**2))
            trans*=1-alpha
        return 1-trans
    target_splats=[[.65,.5,.17,.9]] if task!=6 else [[.31,.43,.075,.92],[.48,.43,.075,.92],[.69,.55,.055,.9],[.76,.64,.055,.85]]
    target=render2d(target_splats)
    def loss(im): return float(np.mean(np.abs(target-im)))
    def show_images(im):
        im=np.asarray(im)
        if im.shape != target.shape or not np.isfinite(im).all(): raise ValueError('Bild muss 64 × 64 endliche Werte enthalten.')
        meta.update(target=target.tolist(), rendered=im.tolist(), error=np.abs(target-im).tolist(), loss=loss(im))
    def position_gradient(x):
        e=.0005
        return (loss(render2d([[x+e,.5,.17,.9]]))-loss(render2d([[x-e,.5,.17,.9]])))/(2*e)
    def record_step(x):
        if len(meta['history'])<2000: meta['history'].append([float(x),loss(render2d([[x,.5,.17,.9]]))])
    def adaptive_density(prune_threshold, clone, split):
        initial=np.array([[.39,.43,.15,.93],[.68,.56,.056,.85],[.15,.82,.055,.04]],float)
        before=render2d(initial); work=[]; nclone=nsplit=nprune=0
        def grad(a,i,j):
            e=.001; p=a.copy(); m=a.copy(); p[i,j]+=e; m[i,j]-=e
            return (loss(render2d(p))-loss(render2d(m)))/(2*e)
        for i,s in enumerate(initial):
            if s[3]<prune_threshold: nprune+=1; continue
            g=np.array([grad(initial,i,0),grad(initial,i,1)])
            if split and s[2]>.1:
                for sign in (-1,1):
                    t=s.copy();t[0]+=sign*s[2]*.55;t[2]*=.55;work.append(t)
                nsplit+=1
            elif clone and s[2]<=.1 and s[3]>.1 and np.linalg.norm(g)>.0005:
                work.append(s.copy()); t=s.copy();t[:2]-=.065*g/max(np.linalg.norm(g),1e-9);work.append(t);nclone+=1
            else: work.append(s.copy())
        a=np.array(work).reshape(-1,4)
        # Short position/scale refinement after density changes. This is a toy 2D optimizer.
        for k in range(18):
            gradient=np.array([[grad(a,i,j) for j in range(3)] for i in range(len(a))]).reshape(-1,3)
            a[:,:3]-=.025*gradient; a[:,2]=np.clip(a[:,2],.025,.3)
        meta.update(before=before.tolist(), before_loss=loss(before), before_count=len(initial), after_count=len(a), clone=nclone, split=nsplit, prune=nprune)
        print(f'Gaussians: {len(initial)} → {len(a)} | Cloning: {nclone}, Splitting: {nsplit}, Pruning: {nprune}')
        print(f'L1 Loss: {loss(before):.4f} → {loss(render2d(a)):.4f}')
        return a
    env.update(render=render,rotate_z=rotate_z,target=target,render2d=render2d,show_images=show_images,position_gradient=position_gradient,record_step=record_step,adaptive_density=adaptive_density)
    if task==5: record_step(.3)
    console=StringIO()
    try:
        with redirect_stdout(console),redirect_stderr(console): exec(compile(source,'exercise.py','exec'),env)
        if task==0: meta['passed']=bool(console.getvalue().strip())
        elif task==1: meta['passed']=len(output)==len(original) and np.allclose(output[:,10:13],[1,0,0],atol=.01) and np.allclose(output[:,13],original[:,13]*.5,atol=.01)
        elif task==2:
            x,y,z,w=original[:,6:10].T; c=np.cos(np.pi/8);s=np.sin(np.pi/8); expected=np.column_stack((c*x-s*y,c*y+s*x,c*z+s*w,c*w-s*z))
            meta['passed']=len(output)==len(original) and np.allclose(output[:,3:6],original[:,3:6]*[3,1,1],rtol=.015,atol=1e-5) and np.all(np.abs(np.sum(output[:,6:10]*expected,axis=1))>.999)
        elif task==3: meta['passed']=np.array_equal(output,original[::10]) or (output.shape==original[::10].shape and np.allclose(output,original[::10],atol=1e-6))
        elif task in (4,5): meta['passed']=meta.get('loss',1)<.035 and (task!=5 or len(meta['history'])>1)
        else: meta['passed']=meta.get('clone',0)>0 and meta.get('split',0)>0 and meta.get('prune',0)>0
    except Exception:
        meta['errorMessage']=traceback.format_exc(limit=4);meta['passed']=False
    meta['passed']=bool(meta['passed']); meta['log']=console.getvalue()[:16000]
    return np.ascontiguousarray(output), json.dumps(meta,allow_nan=False)
