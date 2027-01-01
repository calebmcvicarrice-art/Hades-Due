// The ones Hades sends after you, painted the way Greek potters did it: black figures on clay, details scratched through to the clay, women's skin in white, a little wine red.
// Drawn in a circle of radius 100 around 0,0. Run  node tools/vase.js  and open http://localhost:8767/ to look at them. That page also puts them into sprites.js as foe_<name>
const V={BLACK:'#16100d',CLAY:'#d9793a',WHITE:'#efe2c6',RED:'#8c2f24'};
V.pen=g=>({
 fill:(d,c=V.BLACK)=>{g.fillStyle=c;g.fill(new Path2D(d))},
 // cut: a scratched line. back: the same in black, on white skin
 cut:(d,w=1.1,c=V.CLAY)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.stroke(new Path2D(d))},
 at:(x,y,k,r,f,flip)=>{g.save();g.translate(x,y);g.rotate(r||0);g.scale(flip?-k:k,k);f();g.restore()},
 dot:(x,y,r,c)=>{g.fillStyle=c||V.CLAY;g.beginPath();g.arc(x,y,r,0,7);g.fill()}});
// a wing in the old style: a band of scales, then long feathers that curl up at the tip. Root at 0,0, it sweeps up and to the left
V.wing=(g,n=8,long=78,red=1)=>{const p=V.pen(g);for(let k=n-1;k>=0;k--){const t=k/(n-1),a=-2.05-t*1.02,l=long*(1-.34*t),c=Math.cos(a),s=Math.sin(a),x0=-10-t*10,y0=-10+t*20,x1=x0+c*l,y1=y0+s*l,nx=-s,ny=c,w=7.2;
  const d=`M${x0-nx*w} ${y0-ny*w}Q${x0+c*l*.6-nx*w*1.3} ${y0+s*l*.6-ny*w*1.3} ${x1+nx*9} ${y1+ny*9}Q${x1+nx*3-c*7} ${y1+ny*3-s*7} ${x0+c*l*.66+nx*w} ${y0+s*l*.66+ny*w}L${x0+nx*w} ${y0+ny*w}Z`;p.fill(d,red&&k%3===1?V.RED:V.BLACK);p.cut(d,1)}
 p.fill('M6 8C-6 -14 -18 -20 -28 -16C-36 -8 -36 8 -30 18C-18 24 -2 20 6 8Z');p.cut('M6 8C-6 -14 -18 -20 -28 -16C-36 -8 -36 8 -30 18C-18 24 -2 20 6 8Z',1.3);for(let r=0;r<4;r++)for(let k=0;k<5-r%2;k++)p.cut(`M${-26+r*7} ${-9+k*6+r%2*3}q5 1 5 5`,.9)};
// a snake's head and neck from 0,0 to the upper right
V.snake=(g,l=30,c=V.BLACK)=>{const p=V.pen(g);g.strokeStyle=c;g.lineWidth=4.6;g.lineCap='round';const d=`M0 0C${l*.3} ${-l*.1} ${l*.2} ${-l*.5} ${l*.5} ${-l*.5}C${l*.8} ${-l*.5} ${l*.6} ${-l*.9} ${l} ${-l*.86}`;g.stroke(new Path2D(d));p.cut(d,.8);
 p.fill(`M${l-3} ${-l*.86-4}C${l+3} ${-l*.86-7} ${l+10} ${-l*.86-3} ${l+12} ${-l*.86+1}C${l+8} ${-l*.86+4} ${l+1} ${-l*.86+4.5} ${l-3} ${-l*.86+3}Z`,c);p.dot(l+4,-l*.86-1.6,1.1);p.cut(`M${l+12} ${-l*.86+1}l6 -1m-2 .3l4 -3m-4 3l4 2.6`,.9,V.RED)};
// a man's or a woman's face from the side, looking right, about 100 tall. o: skin, nose 0 straight to 1 hooked, shut eye
V.face=(g,o={})=>{const p=V.pen(g),h=o.nose||0,sk=o.skin||V.BLACK,ln=o.skin?V.BLACK:V.CLAY;
 p.fill(`M-16 -44C6 -52 24 -46 29 -32C31 -26 31 -22 32 -18C${36+h*6} ${-12} ${43+h*5} ${-4+h*2} ${47+h*2} ${4+h*6}C${47} ${8+h*6} 42 ${9+h*3} 38 9C39 12 42 13 42.500 16C42 18.500 39 19 37 19.500C40 20.500 41.500 23 40 26C38 28 36 28 35.500 30C38 34 38 40 33 44C26 49 14 47 6 42C0 50 0 60 8 74L-44 78C-32 62 -30 42 -30 20Z`,sk);if(o.skin)p.cut('M6 42C0 50 0 60 8 74',1.2,ln);
 if(o.line!==false)p.cut(`M29 -32C31 -26 31 -22 32 -18C${36+h*6} ${-12} ${43+h*5} ${-4+h*2} ${47+h*2} ${4+h*6}C${47} ${8+h*6} 42 ${9+h*3} 38 9C39 12 42 13 42.500 16C42 18.500 39 19 37 19.500C40 20.500 41.500 23 40 26C38 28 36 28 35.500 30C38 34 38 40 33 44C26 49 14 47 6 42`,o.skin?1.4:0,ln);
 p.cut('M37 19.500L27 19',1.3,ln);p.cut(`M${41+h*2} ${6+h*3}C37 3 35 5 35.500 9`,1,ln);
 if(o.shut){p.cut('M10 -9C15 -4 23 -4 28 -9',1.7,ln);for(const[x,y]of[[12,-6.800],[16,-5],[20,-4.800],[24,-6]])p.cut(`M${x} ${y}l${(x-18)*.16} 4`,1,ln)}
 else if(o.skin){p.fill('M8 -9C14 -16 23 -16 29 -9C23 -5 14 -5 8 -9Z',V.BLACK);p.fill('M11 -9.200C15 -13.500 22 -13.500 26 -9.200C22 -6.800 15 -6.800 11 -9.200Z',V.WHITE);p.dot(19,-9.800,3.300,o.iris||V.BLACK);p.dot(19,-9.800,1.500,V.BLACK)}
 else{p.dot(18,-9,6.400,V.CLAY);p.dot(18,-9,5,V.BLACK);p.dot(18,-9,3.300,o.iris||V.CLAY);p.dot(18,-9,1.600,V.BLACK);p.cut('M8 -8L12 -9M24 -9L29 -11',1.300,V.CLAY)}
 p.cut(o.cross?'M6 -19C14 -24 22 -21 30 -14':'M6 -17C13 -23 23 -23 30 -18',1.700,ln);
 p.cut('M-8 -4C-14 -8 -16 2 -10 5C-8 9 -5 7 -6 3M-9 0C-11 0 -11 3 -9 3',1.200,ln)};
// a beard that runs to a point, combed
V.beard=(g,o={})=>{const p=V.pen(g),l=o.long||30,x=o.at||30,d=`M37 12C33 12 28 13 24 17C14 14 4 8 -2 0L-10 6C-10 22 -4 40 10 ${44+l*.3}C18 ${44+l*.7} ${x-4} ${44+l} ${x+6} ${46+l}C${x+10} ${44+l*.6} 42 40 42 30C38 29 34 27 33 24C36 23 40 22 41 19Z`;p.fill(d,o.c||V.BLACK);p.cut(d,1.100);
 for(let k=0;k<7;k++){const t=k/6;p.cut(`M${-4+t*34} ${10+t*13}C${-2+t*32} ${28+t*6} ${6+t*26} ${38+l*.3} ${14+t*(x-8)} ${42+l*(.45+.4*t)}`,.900)}p.cut('M39 13C33 14 27 16 24 21C22 25 24 29 27 31',1.300)};
const FOES={
charon(g){const p=V.pen(g);
 // his boat, its stern curling up behind him, and the black water
 p.fill('M-96 30C-84 24 -76 6 -84 -18C-92 -22 -90 -34 -80 -34C-68 -32 -66 -14 -68 2C-66 26 -52 44 -20 50L96 52L96 74L-96 74Z');p.cut('M-82 -28C-76 -28 -74 -10 -76 4C-74 30 -56 50 -20 56L96 58',1.200);p.cut('M-62 46C-50 56 -36 62 -18 63L96 65',1);for(let k=0;k<8;k++)p.cut(`M${-30+k*15} 52l4 5`,.9);p.dot(-58,34,5);p.dot(-58,34,2.6,V.BLACK);
 // the long oar
 g.save();g.translate(52,0);g.rotate(.20);p.fill('M-2.600 -104L2.600 -104L2.600 104L-2.600 104Z');p.cut('M-2.600 -104L-2.600 104M2.600 -104L2.600 104',.900);g.restore();
 // cloak
 p.fill('M-62 62C-58 28 -46 8 -26 2L10 6C26 14 36 34 40 62Z',V.RED);p.cut('M-62 62C-58 28 -46 8 -26 2M10 6C26 14 36 34 40 62',1.300);for(const[a,b]of[[-46,-30],[-32,-18],[-18,-6],[-4,6],[10,16],[22,22]])p.cut(`M${a} 62C${a+2} 42 ${b-2} 24 ${b} 10`,1);
 p.at(-10,-34,.86,-.04,()=>{V.face(g,{nose:1,iris:'#f0d050',cross:1});V.beard(g,{long:34,at:30});
  p.fill('M-34 20C-44 0 -42 -22 -30 -34L-8 -30C-14 -14 -16 2 -20 22Z');for(let k=0;k<4;k++)p.cut(`M${-34+k*5} ${18-k*2}C${-40+k*6} 0 ${-38+k*6} -18 ${-28+k*6} -30`,1);
  // felt cap
  p.fill('M-44 -26C-36 -52 -14 -84 4 -88C16 -74 30 -46 36 -28C14 -36 -16 -36 -44 -26Z');p.cut('M-44 -26C-16 -36 14 -36 36 -28',2);p.cut('M-40 -33C-14 -43 14 -43 33 -35',1);p.cut('M-18 -46C-10 -62 -2 -74 4 -80M10 -46C10 -58 8 -70 5 -80',.9)});
 // the arm on the oar
 p.fill('M0 34C14 22 28 20 42 18C48 14 56 16 57 22C56 29 50 31 44 29C32 34 20 40 10 48Z');p.cut('M0 34C14 22 28 20 42 18C48 14 56 16 57 22C56 29 50 31 44 29C32 34 20 40 10 48M46 18L55 20M46 22L56 24M46 26L54 28',1.100);
 for(let r=0;r<3;r++)for(let k=0;k<11;k++)p.cut(`M${-92+k*18+r*6} ${78+r*7}q4.500 -6 9 0q4.500 5 9 0`,1.400)},
furies(g){const p=V.pen(g);p.at(-22,26,1.05,.10,()=>V.wing(g,8,80));
 // torch
 g.save();g.translate(66,34);g.rotate(.22);p.fill('M-4 62L4 62L8 -18L-8 -18Z');p.cut('M-6.500 2L6.500 2M-7 -6L7 -6M-5.500 20L5.500 20',1.300);p.fill('M-10 -18C-20 -34 -8 -44 -8 -60C2 -52 4 -44 6 -38C10 -44 10 -48 9 -54C20 -42 18 -26 10 -18Z',V.RED);p.fill('M-5 -19C-10 -29 -2 -35 -2 -44C6 -36 9 -28 5 -19Z','#f0b040');g.restore();
 p.fill('M-52 96C-50 58 -44 42 -24 36L14 38C30 44 38 66 42 96Z');p.cut('M-24 36C-44 42 -50 58 -52 96M14 38C30 44 38 66 42 96',1.300);for(let k=0;k<5;k++)p.cut(`M${-38+k*16} 96C${-36+k*14} 74 ${-28+k*11} 56 ${-20+k*8} 46`,1);p.fill('M-24 36C-12 48 2 48 14 38L18 44C4 56 -14 56 -28 42Z',V.RED);p.cut('M-24 36C-12 48 2 48 14 38M18 44C4 56 -14 56 -28 42',1);
 // arm to the torch
 p.fill('M22 54C36 54 46 48 58 42C66 40 71 46 68 52C62 58 50 64 30 70Z',V.WHITE);p.cut('M22 54C36 54 46 48 58 42C66 40 71 46 68 52C62 58 50 64 30 70M60 43L68 47M58 47L67 51',1.100,V.BLACK);
 p.at(-4,-10,.98,0,()=>{V.face(g,{skin:V.WHITE,iris:V.RED,cross:1});
  p.fill('M36 15L29 14L30 24L37 23Z',V.BLACK);p.cut('M31 15l1.500 3l1.500 -3l1.500 3M31 23l1.500 -3l1.500 3',1,V.WHITE);
  p.fill('M28 -34C8 -44 -6 -34 -8 -12C-10 4 -6 14 -12 30C-16 44 -30 50 -40 46C-52 30 -50 -20 -34 -42C-16 -62 14 -60 28 -34Z');for(let k=0;k<5;k++)p.cut(`M${20-k*7} ${-38-k*1.500}C${-4-k*7} ${-44+k*3} ${-16-k*6} ${-18+k*2} ${-18-k*5} 40`,1)});
 for(const[x,y,r,l,f]of[[22,-46,-.25,26,0],[8,-60,-.75,30,0],[-10,-66,-1.05,32,0],[-28,-62,-.9,30,1],[-42,-46,-.55,28,1],[-50,-22,-.1,26,1],[-50,2,.35,22,1]])p.at(x,y,1.02,f?-r:r,()=>V.snake(g,l),f)},
thanatos(g){const p=V.pen(g);p.at(-16,34,1.22,.02,()=>V.wing(g,9,84,1));p.at(26,40,.92,.60,()=>V.wing(g,7,70,1),1);
 p.fill('M-58 98C-56 62 -44 44 -22 38L18 40C40 46 50 68 54 98Z');p.cut('M-22 38C-44 44 -56 62 -58 98M18 40C40 46 50 68 54 98',1.400);
 // breastplate
 p.cut('M-22 38C-10 52 6 52 18 40',1.300);p.cut('M-34 70C-22 62 -8 64 -4 76M30 70C18 62 2 64 -4 76',1.300);for(const x of[-40,-34,32,38])p.cut(`M${x} 90q3 -8 6 0`,1);p.fill('M-52 92L50 92L52 98L-56 98Z',V.RED);
 p.at(-6,-14,1,-.05,()=>{V.face(g,{nose:.5,iris:'#e8e0d0',cross:1});V.beard(g,{long:18,at:26});
  // helmet pushed back over his hair, a tall crest
  p.fill('M-20 60C-46 54 -52 10 -44 -14L-12 -20C-16 6 -14 36 -20 60Z');for(let k=0;k<5;k++)p.cut(`M${-24-k*4.500} ${56-k*3}C${-20-k*6} 30 ${-20-k*6} 6 ${-16-k*6} -14`,1.100);
  p.fill('M36 -20C26 -30 2 -30 -18 -20C-32 -14 -46 -12 -50 -18C-50 -46 -30 -66 -2 -66C24 -66 38 -48 36 -20Z');p.cut('M36 -20C26 -30 2 -30 -18 -20C-32 -14 -46 -12 -50 -18C-50 -46 -30 -66 -2 -66C24 -66 38 -48 36 -20Z',1.500);p.cut('M32 -28C18 -38 -2 -38 -18 -30C-30 -24 -40 -22 -47 -26',1);p.cut('M-30 -44C-20 -56 0 -58 10 -48C2 -50 -4 -46 -8 -40',1.200);
  p.fill('M30 -56C20 -84 -18 -92 -44 -74C-64 -60 -72 -32 -68 4C-60 -4 -58 -16 -56 -26C-52 -48 -32 -66 -4 -66C10 -66 22 -62 30 -56Z',V.RED);p.cut('M30 -56C20 -84 -18 -92 -44 -74C-64 -60 -72 -32 -68 4C-60 -4 -58 -16 -56 -26C-52 -48 -32 -66 -4 -66C10 -66 22 -62 30 -56Z',1.300);for(let k=0;k<13;k++){const a=-.55-k*.215,c=Math.cos(a),s=Math.sin(a);p.cut(`M${-14+c*47} ${-22+s*47}L${-14+c*58} ${-22+s*59}`,1)}});
 // his sword, upright
 p.fill('M54 74L60 74L62 8L57 -22L52 8Z',V.WHITE);p.cut('M54 74L60 74L62 8L57 -22L52 8ZM57 70L57 -10',1.200,V.BLACK);p.fill('M44 72C50 70 64 70 70 72L70 79C64 77 50 77 44 79Z');p.cut('M44 72C50 70 64 70 70 72L70 79C64 77 50 77 44 79Z',1);p.fill('M53.500 78L60.500 78L60.500 100L53.500 100Z')
 p.fill('M28 72C38 76 46 80 52 84C60 80 68 84 67 92C64 98 52 98 46 96C36 96 26 94 20 90Z');p.cut('M28 72C38 76 46 80 52 84C60 80 68 84 67 92C64 98 52 98 46 96M54 86L66 88M53 90L66 92',1.100)},
sphinx(g){const p=V.pen(g);p.fill('M-100 74L100 74L100 100L-100 100Z');p.cut('M-100 78L100 78M-100 83L100 83',1.100);for(let k=0;k<14;k++)p.cut(`M${-91+k*14} 97l0 -8l8 0l0 5l-4 0`,1);
 p.at(-4,8,1,.02,()=>V.wing(g,9,82));
 // haunch, back, chest, straight front legs, paws
 p.fill('M-64 74C-76 58 -70 26 -46 18C-26 12 -12 4 0 -12L24 -14C34 4 38 24 36 44L36 62C44 62 50 66 50 74L18 74C18 60 16 48 10 40C2 48 -8 52 -18 52C-14 60 -14 68 -16 74Z');
 p.cut('M-64 74C-76 58 -70 26 -46 18C-26 12 -12 4 0 -12M24 -14C34 4 38 24 36 44L36 62C44 62 50 66 50 74',1.100);p.cut('M-18 52C-22 36 -38 30 -50 38C-62 48 -58 64 -44 66C-34 66 -26 72 -24 74',1.500);p.cut('M10 40C16 34 20 26 20 16M24 74L24 48M30 74C30 70 31 68 33 66M40 74C40 70 41 68 43 67',1.200);p.cut('M-8 74L-8 70M-30 74L-30 70',1);for(let k=0;k<4;k++)p.cut(`M${-34+k*9} ${34-k*4}c3 4 3 8 1 13`,1);p.cut('M4 -6C6 10 18 14 30 2',1.300);p.fill('M4 -8C6 8 20 11 30 0L28 -8C20 2 10 0 8 -10Z',V.RED);
 // tail
 g.strokeStyle=V.BLACK;g.lineWidth=5;g.lineCap='round';g.stroke(new Path2D('M-62 66C-90 66 -92 40 -78 34C-66 30 -64 46 -74 46'));p.fill('M-78 40C-70 38 -66 46 -72 52C-78 52 -82 46 -78 40Z');
 p.at(8,-44,.80,0,()=>{V.face(g,{skin:V.WHITE});p.fill('M28 -34C10 -44 -4 -36 -6 -14C-8 4 -4 14 -6 34C-8 54 -18 62 -34 62C-44 56 -52 20 -48 -16C-40 -60 14 -66 28 -34Z');for(let k=0;k<5;k++)p.cut(`M${18-k*6} ${-38-k}C${-4-k*6} ${-42+k*3} ${-14-k*6} ${-16+k*2} ${-12-k*6.500} ${50-k*2}`,1);
  for(let k=0;k<4;k++)p.cut(`M${-8} ${8+k*11}c-12 5 -26 5 -38 -1`,.9);p.fill('M31 -28C10 -42 -28 -40 -48 -20L-46 -30C-26 -50 14 -52 30 -36Z',V.RED);p.cut('M31 -28C10 -42 -28 -40 -48 -20L-46 -30C-26 -50 14 -52 30 -36Z',1);p.fill('M-22 -50L8 -52L12 -66L-26 -64Z');p.cut('M-22 -50L8 -52L12 -66L-26 -64ZM-20 -56L9 -58',1);p.dot(-9,9,3,V.BLACK);p.dot(-9,9,1.600,'#f0c050')})},
cerberus(g){const p=V.pen(g);p.fill('M-100 78L100 78L100 100L-100 100Z');p.cut('M-100 82L100 82',1.200);for(let k=0;k<11;k++)p.cut(`M${-96+k*18} 96l9 -9l9 9`,1.100);
 // a snake for a tail
 g.strokeStyle=V.BLACK;g.lineWidth=7;g.lineCap='round';g.stroke(new Path2D('M-60 14C-84 10 -92 -14 -76 -26C-62 -34 -56 -18 -68 -14'));p.cut('M-60 14C-84 10 -92 -14 -76 -26C-62 -34 -56 -18 -68 -14',1);p.at(-70,-12,.9,.6,()=>V.snake(g,16),1);
 // body, legs set wide
 p.fill('M-66 16C-50 4 -24 6 -6 2L32 0C44 10 44 30 38 42L42 70C50 70 54 74 54 79L28 79L20 46C10 46 4 46 -4 44L2 70C10 70 14 74 14 79L-12 79L-20 42C-34 42 -40 40 -46 40L-42 58L-50 70C-42 70 -38 74 -38 79L-64 79L-62 56C-72 44 -74 28 -66 16Z');
 p.cut('M-46 40C-40 30 -44 20 -54 18M20 46C12 34 14 20 24 14M-4 44C-10 34 -10 24 -4 18M-34 10C-30 20 -30 30 -34 40M-24 9C-20 20 -20 30 -24 40',1.300);p.cut('M34 79l-1 -5M41 79l-1 -5M-6 79l-1 -5M1 79l-1 -5M-58 79l-1 -5M-51 79l-1 -5',1.100);p.fill('M-50 14C-30 6 -8 8 8 4L8 12C-8 16 -30 14 -46 22Z',V.RED);
 const head=(x,y,k,r)=>p.at(x,y,k,r,()=>{const d='M-46 34C-36 8 -24 -8 -12 -16L-14 -38L2 -20C12 -20 18 -14 24 -8L50 -4C56 -2 56 6 52 8L40 9L54 16C52 22 46 24 38 22L16 20C8 32 2 44 -6 58Z';p.fill(d);p.cut(d,1.500);
   p.fill('M40 9L20 7L16 14L38 20L54 16Z',V.RED);for(let j=0;j<5;j++){p.fill(`M${24+j*5.500} ${7.400+j*.300}l2.200 5l2.400 -5Z`,V.WHITE);p.fill(`M${23+j*6} ${16.500+j*.500}l2.200 -4.600l2.200 5Z`,V.WHITE)}
   p.cut('M16 20C14 12 16 8 20 7M48 -3C46 0 48 3 52 2',1.200);p.dot(10,-7,5.600,V.CLAY);p.dot(10,-7,4,V.BLACK);p.dot(10,-7,2.100,'#f0d050');p.cut('M1 -13C7 -18 15 -16 19 -10',1.400);p.cut('M-10 -18L-10 -32',1);for(let j=0;j<5;j++)p.cut(`M${-14-j*6} ${-10+j*9}c5 3 9 8 9 14`,1.100);p.cut('M-34 30C-22 34 -10 44 -4 54M-38 24C-24 28 -8 38 0 48',1.300);for(let j=0;j<5;j++)p.dot(-32+j*7,30+j*5,1.300)});
 for(const[x,y,r,f]of[[-26,-4,-1.1,0],[-40,0,-.9,1],[-12,-8,-1.3,0]])p.at(x,y,.72,f?-r:r,()=>V.snake(g,30),f);
 head(6,-46,.92,-.34);head(44,-4,.92,.24);head(32,-30,1.02,-.04)},
sirens(g){const p=V.pen(g);
 // a rock in the sea
 p.fill('M-46 100C-44 82 -30 78 -18 72L26 70C42 78 50 86 54 100Z');p.cut('M-30 84C-20 82 -14 88 -4 84M8 78C18 80 24 88 38 86',1.100);for(const[x,f]of[[-94,0],[54,0]])for(let r=0;r<3;r++)p.cut(`M${x+r*4} ${78+r*8}q5 -7 10 0q5 6 10 0q5 -7 10 0`,1.500,V.BLACK);
 // tail feathers, body, legs
 for(let k=0;k<5;k++){const a=2.30+k*.145,c=Math.cos(a),s=Math.sin(a),d=`M-30 22L${-30+c*66-s*7} ${22+s*50+c*7}Q${-30+c*78} ${22+s*58} ${-30+c*66+s*7} ${22+s*50-c*7}Z`;p.fill(d,k%2?V.RED:V.BLACK);p.cut(d,1.100)}
 p.fill('M-10 48L-4 70L-14 73L2 73L12 72L2 69L-2 46ZM10 46L16 69L8 72L24 72L34 71L22 67L18 44Z');
 p.fill('M-52 34C-50 2 -22 -22 6 -26L28 -22C38 -4 36 28 16 44C-6 58 -38 54 -52 34Z');p.cut('M28 -22C38 -4 36 28 16 44C-6 58 -38 54 -52 34',1.200);for(let r=0;r<5;r++)for(let k=0;k<5;k++)p.cut(`M${26-r*7} ${-12+k*10+r%2*5}q-6 1 -6 7`,1);
 p.at(-8,20,1.02,-.42,()=>V.wing(g,8,76));
 p.fill('M4 -22C10 -10 24 -10 30 -20L32 -13C24 -2 8 -2 1 -15Z',V.RED);p.cut('M4 -22C10 -10 24 -10 30 -20M32 -13C24 -2 8 -2 1 -15',1);for(const[x,y]of[[9,-10],[17,-7],[25,-10]])p.dot(x,y,1.500);
 p.at(12,-56,.86,0,()=>{V.face(g,{skin:V.WHITE});p.fill('M36 15.500C33 13.500 30 15 29.500 19.500C31 23.500 35 24 37 22.500Z',V.RED);p.fill('M28 -34C12 -42 -2 -36 -4 -14C-4 0 -8 10 -18 16C-34 20 -50 8 -48 -14C-42 -56 14 -62 28 -34Z');for(let k=0;k<5;k++)p.cut(`M${18-k*6} ${-38-k*1.200}C${-2-k*6} ${-42+k*3} ${-10-k*6} ${-20+k*2} ${-14-k*6} ${10-k*2}`,1);p.fill('M31 -26C12 -40 -26 -40 -47 -24L-46 -33C-26 -49 14 -49 30 -34Z',V.RED);p.cut('M31 -26C12 -40 -26 -40 -47 -24L-46 -33C-26 -49 14 -49 30 -34Z',1);p.dot(-7,10,3.200,'#f0c050');p.dot(-7,10,1.300,V.BLACK)
  p.cut('M52 14C58 12 60 20 66 17M54 22C60 21 62 29 69 26M54 6C60 3 63 10 68 7',1.500,V.BLACK)})},
hypnos(g){const p=V.pen(g);
 // poppies
 for(const[x,y,r,h]of[[54,30,.16,66],[70,44,.34,54],[40,48,.02,46]]){g.save();g.translate(x,y);g.rotate(r);g.strokeStyle=V.BLACK;g.lineWidth=2.600;g.stroke(new Path2D(`M0 0C3 ${h*.4} -3 ${h*.7} 0 ${h}`));p.fill('M-9 -8C-10 -19 10 -19 9 -8C8 2 -8 2 -9 -8Z',x===54?V.RED:V.BLACK);p.cut('M-9 -8C-10 -19 10 -19 9 -8C8 2 -8 2 -9 -8M-3.500 -15C-5 -9 -4 -4 -2 -1M3.500 -15C5 -9 4 -4 2 -1',1);p.fill('M-8 -17L-5 -22L-2 -18L0 -23L2 -18L5 -22L8 -17Z');g.restore()}
 p.fill('M-74 98C-70 66 -52 52 -28 46L14 50C32 58 40 76 44 98Z');p.cut('M-28 46C-52 52 -70 66 -74 98M14 50C32 58 40 76 44 98',1.300);for(let k=0;k<6;k++)p.cut(`M${-60+k*18} 98C${-56+k*16} 80 ${-44+k*12} 66 ${-32+k*9} 56`,1.100);p.fill('M-34 48C-20 62 6 64 20 54L26 62C8 74 -24 72 -42 54Z',V.RED);p.cut('M-34 48C-20 62 6 64 20 54M26 62C8 74 -24 72 -42 54',1.100);
 p.at(0,0,1.18,.13,()=>{V.face(g,{shut:1,nose:.1});
  // short curls, a band, and the wing at his temple
  p.fill('M29 -32C10 -38 -4 -30 -8 -14C-10 0 -10 10 -18 24C-34 32 -48 18 -50 -6C-50 -46 -22 -62 2 -58C18 -56 28 -46 29 -32Z');for(const[x,y]of[[20,-40],[8,-46],[-6,-48],[-20,-44],[-32,-34],[-40,-20],[-42,-4],[-38,10],[-28,18],[-20,6],[-22,-10],[-26,-24],[-12,-32],[2,-38]])p.cut(`M${x} ${y}c5 -5 11 1 7 6c-4 4 -9 0 -6 -4`,1.100);p.fill('M31 -24C12 -32 -24 -26 -50 -4L-49 -14C-24 -36 12 -40 30 -32Z',V.RED);p.cut('M31 -24C12 -32 -24 -26 -50 -4L-49 -14C-24 -36 12 -40 30 -32Z',1);
  p.at(-12,-20,.92,.36,()=>V.wing(g,7,66,0))})},
hades(g){const p=V.pen(g);
 // the bident
 g.save();g.translate(62,0);g.rotate(.06);p.fill('M-3 104L3 104L3 -40L-3 -40Z');p.fill('M-3 -36C-20 -40 -22 -58 -20 -88L-14 -74L-12 -66C-13 -56 -10 -49 0 -48C10 -49 13 -56 12 -66L14 -74L20 -88C22 -58 20 -40 3 -36Z');p.cut('M-3 104L-3 -36M3 104L3 -36M-4 -28L4 -28M-4 -22L4 -22',1);g.restore();
 p.fill('M-78 100C-74 62 -54 44 -26 38L16 42C40 50 52 72 56 100Z');p.cut('M-26 38C-54 44 -74 62 -78 100M16 42C40 50 52 72 56 100',1.400);p.fill('M-60 66C-46 50 -34 44 -24 42C-14 66 -18 84 -26 100L-64 100Z',V.RED);p.cut('M-24 42C-14 66 -18 84 -26 100M-36 47C-28 66 -32 84 -40 100M-48 55C-42 70 -46 86 -54 100',1.200);for(let k=0;k<4;k++)p.cut(`M${0+k*13} 100C${2+k*11} 84 ${0+k*9} 72 ${-4+k*8} 62`,1.100);
 p.fill('M28 70C40 66 48 60 56 56C64 52 72 58 70 66C66 74 54 76 46 78L30 88Z');p.cut('M28 70C40 66 48 60 56 56C64 52 72 58 70 66C66 74 54 76 46 78L30 88M58 57L69 61M56 62L70 66M56 67L66 71',1.100);
 p.at(-6,-12,1.06,0,()=>{V.face(g,{nose:.55,iris:'#58f090',cross:1});
  p.fill('M-14 -36C-40 -36 -52 -8 -48 20C-46 44 -52 60 -60 70C-40 72 -20 62 -14 46C-10 28 -6 10 -4 -10Z');for(let k=0;k<6;k++)p.cut(`M${-8-k*5} ${-22-k}C${-16-k*5} 6 ${-16-k*5.500} 34 ${-22-k*6} ${58+k*1.500}`,1.100);
  V.beard(g,{long:40,at:22});p.cut('M8 30C10 46 18 62 24 72M16 32C18 48 24 62 28 74',2.200,V.RED);
  // spiked crown
  p.fill('M-48 -18C-22 -40 14 -42 34 -24L44 -62L28 -44L22 -76L8 -50L-4 -84L-14 -50L-32 -74L-34 -42L-58 -54Z');p.cut('M-48 -18C-22 -40 14 -42 34 -24L44 -62L28 -44L22 -76L8 -50L-4 -84L-14 -50L-32 -74L-34 -42L-58 -54Z',1.300);p.cut('M-50 -27C-24 -48 14 -50 37 -33',1.300);for(const[x,y]of[[28,-33],[12,-39],[-4,-40.500],[-20,-37],[-36,-29]])p.dot(x,y,2.100,'#58f090')})}};
// the plate: clay with its grain, the painting, a black ring and a meander round it, then worn by two thousand years
V.plate=(id,n=512)=>{const c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d'),h=(x,y)=>{const a=Math.sin(x*127.1+y*311.7)*43758.5453;return a-Math.floor(a)},f=(x,y)=>{const a=Math.floor(x),b=Math.floor(y);let u=x-a,w=y-b;u*=u*(3-2*u);w*=w*(3-2*w);return(h(a,b)*(1-u)+h(a+1,b)*u)*(1-w)+(h(a,b+1)*(1-u)+h(a+1,b+1)*u)*w},seed=id.length*7+id.charCodeAt(0);
 g.translate(n/2,n/2);g.scale(n/256,n/256);const e=g.createRadialGradient(-22,-30,8,0,0,128);e.addColorStop(0,'#e8934e');e.addColorStop(.6,'#d2733a');e.addColorStop(1,'#b25a2a');g.fillStyle=e;g.fillRect(-128,-128,256,256);
 g.save();g.beginPath();g.arc(0,0,98,0,7);g.clip();FOES[id](g);g.restore();
 g.strokeStyle=V.BLACK;g.lineWidth=3.400;g.beginPath();g.arc(0,0,99,0,7);g.stroke();g.lineWidth=2;g.beginPath();g.arc(0,0,114,0,7);g.stroke();
 const k=26;for(let i=0;i<k;i++){g.save();g.rotate(i/k*Math.PI*2);g.translate(0,-106.500);g.strokeStyle=V.BLACK;g.lineWidth=2.300;g.lineJoin='miter';g.beginPath();g.moveTo(-13,5);g.lineTo(-9,5);g.lineTo(-9,-4.800);g.lineTo(8,-4.800);g.lineTo(8,2.400);g.lineTo(-3,2.400);g.lineTo(-3,-1.300);g.lineTo(3,-1.300);g.moveTo(-9,5);g.lineTo(13,5);g.stroke();g.restore()}
 g.lineWidth=14;g.strokeStyle=V.BLACK;g.beginPath();g.arc(0,0,122,0,7);g.stroke();
 const d=g.getImageData(0,0,n,n),p=d.data;for(let y=0;y<n;y++)for(let x=0;x<n;x++){const q=(y*n+x)*4,u=x/n*256,v=y/n*256,a=f(u/34+seed,v/34)*.5+f(u/11,v/11+seed)*.3+f(u/3.200,v/3.200)*.2,dark=p[q]<60,chip=Math.max(0,Math.min(1,(f(u/15+seed*3,v/15)*.5+f(u/4.500,v/4.500+seed)*.5-(Math.hypot(u-128,v-128)<84?.80:.745))*16))*(dark?.9:.35),l=dark?1+(a-.5)*1.100:.82+a*.38+(h(x,y)-.5)*.05;
   for(let j=0;j<3;j++)p[q+j]=p[q+j]*l*(1-chip)+[206,116,62][j]*(.8+a*.3)*chip}
 g.putImageData(d,0,0);
 // hairline cracks where it was glued
 g.lineCap='round';for(let j=0;j<3;j++){let a=seed*.7+j*2.300,x=Math.cos(a)*128,y=Math.sin(a)*128,w=a+Math.PI+(h(j,seed)-.5)*.9;for(const[c2,lw,o]of[['rgba(30,12,4,.75)',1.100,0],['rgba(255,214,170,.28)',.7,.9]]){let X=x,Y=y,W=w;g.strokeStyle=c2;g.lineWidth=lw;g.beginPath();g.moveTo(X+o,Y+o);for(let i=0;i<15;i++){W+=(h(i+j*9,seed)-.5)*.8;X+=Math.cos(W)*8;Y+=Math.sin(W)*8;g.lineTo(X+o,Y+o)}g.stroke()}}
 return c};
if(typeof require!=='undefined'){const http=require('http'),fs=require('fs'),path=require('path'),OUT=path.join(__dirname,'..','sprites.js');
 const PAGE='<!DOCTYPE html><meta charset="utf-8"><title>vase</title><style>body{margin:0;background:#1b1512;color:#fff;display:flex;flex-wrap:wrap;gap:6px;padding:6px}canvas{border-radius:50%;width:292px;height:292px}</style><body><script src="vase.js"></script><script>const o={};for(const id in FOES){document.body.append(V.plate(id,512));o[id]=V.plate(id,320).toDataURL("image/jpeg",.86)}fetch("/save",{method:"POST",body:JSON.stringify(o)}).then(r=>r.text()).then(t=>{document.title="Done";document.body.append(t)})</script>';
 http.createServer((q,r)=>{if(q.method==='POST'){let b='';q.on('data',d=>b+=d).on('end',()=>{let s=fs.readFileSync(OUT,'utf8');const o=JSON.parse(b);for(const id in o){if(!FOES[id]||!/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(o[id]))continue;s=s.replace(new RegExp(',foe_'+id+':"[^"]*"'),'');const k=s.lastIndexOf('}');s=s.slice(0,k)+',foe_'+id+':"'+o[id]+'"'+s.slice(k)}fs.writeFileSync(OUT,s);r.end('Done');console.log('packed',Object.keys(o).length,'paintings,',Math.round(s.length/1024),'KB in sprites.js');setTimeout(()=>process.exit(0),300)});return}
  if(q.url==='/vase.js'){r.setHeader('content-type','text/javascript');return r.end(fs.readFileSync(__filename))}r.setHeader('content-type','text/html');r.end(PAGE)}).listen(8767,'127.0.0.1',()=>console.log('open http://localhost:8767/'))}