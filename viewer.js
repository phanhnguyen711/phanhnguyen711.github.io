import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {SparkRenderer,SplatMesh,PackedSplats} from '@sparkjsdev/spark';
export function createViewer(container){
 const scene=new THREE.Scene();scene.background=new THREE.Color('#101821');
 const camera=new THREE.PerspectiveCamera(52,1,.001,10000);
 const renderer=new THREE.WebGLRenderer({antialias:false});renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.6));container.appendChild(renderer.domElement);
 const spark=new SparkRenderer({renderer});scene.add(spark);
 const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;camera.position.set(3,2,4);controls.update();
 let mesh=null,serial=0,dead=false;
 const resize=()=>{const w=container.clientWidth,h=container.clientHeight;if(!w||!h)return;renderer.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();};const ro=new ResizeObserver(resize);ro.observe(container);resize();
 renderer.setAnimationLoop(()=>{controls.update();renderer.render(scene,camera);});
 function frame(data){if(!data.length)return;const box=new THREE.Box3(),v=new THREE.Vector3();for(let i=0;i<data.length;i+=14)box.expandByPoint(v.set(data[i],data[i+1],data[i+2]));const center=box.getCenter(new THREE.Vector3()),size=box.getSize(v).length()||1;controls.target.copy(center);camera.position.copy(center).add(new THREE.Vector3(.65,.35,1).normalize().multiplyScalar(size*1.35));camera.near=Math.max(.00001,size/10000);camera.far=size*100+10;camera.updateProjectionMatrix();controls.update();}
 async function setData(data,reframe=false){const ticket=++serial;if(reframe)frame(data);if(!data.length){if(mesh){scene.remove(mesh);mesh.dispose();mesh=null;}return;}
  const packed=new PackedSplats({maxSplats:data.length/14,construct:(p)=>{const center=new THREE.Vector3(),scale=new THREE.Vector3(),q=new THREE.Quaternion(),color=new THREE.Color();for(let i=0;i<data.length;i+=14){center.set(data[i],data[i+1],data[i+2]);scale.set(data[i+3],data[i+4],data[i+5]);q.set(data[i+6],data[i+7],data[i+8],data[i+9]);color.setRGB(data[i+10],data[i+11],data[i+12]);p.pushSplat(center,scale,q,data[i+13],color);}}});
  const next=new SplatMesh({packedSplats:packed});try{await next.initialized;}catch(e){next.dispose();throw e;}if(dead||ticket!==serial){next.dispose();return;}if(mesh){scene.remove(mesh);mesh.dispose();}mesh=next;scene.add(mesh);
 }
 return {setData,frame,dispose(){dead=true;serial++;ro.disconnect();renderer.setAnimationLoop(null);controls.dispose();if(mesh)mesh.dispose();spark.dispose?.();renderer.dispose();renderer.domElement.remove();}};
}
