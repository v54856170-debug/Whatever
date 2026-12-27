// node render.js still DIR t t t...  |  node render.js part OUT.mp4 firstFrame lastFrame   (W,H via env)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http'),{spawn}=require('child_process');
const [mode,out,...a]=process.argv.slice(2),W=process.env.W||1920,H=process.env.H||1080,FPS=+(process.env.FPS||30);
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(__dirname,path.normalize(q.url.split('?')[0]));if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
  r.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.png')?'image/png':'text/html'});fs.createReadStream(f).pipe(r)});await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await br.newPage();
 p.on('pageerror',e=>{console.error('PAGE',e.message);process.exit(1)});p.on('console',m=>m.type()==='error'&&console.error(m.text()));
 await p.goto(`http://127.0.0.1:${srv.address().port}/${process.env.PAGE||'index'}.html?r=1&skin=${process.env.SKIN||""}&w=${W}&h=${H}`);await p.waitForFunction(()=>window.ok,null,{timeout:60000});
 const g=async t=>Buffer.from(await p.evaluate(t=>{render(t);return document.getElementById('out').toDataURL('image/jpeg',.95).split(',')[1]},t),'base64');
 if(mode==='still'){fs.mkdirSync(out,{recursive:true});const s=Date.now();for(const t of a)fs.writeFileSync(`${out}/${(+t).toFixed(2).padStart(5,'0')}.jpg`,await g(+t));console.log((Date.now()-s)/a.length,'ms/frame')}
 else{const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+FPS,'-c:v','mjpeg','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','18','-preset','fast','-threads','1',out],{stdio:['pipe','inherit','inherit']});
  for(let i=+a[0];i<+a[1];i++){if(!f.stdin.write(await g(i/FPS)))await new Promise(r=>f.stdin.once('drain',r));if(i%30==0)console.log(i)}f.stdin.end();console.log('done',await new Promise(r=>f.on('close',r)))}
 const ov=await p.evaluate(()=>window.over?over():null);if(ov&&ov.some(x=>x))console.log('POOL OVERFLOW',ov);await br.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
