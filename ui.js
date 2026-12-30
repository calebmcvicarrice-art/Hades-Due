// Pixel-art UI skin: our own 5x7 font, carved frames and icons. No image or font files.
(function(){
// each glyph: 7 rows, 5 bits wide, written in base 32
const F={A:'ehhvhhh',B:'uhhuhhu',C:'ehggghe',D:'uhhhhhu',E:'vgguggv',F:'vgguggg',G:'ehgnhhf',H:'hhhvhhh',I:'e44444e',J:'72222ic',K:'hikokih',L:'ggggggv',M:'hrllhhh',N:'hhpljhh',O:'ehhhhhe',P:'uhhuggg',Q:'ehhhlid',R:'uhhukih',S:'fgge11u',T:'v444444',U:'hhhhhhe',V:'hhhhha4',W:'hhhllla',X:'hha4ahh',Y:'hha4444',Z:'v1248gv',
0:'ehjlphe',1:'4c4444e',2:'eh1248v',3:'v2421he',4:'26aiv22',5:'vgu11he',6:'68guhhe',7:'v124888',8:'ehhehhe',9:'ehhf12c',
'.':'00000cc',',':'0000c48',':':'0cc0cc0','!':'4444404','?':'eh12404',"'":'4480000','-':'000v000','+':'044v440','/':'0012480','(':'2488842',')':'8422248','%':'op248j3','·':'000cc00','&':'ci58lid','×':'0ha4ah0','<':'248g842','>':'8421248'};
window.GLYPHS=F; // the sign on the machine uses the same letters
let cache={},held=0;
function word(w){
 if(++held>900){held=0;cache={}} // winnings that count up make a lot of numbers
 if(cache[w])return cache[w];
 let d='',x=0;
 for(const ch of w.toUpperCase()){const g=F[ch]||F['?'],narrow='.,:!\''.includes(ch);
  for(let y=0;y<7;y++){const row=parseInt(g[y],32);for(let b=0;b<5;b++)if(row&(16>>b))d+=`M${x+b-(narrow?1:0)} ${y}h1v1h-1z`}
  x+=narrow?4:6}
 const n=Math.max(1,x-1);
 return cache[w]=`<svg viewBox="0 0 ${n} 7" style="width:${(n/7).toFixed(3)}em"><path d="${d}"/></svg>`}
function convert(node){
 const s=node.nodeValue;if(!s.trim())return;
 const span=document.createElement('span');span.className='px';span.setAttribute('aria-label',s);
 span.innerHTML=s.split(/(\s+)/).map(p=>!p?'':/^\s+$/.test(p)?' ':word(p)).join('');
 node.replaceWith(span)}
function walk(n){
 if(n.nodeType===3)return convert(n);
 if(n.nodeType!==1||/^(SCRIPT|STYLE|SVG|CANVAS)$/i.test(n.nodeName)||n.classList.contains('px'))return;
 [...n.childNodes].forEach(walk)}

// ---------- carved frames, drawn pixel by pixel ----------
function art(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),r=(col,x,y,a,b)=>{g.fillStyle=col;g.fillRect(x,y,a,b)};draw(r);return `url(${c.toDataURL()})`}
function frame(face,speck,rimL,rimM,rimD,stud){return art(24,24,r=>{
 r('#0a0604',1,0,22,24);r('#0a0604',0,1,24,22);
 r(rimM,1,1,22,22);r(rimL,1,1,22,1);r(rimL,1,1,1,22);r(rimD,1,22,22,1);r(rimD,22,1,1,22);
 r('#0a0604',3,3,18,18);r(face,4,4,16,16);
 for(let i=0;i<26;i++)r(speck,4+(i*7+i*i*3)%16,4+(i*11+i*i)%16,1,1);
 [[2,2],[19,2],[2,19],[19,19]].forEach(([x,y])=>{r('#0a0604',x-1,y-1,5,5);r(stud,x,y,3,3);r(rimL,x,y,2,1);r(rimD,x+1,y+2,2,1)})})}
const root=document.documentElement.style;
root.setProperty('--stone',frame('#231a15','#2f241d','#d9a449','#96691f','#5a3c10','#b8862e'));
root.setProperty('--clay',frame('#b4572a','#c4672f','#f0a868','#3a1c0c','#190c05','#e2b255'));
root.setProperty('--gold',frame('#c8912e','#e0ae48','#ffe9a8','#a06f1c','#563808','#fff0b8'));
root.setProperty('--key',art(16,10,r=>{const i='#190c05';r('#b4572a',0,0,16,10);r(i,0,0,16,1);r(i,0,9,16,1);[[0,7,13,1],[12,2,1,6],[3,2,10,1],[3,2,1,4],[3,5,6,1],[8,4,1,2],[0,7,1,1]].forEach(a=>r(i,...a))}));

// ---------- icons ----------
const ICON={
 coin:['..####..','.#ooo+#.','#oo##o+#','#o#oo#o#','#o#oo#o#','#oo##oo#','.#oooo#.','..####..'],
 tooth:['.##.##..','#ww#ww#.','#wwwwws#','#wwwwws#','.#wwws#.','.#ws#s#.','.#w#.#s#','..#...#.'],
 hades:['#......#','##.##.##','#.####.#','.######.','.#e##e#.','.######.','..#ww#..','...##...'],
 reels:['########','#oooooo#','#o#o#o##','#+#+#+##','#o#o#o##','#oooooo#','########','.##..##.'],
 pillar:['########','.######.','..o+o+..','..o+o+..','..o+o+..','..o+o+..','.######.','########'],
 luck:['.##..##.','#ww##ww#','#wwwwws#','.#wwws#.','.#wwws#.','#wwwwws#','#ws##ss#','.##..##.'],
 gear:['...##...','.#o##o#.','.oooooo.','#oo##oo#','#+o##o+#','.+oooo+.','.#+##+#.','...##...']};
const COL={'#':'#190c05',o:'#ffd35c','+':'#b07a1c',w:'#f4ead0',s:'#b4a684',e:'#3dffa0'};
const icons={};
for(const k in ICON)icons[k]=art(8,8,r=>ICON[k].forEach((row,y)=>[...row].forEach((ch,x)=>{if(COL[ch])r(COL[ch],x,y,1,1)})));
for(const k in icons)root.setProperty('--i-'+k,icons[k]);

walk(document.body);
new MutationObserver(list=>list.forEach(m=>{if(m.type==='characterData')walk(m.target);else m.addedNodes.forEach(walk)})).observe(document.body,{subtree:true,childList:true,characterData:true});
})();
