// Takes a small picture of every relic and writes them to relics.js, one sheet for all of them.
//   node tools/thumbs.js      then open http://localhost:8767/ in a browser and wait until it says it is done
const http=require('http'),fs=require('fs'),path=require('path'),ROOT=path.dirname(__dirname),L=require(path.join(ROOT,'logic.js'));
const TYPE={'.html':'text/html','.js':'text/javascript'};
http.createServer((q,a)=>{
 if(q.method==='POST'&&q.url==='/save'){const l=[];q.on('data',d=>l.push(d)).on('end',()=>{const s=JSON.parse(Buffer.concat(l));fs.writeFileSync(path.join(ROOT,'relics.js'),`// written by tools/thumbs.js: one small picture of every relic, for the Great Scroll, the storage jar and the end of a run\nwindow.RELIC_PICS=${JSON.stringify(s)};\n`);console.log('SAVED '+s.order.length+' pictures, '+Math.round(s.src.length/1024)+' KB');a.end('ok')});return}
 let f=decodeURIComponent(q.url.split('?')[0]);if(f==='/')f='/tools/thumbs.html';
 if(f==='/order.js'){a.setHeader('content-type','text/javascript');return a.end('window.ORDER='+JSON.stringify([...L.R.map(r=>r[0]),...L.FUSED.map(f=>f[0])]))}
 const p=path.join(ROOT,f);if(!p.startsWith(ROOT)||!fs.existsSync(p)){a.statusCode=404;return a.end()}
 let b=fs.readFileSync(p);a.setHeader('content-type',(TYPE[path.extname(p)]||'application/octet-stream')+';charset=utf-8');a.setHeader('cache-control','no-store');
 // the game's own loader, without the part that loads everything and starts the game
 if(f==='/boot.js'){const s=b.toString(),i=s.indexOf('(async()=>{say(0)');b=s.slice(0,i)+"window.LOAD=async n=>{await file('models/'+n+'.js');await unpack(n,raw[n]);delete raw[n]}})();"}
 a.end(b)}).listen(8767,'127.0.0.1',()=>console.log('open http://localhost:8767/'));
