// Builds Marlo inside Blockbench (web build) and saves marlo.bbmodel + marlo.glb.  BB=/path/to/blockbench node build.js [screenshotDir]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
const BB=process.env.BB,shots=process.argv[2],MIME={'.js':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json','.png':'image/png','.svg':'image/svg+xml','.woff2':'font/woff2','.ttf':'font/ttf'};
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(BB,path.normalize(decodeURIComponent(q.url.split('?')[0]))).replace(/\/$/,'/index.html');if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':MIME[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await br.newPage({viewport:{width:1600,height:900}});p.on('pageerror',e=>console.error('PAGE',e.message.slice(0,200)));
 const base=`http://127.0.0.1:${srv.address().port}/`;await p.route('**/*',r=>/^(blob|data):/.test(r.request().url())||r.request().url().startsWith(base)?r.continue():r.abort());
 await p.goto(base+'index.html',{waitUntil:'load'});await p.waitForFunction(()=>window.Blockbench&&Blockbench.setup_successful!==false&&window.Formats?.free&&window.Codecs?.gltf,null,{timeout:60000});await p.waitForTimeout(1500);
 const D=JSON.parse(fs.readFileSync(__dirname+'/design.json')),url=f=>'data:image/png;base64,'+fs.readFileSync(__dirname+'/'+f).toString('base64');
 const out=await p.evaluate(async({D,A,B})=>{
  newProject(Formats.free);Project.name='Marlo';Project.model_identifier='marlo';Project.texture_width=Project.texture_height=D.size;Project.box_uv=true;
  const T=(n,u)=>{const t=new Texture({name:n}).fromDataURL(u).add(false);t.uv_width=t.uv_height=D.size;return t};const main=T('marlo.png',A),white=T('blank.png',B);await new Promise(r=>setTimeout(r,500));
  const G={};for(const b of D.bones){const g=new Group({name:b.name,origin:b.o});g.addTo(b.parent?G[b.parent]:'root').init();G[b.name]=g}
  for(const k of D.cubes){const cu=new Cube({name:k.name,from:k.f,to:k.t,origin:k.o,rotation:k.r,box_uv:true,uv_offset:k.uv,autouv:0}).addTo(G[k.bone]).init();cu.applyTexture(main,true)}
  Canvas.updateAll();
  const an=new Animation({name:'walk',loop:'loop',length:1,snapping:24}).add(false);an.select();
  const key=(b,ch,rows,ip='catmullrom')=>{const a=an.getBoneAnimator(G[b]);rows.forEach(([t,x,y,z])=>a.addKeyframe({channel:ch,time:t,interpolation:ip,data_points:[{x:String(x),y:String(y),z:String(z)}]}))};
  const Q=[0,.125,.25,.375,.5,.625,.75,.875,1],s=t=>Math.sin(t*2*Math.PI),rd=v=>+v.toFixed(3),LEG=32,ARM=36;
  const swing=(b,A,ph=0,z=0)=>key(b,'rotation',Q.map(t=>[t,rd(A*s(t+ph)),0,z]));
  swing('leg_right',LEG);swing('leg_left',-LEG);swing('arm_right',-ARM,0,-2.5);swing('arm_left',ARM,0,2.5);
  // stiff legs: drop the hips so the lower foot always meets the floor
  const drop=t=>{let low=99;for(const d of[1,-1]){const a=d*LEG*s(t)*Math.PI/180;for(const z of[-3.5,2.5])low=Math.min(low,11-(11*Math.cos(a)-Math.abs(0)-z*Math.sin(a)*-1))}return low};
  const fine=[];for(let i=0;i<=24;i++)fine.push(i/24);const dy=t=>{let m=1e9;for(const d of[1,-1]){const a=d*LEG*s(t)*Math.PI/180;for(const z of[-3.5,2.5]){const y=-11*Math.cos(a)+z*Math.sin(a);m=Math.min(m,y)}}return rd(-m-11)};
  // sign check is done on the real mesh below; both toe signs are symmetric over the cycle
  for(const b of['body','leg_right','leg_left'])key(b,'position',fine.map(t=>[rd(t),0,dy(t),0]),'linear');
  key('head','rotation',Q.map(t=>[t,rd(1.2*s(2*t+.1)),0,0]));key('pack','rotation',Q.map(t=>[t,rd(-3+2.5*s(2*t+.3)),0,rd(1.5*s(t+.1))]));key('tuft','rotation',Q.map(t=>[t,rd(4*s(2*t+.35)),0,0]));
  Modes.options.animate.select();an.select();
  // lowest point of the real meshes over the cycle
  const low=[];for(let i=0;i<24;i++){Timeline.setTime(i/24);Animator.preview();scene.updateMatrixWorld(true);const bx=new THREE.Box3();for(const c of Cube.all)if(/boot/.test(c.name)){c.mesh.geometry.computeBoundingBox();const P=c.mesh.geometry.attributes.position;for(let j=0;j<P.count;j++)bx.expandByPoint(new THREE.Vector3().fromBufferAttribute(P,j).applyMatrix4(c.mesh.matrixWorld))}low.push(+bx.min.y.toFixed(3))}
  Timeline.setTime(0);Animator.preview();
  const bb=Codecs.project.compile({compressed:false}),glb={};
  for(const[n,t]of[['marlo',main],['blank',white]]){Cube.all.forEach(c=>c.applyTexture(t,true));Canvas.updateAll();let r=await Codecs.gltf.compile({encoding:'binary',scale:16,embed_textures:true,animations:true,armature:false});if(typeof r==='string')r=new TextEncoder().encode(r);let s='';const u=new Uint8Array(r);for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));glb[n]=btoa(s)}
  Cube.all.forEach(c=>c.applyTexture(main,true));Canvas.updateAll();
  return{ver:Blockbench.version,bb:typeof bb==='string'?bb:JSON.stringify(bb),glb,low,cubes:Cube.all.length,anims:Animation.all.length}},{D,A:url('marlo.png'),B:url('blank.png')});
 fs.writeFileSync(__dirname+'/marlo.bbmodel',out.bb);for(const n in out.glb)fs.writeFileSync(`${__dirname}/${n}.glb`,Buffer.from(out.glb[n],'base64'));
 console.log('Blockbench',out.ver,'cubes',out.cubes,'animations',out.anims,'boot low point',Math.min(...out.low),Math.max(...out.low));
 if(shots){await p.evaluate(()=>{Timeline.setTime(.25);Animator.preview();const v=Preview.selected;v.loadAnglePreset({position:[-34,26,-52],target:[0,15,0],projection:'perspective'})});await p.waitForTimeout(700);await p.screenshot({path:shots+'/ui.png'})}
 await br.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
