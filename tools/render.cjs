// uso: node tools/render.cjs tema fps pastaFrames parte totalPartes
const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');
(async()=>{const [,,theme,fpsS,dir,part,parts]=process.argv,fps=+fpsS,port=9000+Math.floor(Math.random()*900);fs.mkdirSync(dir,{recursive:true});
const s=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{stdio:'ignore'});await new Promise(r=>setTimeout(r,1000));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});try{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e.message);process.exitCode=1});
await p.goto(`http://127.0.0.1:${port}/?theme=${theme}&t=0`);await p.waitForFunction('window.ready',null,{timeout:120000});const N=Math.round(await p.evaluate('window.duration')*fps);
for(let i=+part;i<N;i+=+parts){const f=`${dir}/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(f))continue;if(i>=+parts)await p.evaluate(t=>window.renderAt(t),(i-parts)/fps);await p.evaluate(t=>window.renderAt(t),i/fps);await p.screenshot({path:f,type:'jpeg',quality:95,timeout:120000});}
console.log('ok',part,N)}finally{await b.close();s.kill()}})();
