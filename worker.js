let runtime;
async function init(){
 if(!runtime){runtime=(async()=>{importScripts('https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js');const py=await loadPyodide({indexURL:'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'});await py.loadPackage('numpy');const response=await fetch('./lab.py');if(!response.ok)throw Error('lab.py fehlt');await py.runPythonAsync(await response.text());return py;})();}
 return runtime;
}
self.onmessage=async({data:m})=>{try{const py=await init();if(m.type==='init'){postMessage({type:'ready'});return;}
 py.globals.set('input_buffer',new Float32Array(m.buffer));py.globals.set('info_json',JSON.stringify(m.info));py.globals.set('task_index',m.task);py.globals.set('student_source',m.code);
 await py.runPythonAsync('output, metadata = run_lab(input_buffer, info_json, task_index, student_source)');
 const metadata=JSON.parse(py.globals.get('metadata')), arr=py.globals.get('output');let view=null,copy;try{if(py.runPython('output.size')===0)copy=new Float32Array();else{view=arr.getBuffer('f32');copy=new Float32Array(view.data);}}finally{view?.release();arr.destroy();}
 postMessage({type:'result',id:m.id,buffer:copy.buffer,meta:metadata},[copy.buffer]);
 }catch(e){postMessage({type:'error',id:m.id,message:String(e)});}};
