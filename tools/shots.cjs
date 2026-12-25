// uso: node tools/shots.cjs tema t1,t2,... prefixo
const port=8100+Math.floor(Math.random()*800);const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const [,,theme,ts,out]=process.argv;const s=spawn('python3',['-m','http.server',String(port),'--bind','127.0.0.1'],{stdio:'ignore'});await new Promise(r=>setTimeout(r,800));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>['error','warning'].includes(m.type())&&!/GPU stall/.test(m.text())&&console.log(m.text().slice(0,1500)));p.on('pageerror',e=>console.log('ERR',e.message));
try{const L=ts.split(',');await p.goto(`http://127.0.0.1:${port}/?theme=${theme}&t=${L[0]}`);await p.waitForFunction('window.ready',null,{timeout:120000});
for(const t of L){await p.evaluate(t=>window.renderAt(t),+t);await p.screenshot({path:`${out}-${t}.png`,timeout:120000});console.log(t)}}finally{await b.close();s.kill()}})();
