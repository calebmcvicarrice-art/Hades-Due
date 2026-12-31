// The look of everything flat: the letters (font.js), the little drawn icons, the band of keys and the paper of the Great Scroll. No image files.
(function(){
// straight from memory, because some pages are not allowed to fetch data: links
const NAME='Almendra SC',raw=atob(window.FONT_DATA||''),u=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)u[i]=raw.charCodeAt(i);window.FONT_DATA=null;
window.FONT=window.FontFace&&u.length?new FontFace(NAME,u.buffer).load().then(f=>{document.fonts.add(f)}).catch(e=>console.warn('font',e)):Promise.resolve();
// how wide a word is, in ems
const pen=document.createElement('canvas').getContext('2d');let known={};window.FONT.then(()=>known={});
window.EMS=t=>{let w=0;for(const c of String(t)){if(known[c]===undefined){pen.font=`100px "${NAME}",serif`;known[c]=pen.measureText(c).width/100}w+=known[c]}return w||.5};
// the same letters on a canvas, thickened as much as on the page
window.LETTER=(g,t,x,y,size,col,o)=>{o=o||{};g.font=`${size}px "${NAME}",serif`;g.textAlign=o.align||'center';g.textBaseline='alphabetic';g.lineJoin='round';g.lineWidth=size*(o.thick||.024);g.strokeStyle=g.fillStyle=col;g.fillText(t,x,y);g.strokeText(t,x,y)};

// ---------- icons ----------
const svg=(d,box)=>`url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${box||'0 0 32 32'}">${d}</svg>`)}")`;
const shade=(a,b,c)=>`<defs><linearGradient id="a" x1="0" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="${a}"/><stop offset=".55" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient></defs>`;
let cog='';for(let k=0;k<8;k++){const a=k*Math.PI/4,p=(r,o)=>(16+Math.cos(a+o)*r).toFixed(1)+' '+(16+Math.sin(a+o)*r).toFixed(1);cog+=(k?'L':'M')+p(10.3,-.33)+'L'+p(14,-.19)+'L'+p(14,.19)+'L'+p(10.3,.33)}
const ICON={
 coin:'<defs><radialGradient id="a" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#fff0ae"/><stop offset=".45" stop-color="#f7c443"/><stop offset="1" stop-color="#a8691a"/></radialGradient></defs><circle cx="16" cy="16" r="14" fill="#3a1f06"/><circle cx="16" cy="16" r="12.7" fill="url(#a)"/><circle cx="16" cy="16" r="9.6" fill="none" stroke="#8a5412" stroke-width="1.3"/><path d="M11 21.4h3.6v-2c-1.7-.7-2.7-2.2-2.7-4.200 0-2.500 1.700-4.300 4.100-4.300s4.100 1.800 4.100 4.300c0 2-1 3.500-2.700 4.200v2H21" fill="none" stroke="#7a4710" stroke-width="2.200"/>',
 tooth:shade('#fffdf2','#efe3c2','#b79c68')+'<path d="M16 9C13.400 5.600 6.400 4.900 4.800 10c-1.200 4 .8 7.300 1.700 10.500C7.300 23.500 7.200 28.700 9.800 28.700c2.700 0 2.200-8.600 6.200-8.600s3.500 8.600 6.200 8.600c2.600 0 2.500-5.200 3.300-8.200.9-3.200 2.900-6.500 1.700-10.500C25.600 4.900 18.600 5.600 16 9z" fill="url(#a)" stroke="#2a1a0c" stroke-width="2" stroke-linejoin="round"/><path d="M8.200 11.200c.8-2.200 3-2.600 4.700-1.700" fill="none" stroke="#fff" stroke-width="1.800" stroke-linecap="round"/>',
 luck:shade('#fbf3da','#e2cf9f','#a5864e')+'<path d="M9.200 4.800C5 4.200 3 8 5 11.200c1.300 2 1.500 3 1.100 4.900-.4 1.900-2.500 4-2 7 .6 3.600 5 5.300 8 3.300 2.200-1.500 5.200-1.500 7.500 0 3 2 7.500.4 8.100-3.200.5-3-1.500-5-2-7-.4-1.900-.1-3 1.200-5 2-3.200 0-7-4.200-6.500-2.300.3-3.900 2-6.700 2s-4.500-1.600-6.800-1.900z" fill="url(#a)" stroke="#2a1a0c" stroke-width="2" stroke-linejoin="round"/><ellipse cx="16" cy="15.600" rx="4.500" ry="3.300" fill="#8d6f3c" opacity=".55"/><path d="M7.500 7.800c.8-.8 2-.8 3.200-.1" fill="none" stroke="#fff" stroke-width="1.500" stroke-linecap="round"/>',
 gear:shade('#ffe9a4','#eab040','#9a6114')+`<path fill-rule="evenodd" d="${cog}zM16 11.200a4.800 4.800 0 1 0 0 9.600a4.800 4.800 0 1 0 0-9.600z" fill="url(#a)" stroke="#2a1606" stroke-width="1.600" stroke-linejoin="round"/>`};
const root=document.documentElement.style;for(const k in ICON)root.setProperty('--i-'+k,svg(ICON[k]));
// the band of keys along the top and bottom of a full page
root.setProperty('--key',svg('<rect width="32" height="20" fill="#93431f"/><path d="M0 1.200h32M0 18.800h32" stroke="#e2a24c" stroke-width="1.200"/><path d="M0 14.800h26V5.200H7v6.400h13V8.600h-8.500M26 14.800h6" fill="none" stroke="#1a0c04" stroke-width="2"/>','0 0 32 20'));

// ---------- old paper ----------
{const n=256,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d'),d=g.createImageData(n,n),R=Float32Array.from({length:4096},(_,k)=>{const a=Math.sin(k*91.7+2.1)*43758.5453;return a-Math.floor(a)});
 // soft noise that repeats every 256 pixels
 const at=(x,y,w)=>{const s=n/w,a=Math.floor(x/s),b=Math.floor(y/s);let p=x/s-a,q=y/s-b;p*=p*(3-2*p);q*=q*(3-2*q);const v=(i,j)=>R[((i%w+w)%w)*61+((j%w+w)%w)*17+w&4095];return(v(a,b)*(1-p)+v(a+1,b)*p)*(1-q)+(v(a,b+1)*(1-p)+v(a+1,b+1)*p)*q};
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const m=at(x,y,4)*.45+at(x,y,9)*.30+at(x,y,23)*.25,fib=at(x*.5,y*4,64)*.5+at(x,y,97)*.5,l=.80+m*.24+(fib-.5)*.10-(m<.33?(.33-m)*.7:0),k=(y*n+x)*4;d.data[k]=226*l;d.data[k+1]=194*l*(.97+m*.05);d.data[k+2]=138*l*(.90+m*.16);d.data[k+3]=255}
 g.putImageData(d,0,0);root.setProperty('--paper',`url(${c.toDataURL('image/jpeg',.86)})`)}
})();
