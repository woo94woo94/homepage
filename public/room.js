// 불 켜진 방. 조명마다 따로 그린 그림(public/room)을 브라우저에서 빛의 세기대로 더한다.
(() => {
const still = matchMedia('(prefers-reduced-motion:reduce)').matches, cv = document.querySelector('canvas'), gl = cv.getContext('webgl', { alpha: false, powerPreference: 'low-power' }), ROOT = document.documentElement, BASE = cv.dataset.base;
if (!gl) return; // WebGL이 없으면 정지 그림이 남는다
const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
// 조명마다 따로 그린 그림을 빛의 세기대로 더한다. 잎은 바람에, 화면은 거리에 따라 조금 움직인다.
const FS = `precision highp float;varying vec2 v;uniform sampler2D L,M,A,D,S,B;uniform float split,fl;uniform vec3 sunC,skyC;uniform vec4 wx;uniform float wind;uniform vec2 crop,mv,px,ptr;uniform vec4 k,leaf;uniform float t,asp;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float n(vec2 a){vec2 i=floor(a),f=fract(a);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
vec3 g(sampler2D s,vec2 u){vec3 c=texture2D(s,u).rgb;return c*c*c*4.;}
// 유리에 맺힌 빗방울. xy는 굴절 방향, z는 방울이 있는 정도
vec3 runs(vec2 p,float s,float amt){vec2 G=vec2(s,s*.24);float col=floor(p.x*G.x),cr=h(vec2(col,s));p.y+=t*(.035+.05*cr)+cr*9.;vec2 id=vec2(col,floor(p.y*G.y)),f=vec2(fract(p.x*G.x),fract(p.y*G.y))-.5;float r=h(id+s);if(r>amt)return vec3(0.);
 float T=fract(t*(.06+.09*r)+r*7.),Y=.40-.80*(T+.055*sin(T*25.)),X=(h(id*1.7+3.)-.5)*.5,wig=sin(p.y*G.y*8.+r*6.)*.05;float R=(.11+.09*r)/s;
 vec2 q=(f-vec2(X+sin(Y*8.+r*6.)*.05,Y))/G;q.y*=q.y>0.?.62:1.;float m=1.-smoothstep(R*.80,R,length(q));vec3 o=vec3(q/R*m,m);
 float up=(f.y-Y)/G.y,len=.45/G.y,b=R*2.6,k_=1.-clamp(up/len,0.,1.);vec2 z=vec2((f.x-X-wig)/G.x,(fract(p.y/b)-.5)*b);float br=R*(.22+.22*h(vec2(floor(p.y/b),col)))*sqrt(k_)*step(R,up);float n_=(1.-smoothstep(br*.7,br+1e-5,length(z)))*step(1e-4,br);
 return m>.01?o:vec3(z/max(br,1e-4)*n_,n_*.8);}
vec3 beads(vec2 p,float s,float amt){vec2 c=floor(p*s),f=fract(p*s)-.5;float r=h(c+s);if(r>amt)return vec3(0.);float L_=fract(t*(.03+.03*r)+r*5.);vec2 q=f-(vec2(h(c+1.3),h(c+8.1))-.5)*.6;float R=(.08+.20*fract(r*31.))*smoothstep(0.,.08,L_)*(1.-smoothstep(.85,1.,L_));float m=(1.-smoothstep(R*.72,R+1e-4,length(q)))*step(.01,R);return vec3(q/max(R,1e-3)*m,m);}
vec3 room(vec2 v){vec2 u=vec2(v.x,1.-v.y);u=(u-.5)*crop+.5;u=(u-.5)*.965+.5;
 float d=texture2D(D,u).r;d=texture2D(D,u+mv*(d-.35)).r;vec2 q=u+mv*(d-.35);
 vec2 e=(q-leaf.xy)/leaf.zw;float m=smoothstep(1.,.55,max(abs(e.x),abs(e.y)));float hang=clamp((e.y+1.)*.5,0.,1.);
 float w=sin(t*.9+q.y*9.)*.6+sin(t*1.7+q.x*26.+q.y*14.)*.28+(n(vec2(t*.5,3.))-.5)*1.2;q.x+=w*m*hang*hang*.0032;q.y+=sin(t*1.3+q.x*40.)*m*hang*.0008;
 vec3 lamp=g(L,q),moon=g(M,q),sky=g(B,q),sun=max(g(S,q)-sky,0.);
 // 창밖 나뭇가지가 빛을 가린다. 비가 오면 유리를 타고 내리는 물이 빛에 어린다
 vec2 z=q*vec2(asp,1.);float sh=smoothstep(.36,.62,n(z*4.6+vec2(t*.10,sin(t*.35)*.18))*.62+n(z*11.+vec2(sin(t*.5)*.3,t*.07))*.38);
 float wet=smoothstep(.30,.70,n(vec2(z.x*17.+n(z*5.)*2.,z.y*3.2-t*.55)));moon*=mix(mix(.42,1.12,sh),.35+1.1*wet,wx.x);
 vec3 c=lamp*k.x+moon*k.y+g(A,q)*mix(k.z,k.w,smoothstep(split-.03,split+.03,q.x));
 c+=sun*mix(1.,sh,.28)*sunC+sky*skyC+(moon*2.+sky*.5)*fl;return c;}
void main(){vec2 a=vec2(v.x*asp,v.y);vec3 dr=vec3(0.);
 if(wx.x>0.){float A_=wx.x;dr=runs(a,9.,.25+.5*A_);if(dr.z<.05)dr=runs(a+3.7,15.,.2+.5*A_);if(dr.z<.05)dr=beads(a,16.,.15+.35*A_);if(dr.z<.05)dr=beads(a+5.1,34.,.2+.4*A_);dr*=smoothstep(0.,.2,A_);}
 vec2 q=v-dr.xy*vec2(1./asp,1.)*.075;vec3 c=room(q);
 float glow=dot(skyC,vec3(.33))*.30+.012+k.x*.03;
 c*=1.-dr.z*.18*length(dr.xy);c+=dr.z*smoothstep(.45,.0,length(dr.xy-vec2(-.35,.45)))*glow*vec3(1.,.97,.93)*.9;
 // 빛 속의 먼지
 float du=0.;for(int i=0;i<3;i++){float s=9.+float(i)*6.;vec2 b=a*s+vec2(t*.05*(1.+float(i)),-t*.09+float(i)*7.),c0=floor(b);float r=h(c0);vec2 o=vec2(h(c0+3.1),h(c0+7.7))*.7+.15;float z=length(fract(b)-o)*(1.+float(i)*.4);du+=step(.80,r)*smoothstep(.045,.0,z)*(.5+.5*sin(t*.8+r*40.));}
 c+=du*(c*.9+vec3(.004,.003,.002)*k.x)*.55*(1.-min(1.,skyC.g)*.6)*(1.-max(wx.x,wx.y));
 // 창밖에 떨어지는 비
 if(wx.x>0.){for(int i=0;i<3;i++){float f=float(i),s=26.+f*22.;vec2 p=vec2(a.x*s+a.y*s*(.05+wind*.35)+f*9.,a.y*(1.5+f*.5));float cc=floor(p.x),r=h(vec2(cc,f));p.y+=t*(2.6+r*.9)+r*20.;float ce=h(vec2(cc,floor(p.y)));float l=smoothstep(.5,.0,abs(fract(p.x)-.5)*4.)*smoothstep(.0,.05,fract(p.y))*smoothstep(.20,.04,fract(p.y));c+=l*step(ce,.10+.26*wx.x)*glow*(.20-.04*f)*vec3(.92,.97,1.);}}
 // 눈: 가까운 눈송이는 크고 흐리게, 먼 눈송이는 작고 또렷하게
 if(wx.y>0.){float sn=0.;for(int i=0;i<7;i++){float f=float(i),s=2.6+f*f*.42+f*1.5;vec2 p=a*s;p.y+=t*(.50+.10*f)+f*5.3;float lane=floor(p.y);p.x+=sin(t*(.35+.05*f)+f*2.+p.y*.7)*.24-t*wind*(.5+.1*f)+f*3.7+h(vec2(lane,f))*7.;vec2 cc=vec2(floor(p.x),lane);float r=h(cc+f*7.),z=h(cc+4.7);vec2 o=.22+.56*vec2(h(cc+2.3),h(cc+9.4));float R=.035+.085*z*z,near=i<2?1.:0.;vec2 e_=fract(p)-o;float d_=length(e_)*(1.+.07*sin(atan(e_.y,e_.x)*2.+r*40.)+.06*sin(atan(e_.y,e_.x)*5.+r*90.));sn+=step(r,.20+.50*wx.y)*pow(max(0.,1.-d_/(R*(1.+near*.5))),mix(.75,1.5,near))*mix(.95,.50,near);}
  // 글자 뒤에서는 눈발을 옅게 해 읽기 쉽게 한다
  float txt=asp>.85?(1.-smoothstep(.16,.26,v.x))*max(smoothstep(.66,.74,v.y),1.-smoothstep(.12,.18,v.y)):max(smoothstep(.87,.92,v.y),1.-smoothstep(.07,.11,v.y));sn=min(sn,1.)*(1.-.80*txt);
  vec3 fc=vec3(.86,.92,1.)*(glow*2.3+.03)+vec3(.10,.065,.035)*k.x;c+=fc*sn*(1.-clamp(c*.8,0.,.85));}
 c=mix(c,vec3(.60,.62,.62)*glow*1.05+vec3(.05,.03,.012)*k.x,wx.z*clamp(.16+.34*n(a*1.5+vec2(t*.05,t*.02))+.10*(1.-v.y),0.,.6));
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));c+=(h(gl_FragCoord.xy+t)-.5)*.018;gl_FragColor=vec4(c,1.);}`;
const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; };
const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr); gl.useProgram(pr); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
const loc = {}, U = (n) => loc[n] ??= gl.getUniformLocation(pr, n), K = ['lamp', 'moon', 'accent', 'depth', 'day', 'sky']; ['L', 'M', 'A', 'D', 'S', 'B'].forEach((n, i) => gl.uniform1i(U(n), i));
// 물건 자리: 그림 안의 비율 [왼쪽, 위, 오른쪽, 아래]
const SET = { wide: { split: .64, r: 1760 / 990, leaf: [.853, .30, .085, .26], art: [.36, .07, .54, .46], plant: [.77, .06, .93, .56], lamp: [.55, .44, .71, .855], links: {"posts": [0.737, 0.542, 0.846, 0.83], "made": [0.603, 0.856, 0.932, 0.961], "about": [0.418, 0.63, 0.511, 0.847]} }, tall: { split: .53, r: 820 / 1776, leaf: [.77, .355, .21, .15], art: [.12, .15, .47, .37], plant: [.57, .21, .97, .50], lamp: [.30, .49, .64, .735], links: {"posts": [0.676, 0.548, 0.913, 0.729], "made": [0.146, 0.733, 0.869, 0.806], "about": [0.084, 0.601, 0.302, 0.729]} } };
let res = 1, slow = 0, S, cur, ready = false, crop = [1, 1]; const tex = {};
const load = async (n) => tex[n] ??= Promise.all(K.map((k) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const x = gl.createTexture(); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, x); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, i); for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b); ok(x); }; i.onerror = no; i.src = `${BASE}${n}-${k}.webp`; })));
const place = () => { for (const a of document.querySelectorAll('.thing')) { const b = S.links[a.dataset.to], X = (u) => ((u - .5) / .965 / crop[0] + .5) * 100, Y = (u) => ((u - .5) / .965 / crop[1] + .5) * 100; a.style.cssText = `left:${X(b[0])}%;top:${Y(b[1])}%;width:${X(b[2]) - X(b[0])}%;height:${Y(b[3]) - Y(b[1])}%`; a.hidden = false; } };
async function size() {
  const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio, 2) * res; cv.width = w * d; cv.height = h * d; gl.viewport(0, 0, cv.width, cv.height); const n = w / h < 0.85 ? 'tall' : 'wide'; S = SET[n]; const a = w / h; crop = a > S.r ? [1, S.r / a] : [a / S.r, 1];
  const T = await load(n); if (S !== SET[n]) return; place(); T.forEach((x, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); }); cur = n; ready = true; cv.classList.add('on'); if (still) draw(0);
}
addEventListener('resize', () => size().catch(() => {})); size().catch(() => {}); // 그림을 못 받으면 정지 그림이 남는다
let mx = 0, my = 0, sx = 0, sy = 0, t = 0, prev = 0, hot = ''; const k = [0, 0, 0, 0];
const at = (e) => { const x = ((e.clientX / innerWidth - .5) * crop[0]) * .965 + .5, y = ((e.clientY / innerHeight - .5) * crop[1]) * .965 + .5; for (const n of ['lamp', 'art', 'plant']) { const b = S[n]; if (x > b[0] && x < b[2] && y > b[1] && y < b[3]) return n; } return ''; };
addEventListener('pointermove', (e) => { mx = e.clientX / innerWidth * 2 - 1; my = e.clientY / innerHeight * 2 - 1; if (e.pointerType === 'mouse') { hot = e.target === cv ? at(e) : ''; cv.style.cursor = hot === 'lamp' ? 'pointer' : ''; } });
/* ---------- 지금 시각과 날씨 ---------- */
const $ = (q) => document.querySelector(q), btn = $('#lamp'), sky = $('#sky'), now = $('#now'), ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
/** 이름 아래 한 줄: "눈 내리는 목요일 밤". 날씨를 모르면 시각만 적는다. */
let known = false;
const scene = () => { const d = new Date(clockNow() + 324e5), hr = d.getUTCHours(), p = picked(), when = p === 'light' ? '낮' : p === 'dark' ? '밤' : hr < 5 ? '새벽' : hr < 11 ? '아침' : hr < 17 ? '낮' : hr < 21 ? '저녁' : '밤';
  const how = !known ? '' : W.thunder ? '천둥 치는 ' : W.snow ? '눈 내리는 ' : W.rain ? '비 오는 ' : W.fog ? '안개 낀 ' : W.cloud > .8 ? '흐린 ' : W.cloud <= .5 ? '맑은 ' : ''; return `${how}${'일월화수목금토'[d.getUTCDay()]}요일 ${when}`; };
const CLEAR = { cloud: 0, rain: 0, snow: 0, fog: 0, thunder: 0, wind: 0 }; let W = CLEAR, hand = null, handFor = '';
const picked = () => { try { return sessionStorage.theme; } catch {} };
/** 해 높이(도). 낮밤을 직접 바꾼 동안에는 그 시간대의 높이를 쓴다. */
const sunNow = () => { const e = sunAt(clockNow()), p = picked(); return p === 'light' && e < 8 ? 24 : p === 'dark' && e > -8 ? -20 : e; };
/** 조명은 해 질 무렵과 비, 눈, 안개가 낀 낮에 켜지고, 새벽 1시부터 해 뜰 때까지는 꺼진다. */
const autoLamp = () => { const e = sunNow(), hr = (clockNow() / 36e5 + 9) % 24; if (e < 4) return picked() === 'dark' || !(hr >= 1 && hr < 9); return W.rain > 0 || W.snow > 0 || W.fog > 0 || (W.cloud > .9 && e < 12); };
const isOn = () => hand ?? autoLamp();
const label = () => { const key = `${picked()}${sunNow() < 4}`; if (key !== handFor) { hand = null; handFor = key; } btn.textContent = isOn() ? '불 끄기' : '불 켜기'; sky.textContent = ROOT.dataset.theme === 'light' ? '밤으로' : '낮으로'; $('#scene').textContent = scene(); now.hidden = !picked() && hand === null; if (still) draw(0); };
const flip = () => { hand = !isOn(); label(); }; btn.addEventListener('click', flip); sky.addEventListener('click', () => { flipTheme(); label(); }); now.addEventListener('click', () => { hand = null; resetTheme(); label(); });
addEventListener('themechange', label); addEventListener('weather', (e) => { if (e.detail.ok) { W = e.detail.w; known = true; $('#credit').hidden = false; } label(); }); setInterval(label, 3e4); label();
window.roomTest = (w) => { W = w ?? CLEAR; known = !!w; hand = null; label(); };
// 지금 상태에서 빛의 세기를 정한다
function goal() {
  const e = sunNow(), o = isOn(), lit = ss(-1.5, 7, e), clear = (1 - W.cloud ** 2 * .85) * (W.rain || W.snow || W.fog ? 0 : 1) * (W.cloud > .92 ? .12 : 1), low = 1 - ss(3, 24, e), up = ss(-8, 9, e), night = 1 - ss(-9, -1, e), dim = 1 - .25 * W.cloud - .28 * W.rain + .22 * W.snow, tw = 1 - ss(-3, 7, e);
  return { sun: [1, 1 - .42 * low, 1 - .68 * low].map((v) => v * lit * clear * (1 - .25 * low)), sky: [1 - .55 * tw, 1 - .36 * tw, 1 - .02 * tw].map((v, i) => v * up * dim * (.62 + .38 * ss(0, 20, e)) * (W.cloud > .5 ? [.94, 1, 1.05][i] : 1)),
    k: [o ? 1 - .4 * lit : 0, night * (o ? .32 : 1.5) * (1 - .5 * W.cloud + .3 * W.snow), hot === 'art' ? .8 : o ? .05 * night : 0, hot === 'plant' ? .8 : o ? .10 * night : 0], wx: [W.rain, W.snow, W.fog, W.wind] };
}
const now_ = { sun: [0, 0, 0], sky: [0, 0, 0], wx: [0, 0, 0, 0] }; let first = true, bolt = 0, nextBolt = 6;
cv.addEventListener('click', (e) => { const n = at(e); if (n === 'lamp') flip(); else if (e.pointerType !== 'mouse') hot = hot === n ? '' : n; if (still) draw(0); });
function draw(now) {
  const dt = Math.min(.05, (now - prev) / 1000 || 0); if (ready && !first && !window.__fast) { if (now - prev < 200) slow = now - prev > 26 ? slow + 1 : Math.max(0, slow - 1); if (slow > 40 && res > .45) { res *= .78; slow = 0; size().catch(() => {}); } } prev = now; t += dt; const G = goal(), ease = (r) => still || first || window.__fast ? 1 : 1 - Math.exp(-dt * r), to = (a, b, r) => { for (let i = 0; i < a.length; i++) a[i] += (b[i] - a[i]) * ease(r); };
  to(k, G.k, 5); to(now_.sun, G.sun, 2.5); to(now_.sky, G.sky, 2.5); to(now_.wx, G.wx, 1.6); for (let i = 0; i < 4; i++) if (!G.wx[i] && now_.wx[i] < .01) now_.wx[i] = 0; first = false; sx += (mx - sx) * .04; sy += (my - sy) * .04;
  // 천둥: 드물게, 천천히 밝아졌다 사라지는 빛 (번쩍이지 않게)
  if (W.thunder && !still) { if (t > nextBolt) { bolt = t; nextBolt = t + 11 + Math.random() * 14; } } else nextBolt = t + 4; const b = t - bolt, fl = bolt && b < 3 ? .75 * ss(0, .35, b) * Math.exp(-b * 1.6) : 0;
  if (ready) { gl.uniform2f(U('crop'), ...crop); gl.uniform2f(U('mv'), sx * .014, sy * .006); gl.uniform4f(U('k'), ...k); gl.uniform4f(U('leaf'), ...S.leaf); gl.uniform1f(U('t'), t); gl.uniform1f(U('split'), S.split); gl.uniform1f(U('asp'), innerWidth / innerHeight); gl.uniform3f(U('sunC'), ...now_.sun); gl.uniform3f(U('skyC'), ...now_.sky); gl.uniform4f(U('wx'), now_.wx[0], now_.wx[1], now_.wx[2], 0); gl.uniform1f(U('wind'), now_.wx[3]); gl.uniform1f(U('fl'), fl); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  if (!still) requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
})();
