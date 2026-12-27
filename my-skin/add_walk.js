// Opens a .bbmodel in Blockbench, adds a looping "10_walk" animation, saves it and exports a GLB.
// BB=/path/to/blockbench node add_walk.js in.bbmodel out.bbmodel out.glb [shot.png]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
const [inp,outB,outG,shot]=process.argv.slice(2),BB=process.env.BB,MIME={'.js':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json','.png':'image/png','.svg':'image/svg+xml','.woff2':'font/woff2','.ttf':'font/ttf'};
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(BB,path.normalize(decodeURIComponent(q.url.split('?')[0]))).replace(/\/$/,'/index.html');if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':MIME[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await br.newPage({viewport:{width:1600,height:900}});
 const base=`http://127.0.0.1:${srv.address().port}/`;await p.route('**/*',r=>/^(blob|data):/.test(r.request().url())||r.request().url().startsWith(base)?r.continue():r.abort());
 await p.goto(base+'index.html');await p.waitForFunction(()=>window.Blockbench&&window.Formats?.free&&window.Codecs?.gltf,null,{timeout:60000});await p.waitForTimeout(1500);
 const out=await p.evaluate(async({txt})=>{
  Codecs.project.load(JSON.parse(txt),{path:'model.bbmodel',name:'model.bbmodel',content:txt});await new Promise(r=>setTimeout(r,1500));
  const before=Animation.all.length,G=n=>Group.all.find(g=>g.name===n);
  const an=new Animation({name:'10_walk',loop:'loop',length:1,snapping:24}).add(false);an.select();
  const key=(b,ch,rows,ip)=>{const a=an.getBoneAnimator(G(b));rows.forEach(([t,x,y,z])=>a.addKeyframe({channel:ch,time:t,interpolation:ip,data_points:[{x:String(x),y:String(y),z:String(z)}]}))};
  const Q=[0,.125,.25,.375,.5,.625,.75,.875,1],s=t=>Math.sin(t*2*Math.PI),r3=v=>+v.toFixed(3),LEG=31,ARM=34;
  const swing=(b,A,z=0)=>key(b,'rotation',Q.map(t=>[t,r3(A*s(t)),0,z]),'catmullrom');
  swing('RightThigh',LEG);swing('LeftThigh',-LEG);swing('RightArm',-ARM,-2);swing('LeftArm',ARM,2);
  for(const b of['Torso','RightForearm','LeftForearm','RightShin','LeftShin'])key(b,'rotation',[[0,0,0,0]],'linear');
  key('Head','rotation',Q.map(t=>[t,r3(1+1*s(2*t+.1)),0,0]),'catmullrom');
  // hips follow the stiff legs so the lower shoe always sits on the floor (12 px leg, 4 px deep shoe)
  const F=[];for(let i=0;i<=24;i++)F.push(i/24);const dy=t=>{const a=Math.abs(LEG*s(t))*Math.PI/180;return r3(12*Math.cos(a)+2*Math.sin(a)-12)};
  key('Root','position',F.map(t=>[r3(t),0,dy(t),0]),'linear');key('Root','rotation',[[0,0,0,0]],'linear');
  Modes.options.animate.select();an.select();
  const low=[];for(let i=0;i<24;i++){Timeline.setTime(i/24);Animator.preview();scene.updateMatrixWorld(true);let m=99;for(const c of Cube.all)if(/Shin_skin/.test(c.name)){const P=c.mesh.geometry.attributes.position;for(let j=0;j<P.count;j++)m=Math.min(m,new THREE.Vector3().fromBufferAttribute(P,j).applyMatrix4(c.mesh.matrixWorld).y)}low.push(m)}
  Timeline.setTime(0);Animator.preview();
  const bb=Codecs.project.compile({compressed:false});
  // export only the walk
  const keep=Animation.all.slice();Animation.all.forEach(a=>a!==an&&(a.__x=1));const rest=keep.filter(a=>a!==an);rest.forEach(a=>Animation.all.remove(a));
  let g=await Codecs.gltf.compile({encoding:'binary',scale:16,embed_textures:true,animations:true,armature:false});rest.reverse().forEach(a=>Animation.all.unshift(a));
  if(typeof g==='string')g=new TextEncoder().encode(g);const u=new Uint8Array(g);let z='';for(let i=0;i<u.length;i+=8192)z+=String.fromCharCode(...u.subarray(i,i+8192));
  return{bb:typeof bb==='string'?bb:JSON.stringify(bb),g:btoa(z),before,after:Animation.all.length,cubes:Cube.all.length,low:[Math.min(...low),Math.max(...low)]}},{txt:fs.readFileSync(inp,'utf8')});
 fs.writeFileSync(outB,out.bb);fs.writeFileSync(outG,Buffer.from(out.g,'base64'));console.log('cubes',out.cubes,'animations',out.before,'->',out.after,'shoe low point over cycle',out.low);
 if(shot){await p.evaluate(()=>{Timeline.setTime(.25);Animator.preview();Preview.selected.loadAnglePreset({position:[34,26,-50],target:[0,16,0],projection:'perspective'})});await p.waitForTimeout(700);await p.screenshot({path:shot})}
 await br.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
