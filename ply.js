export const STRIDE=14, LIMIT=80000;
const types={char:['getInt8',1],int8:['getInt8',1],uchar:['getUint8',1],uint8:['getUint8',1],short:['getInt16',2],int16:['getInt16',2],ushort:['getUint16',2],uint16:['getUint16',2],int:['getInt32',4],int32:['getInt32',4],uint:['getUint32',4],uint32:['getUint32',4],float:['getFloat32',4],float32:['getFloat32',4],double:['getFloat64',8],float64:['getFloat64',8]};
export function parsePly(buffer,name='model.ply'){
 const bytes=new Uint8Array(buffer), prefix=new TextDecoder().decode(bytes.subarray(0,Math.min(bytes.length,65536))), match=/^end_header\r?\n/m.exec(prefix);
 if(!match||!prefix.startsWith('ply'))throw Error('Kein gültiger PLY-Header (max. 64 KiB).');
 const header=prefix.slice(0,match.index), start=new TextEncoder().encode(prefix.slice(0,match.index+match[0].length)).length;
 const lines=header.split(/\r?\n/); let format='', count=0, element='', first='', props=[], offset=0;
 for(const line of lines){const t=line.trim().split(/\s+/);if(t[0]==='format')format=t[1];if(t[0]==='element'){element=t[1];first ||= element;if(element==='vertex') count=Number(t[2]);}if(t[0]==='property'&&element==='vertex'){if(!types[t[1]])throw Error('Nur skalare Vertex-Eigenschaften werden unterstützt.');const [getter,size]=types[t[1]];props.push({name:t[2],getter,size,offset});offset+=size;}}
 if(first!=='vertex'||!Number.isSafeInteger(count)||count<=0)throw Error('Erwartet: vertex als erstes Element mit mindestens einem Gaussian.');
 const required=['x','y','z','scale_0','scale_1','scale_2','rot_0','rot_1','rot_2','rot_3','opacity','f_dc_0','f_dc_1','f_dc_2'];
 const lookup=Object.fromEntries(props.map((p,i)=>[p.name,i]));if(required.some(k=>!(k in lookup)))throw Error('Keine Standard-3DGS-PLY: Position, scale_*, rot_*, opacity und f_dc_* werden benötigt.');
 const binary=format==='binary_little_endian'||format==='binary_big_endian';if(!binary&&format!=='ascii')throw Error('Unbekanntes PLY-Format.');
 if(binary&&start+count*offset>buffer.byteLength)throw Error('Unvollständige PLY-Datei.');
 const dv=new DataView(buffer), ascii=binary?null:new TextDecoder().decode(bytes.subarray(start)).trim().split(/\r?\n/), n=Math.min(count,LIMIT), data=new Float32Array(n*STRIDE);let firstRaw={};
 const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
 for(let j=0;j<n;j++){const i=Math.floor(j*count/n), row=binary?null:ascii[i]?.trim().split(/\s+/);const val=k=>{const p=props[lookup[k]];return binary?dv[p.getter](start+i*offset+p.offset,format==='binary_little_endian'):Number(row?.[lookup[k]]);};let p=j*STRIDE;
  if(j===0)firstRaw=Object.fromEntries(props.map(x=>[x.name,val(x.name)]));
  const a=required.map(val);if(a.some(x=>!Number.isFinite(x)))throw Error('Nicht-endliche oder fehlende Vertex-Werte.');
  data.set(a.slice(0,3),p);data.set(a.slice(3,6).map(v=>Math.exp(clamp(v,-12,9))),p+3);
  let q=[a[7],a[8],a[9],a[6]],norm=Math.hypot(...q);data.set(norm>0?q.map(v=>v/norm):[0,0,0,1],p+6);
  data.set(a.slice(11,14).map(v=>clamp(.5+.28209479177*v,0,1)),p+10);data[p+13]=1/(1+Math.exp(-a[10]));
 }
 return {data,name,count,properties:props.map(p=>p.name),firstRaw,format};
}
