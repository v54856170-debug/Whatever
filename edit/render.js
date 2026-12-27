// node render.js still out_dir beat beat ...   |   node render.js video out.mp4 audio.wav
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');
const FPS=60,N=900,WORKERS=4,[mode,out,...rest]=process.argv.slice(2);
(async()=>{
  const br=await chromium.launch({args:['--allow-file-access-from-files']});
  const open=async()=>{const p=await br.newPage({viewport:{width:540,height:960}});p.on('pageerror',e=>console.error('PAGE',e.message));
    await p.goto('file://'+path.join(__dirname,'scene.html')+'#r');await p.evaluate(()=>window.ready);return p};
  const grab=async(p,t)=>Buffer.from(await p.evaluate(t=>{render(t);return cv.toDataURL('image/jpeg',.96).split(',')[1]},t),'base64');
  if(mode==='still'){fs.mkdirSync(out,{recursive:true});const p=await open();for(const b of rest)fs.writeFileSync(`${out}/b${(+b).toFixed(2).padStart(5,'0')}.jpg`,await grab(p,b*60/128))}
  else{
    const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+FPS,'-c:v','mjpeg','-i','-','-i',rest[0],
      '-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
      '-c:v','libx264','-crf','22','-maxrate','14M','-bufsize','20M','-preset','medium','-c:a','aac','-b:a','256k','-t','15','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
    const ps=await Promise.all(Array.from({length:WORKERS},open));
    for(let i=0;i<N;i+=WORKERS){const fr=await Promise.all(ps.map((p,k)=>i+k<N?grab(p,(i+k)/FPS):null));
      for(const f of fr)if(f&&!ff.stdin.write(f))await new Promise(r=>ff.stdin.once('drain',r));if(i%120==0)console.log(i)}
    ff.stdin.end();const c=await new Promise(r=>ff.on('close',r));console.log('ffmpeg',c)}
  await br.close()})();
