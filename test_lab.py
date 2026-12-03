import json, subprocess, numpy as np
from lab import run_lab
from pathlib import Path
b=Path('assets/cactus.ply').read_bytes(); end=b.index(b'end_header\n')+len(b'end_header\n');a=np.frombuffer(b[end:],dtype='<f4').reshape(-1,14).copy(); raw=a.copy();a[:,3:6]=np.exp(a[:,3:6]);a[:,6:10]=a[:,[7,8,9,6]];a[:,10:13]=np.clip(.5+.28209479177*raw[:,11:14],0,1);a[:,13]=1/(1+np.exp(-raw[:,10]));info=json.dumps(dict(properties=['x','y','z'],count=len(a),firstRaw={'x':float(a[0,0])}));tasks=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {tasks} from './tasks.js'; console.log(JSON.stringify(tasks));"]))
for i,t in enumerate(tasks):
 for version in ('starter','solution'):
  out,m=run_lab(a.flatten(),info,i,t[version]);m=json.loads(m);assert not m.get('errorMessage'),m.get('errorMessage');print(i,version,'passed:',m['passed'],'loss:',m.get('loss'),'count:',len(out));
  if version=='solution':assert m['passed'],(i,m)
print('All exercise solutions passed.')
