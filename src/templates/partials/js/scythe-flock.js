(function(){
var sec=document.querySelector('.pc-scythe');if(!sec)return;
var bg=sec.querySelector('.pc-bg'),c=sec.querySelector('.sc-flock'),mk=sec.querySelector('.sc-mark'),im=sec.querySelector('.sc-photo');if(!c||!im)return;
var x=c.getContext('2d'),dpr=Math.min(devicePixelRatio||1,1.5),
 BOX={"w": [[0.7593, 0.1606, 0.0214, 0.0451], [0.7991, 0.1934, 0.0225, 0.0411], [0.824, 0.2275, 0.0289, 0.0839], [0.7749, 0.2009, 0.0131, 0.0277], [0.6837, 0.2049, 0.0127, 0.034], [0.7338, 0.214, 0.0107, 0.0301], [0.7846, 0.2385, 0.0182, 0.0459], [0.8485, 0.2377, 0.0225, 0.0396], [0.7636, 0.2508, 0.0198, 0.0356], [0.7271, 0.2547, 0.0154, 0.0356], [0.8048, 0.2599, 0.0095, 0.0332], [0.6329, 0.2555, 0.0075, 0.0182], [0.8321, 0.2722, 0.0119, 0.0245], [0.787, 0.2832, 0.0134, 0.034], [0.8438, 0.2848, 0.0178, 0.0356], [0.7358, 0.286, 0.0186, 0.0348], [0.5528, 0.2836, 0.0079, 0.0174], [0.8024, 0.3133, 0.0356, 0.0688], [0.7662, 0.2979, 0.0138, 0.0348], [0.7565, 0.335, 0.0269, 0.0601], [0.8499, 0.339, 0.0237, 0.0649], [0.7211, 0.343, 0.0257, 0.0475], [0.821, 0.341, 0.0111, 0.0372], [0.5305, 0.335, 0.0138, 0.0158], [0.8345, 0.3576, 0.0214, 0.0483], [0.6883, 0.3473, 0.0202, 0.0261], [0.6181, 0.3497, 0.0071, 0.015], [0.7775, 0.3774, 0.0111, 0.0435], [0.8054, 0.3817, 0.0194, 0.0427], [0.752, 0.3754, 0.0138, 0.0206], [0.6568, 0.4051, 0.0198, 0.0562], [0.5403, 0.3865, 0.0067, 0.0111], [0.6972, 0.4023, 0.0111, 0.0237], [0.7381, 0.3972, 0.0059, 0.0119], [0.5936, 0.4074, 0.0158, 0.0309], [0.7243, 0.4146, 0.0186, 0.0324], [0.8242, 0.4217, 0.0237, 0.0451], [0.8499, 0.4157, 0.0142, 0.0285], [0.7898, 0.4201, 0.0174, 0.0261], [0.7621, 0.43, 0.0198, 0.0364], [0.7987, 0.4502, 0.0194, 0.0483], [0.7415, 0.4379, 0.0063, 0.0222]], "m": [[0.6875, 0.1693, 0.0554, 0.0388], [0.7907, 0.1982, 0.059, 0.0364], [0.8555, 0.2278, 0.0755, 0.0736], [0.7282, 0.2049, 0.033, 0.0245], [0.4912, 0.2081, 0.033, 0.0293], [0.6209, 0.216, 0.0283, 0.0261], [0.7535, 0.2373, 0.046, 0.0403], [0.9192, 0.2366, 0.059, 0.0356], [0.6987, 0.2476, 0.0519, 0.0309], [0.6044, 0.2516, 0.0401, 0.0309], [0.8054, 0.2559, 0.0248, 0.0301], [0.3585, 0.252, 0.02, 0.0158], [0.8762, 0.2666, 0.0318, 0.0214], [0.7588, 0.2765, 0.0354, 0.0301], [0.9068, 0.2777, 0.046, 0.0309], [0.6262, 0.2785, 0.0483, 0.0309], [0.1515, 0.2761, 0.0212, 0.015], [0.7989, 0.3026, 0.092, 0.0601], [0.7058, 0.2892, 0.0354, 0.0301], [0.6804, 0.3216, 0.0696, 0.0522], [0.9222, 0.3244, 0.0601, 0.0562], [0.5884, 0.3283, 0.0672, 0.0403], [0.8473, 0.3267, 0.0283, 0.0324], [0.0932, 0.3212, 0.0366, 0.0134], [0.8827, 0.341, 0.0542, 0.0419], [0.5024, 0.3323, 0.0531, 0.0229], [0.3202, 0.3347, 0.0189, 0.0134], [0.7347, 0.358, 0.0295, 0.038], [0.8072, 0.3616, 0.0519, 0.0372], [0.6686, 0.3568, 0.0366, 0.0182], [0.421, 0.3825, 0.0507, 0.0491], [0.1185, 0.3663, 0.0189, 0.0103], [0.5265, 0.3801, 0.0283, 0.0206], [0.6327, 0.3758, 0.0165, 0.0103], [0.2553, 0.3849, 0.0401, 0.0269], [0.5967, 0.3908, 0.0483, 0.0293], [0.8561, 0.3968, 0.0625, 0.0396], [0.9228, 0.3912, 0.0377, 0.0253], [0.7665, 0.3956, 0.046, 0.0229], [0.6952, 0.4043, 0.0519, 0.0324], [0.7895, 0.4217, 0.0519, 0.0419], [0.6409, 0.411, 0.0165, 0.019]]},DRONE={w:[.6835,.2769],m:[.5,.2769]};
function map(){var nw=im.naturalWidth,nh=im.naturalHeight;if(!nw)return null;var br=bg.getBoundingClientRect(),r=im.getBoundingClientRect(),
 s=Math.max(r.width/nw,r.height/nh),op=getComputedStyle(im).objectPosition.split(' ').map(parseFloat),
 ox=r.left-br.left+(r.width-nw*s)*op[0]/100,oy=r.top-br.top+(r.height-nh*s)*op[1]/100;
 return{k:nw/nh>1.5?'w':'m',f:function(u,v){return[ox+u*nw*s,oy+v*nh*s]},sw:nw*s,sh:nh*s}}
function draw(){var M=map();if(!M)return;var W=bg.clientWidth,H=bg.clientHeight;
 c.style.width=W+'px';c.style.height=H+'px';c.width=Math.round(W*dpr);c.height=Math.round(H*dpr);x.setTransform(dpr,0,0,dpr,0,0);x.clearRect(0,0,W,H);
 var d=M.f(DRONE[M.k][0],DRONE[M.k][1]);mk.style.left=d[0]+'px';mk.style.top=d[1]+'px';mk.hidden=false;
 var dd0=d,hh=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--header-h'))||104,P=[];
 BOX[M.k].forEach(function(b,i){var p=M.f(b[0],b[1]),bw=Math.max(b[2]*M.sw,8),bh=Math.max(b[3]*M.sh,8),h=Math.round(Math.max(bw,bh)/2+6);
  if(p[0]-h<4||p[0]+h>W-4||p[1]-h<hh+8||(W>=900&&p[0]<W*.47))return;
  if(P.length>=(W<900?10:16))return;
  for(var j=0;j<P.length;j++){var q=P[j];if(Math.abs(q[0]-p[0])<q[2]+h+4&&Math.abs(q[1]-p[1])<q[2]+h+4)return}
  if(Math.abs(p[0]-dd0[0])<h+44&&Math.abs(p[1]-dd0[1])<h+44)return;
  P.push([p[0],p[1],h,i])});
 // lines: nearest neighbour, once
 x.lineWidth=1;x.strokeStyle='rgba(232,238,228,.2)';x.beginPath();
 P.forEach(function(p,i){var bj=-1,bd=1e9;P.forEach(function(q,j){if(j!==i){var dd=Math.hypot(p[0]-q[0],p[1]-q[1]);if(dd<bd){bd=dd;bj=j}}});
  if(bj>=0&&bd<190&&(bj>i||Math.hypot(P[bj][0]-p[0],P[bj][1]-p[1])>0)){x.moveTo(p[0],p[1]);x.lineTo(P[bj][0],P[bj][1])}});x.stroke();
 x.strokeStyle='rgba(238,243,234,.55)';x.beginPath();
 P.forEach(function(p){x.rect(Math.round(p[0]-p[2])+.5,Math.round(p[1]-p[2])+.5,p[2]*2,p[2]*2)});x.stroke();
 x.fillStyle='rgba(238,243,234,.66)';x.font='500 9px "Geist Mono", ui-monospace, monospace';
 P.forEach(function(p){if(p[3]%4===1)x.fillText(('00'+(p[3]*7%97+2)).slice(-3),Math.round(p[0]-p[2]),Math.round(p[1]-p[2]-4))})}
var rt;addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(draw,150)});
if(im.complete)draw();else im.addEventListener('load',draw);
document.fonts&&document.fonts.ready.then(draw)})();