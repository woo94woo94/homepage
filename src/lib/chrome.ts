// 글 위아래에 붙는 띠. Shadow DOM 안에 넣어, 저마다 디자인이 다른 HTML 글과 스타일이 섞이지 않게 한다.
import { esc, fmtDate, url, type Post } from './posts';

export const fontFace = () =>
  `@font-face{font-family:"SUIT Variable";font-weight:100 900;font-display:swap;src:url("${url('fonts/SUIT-Variable.woff2')}") format("woff2")}@view-transition{navigation:auto}@media(prefers-reduced-motion:reduce){@view-transition{navigation:none}}`;

/**
 * 한국의 해 높이에 맞춰 낮이면 밝게, 밤이면 어둡게 시작한다. 방문자의 시간대와는 상관없다.
 * 직접 바꾼 값은 그 방문 동안만 남는다(sessionStorage). 좌표는 도시 단위로 반올림했다.
 */
export const themeBoot = `(()=>{const r=document.documentElement,D=Math.PI/180,s=Math.sin,c=Math.cos;
window.sunAt=(ms)=>{const d=ms/864e5-10957.5,g=(357.528+.9856003*d)*D,l=(280.46+.9856474*d+1.915*s(g)+.02*s(2*g))*D,e=23.439*D,dec=Math.asin(s(e)*s(l)),ra=Math.atan2(c(e)*s(l),c(l)),h=(280.46062+360.98564737*d+126.7)*D-ra,p=37.6*D;return Math.asin(s(p)*s(dec)+c(p)*c(dec)*c(h))/D};
const mine=()=>{try{return sessionStorage.theme}catch{}},set=(t)=>{if(r.dataset.theme===t)return;r.dataset.theme=t;dispatchEvent(new Event('themechange'))};
window.clockNow=()=>Date.now();
window.autoTheme=()=>set(mine()||(sunAt(clockNow())>0?'light':'dark'));autoTheme();setInterval(autoTheme,6e4);
window.flipTheme=()=>{const n=r.dataset.theme==='dark'?'light':'dark';try{sessionStorage.theme=n}catch{}set(n)};
window.resetTheme=()=>{try{delete sessionStorage.theme}catch{}autoTheme()}})()`;
export const themeIcon = `<svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true"><circle cx="12" cy="12" r="8.500" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 3.500a8.500 8.500 0 0 1 0 17z" fill="currentColor"/></svg>`;

const css = `
:host{display:block;--bg:light-dark(#e6e3de,#0b0a09);--ink:light-dark(#1a1816,#e9e4dd);--sub:light-dark(#5c554d,#a39a90);background:var(--bg);color:var(--ink);font:500 15px/1.6 "SUIT Variable","Apple SD Gothic Neo","Malgun Gothic",sans-serif;word-break:keep-all;letter-spacing:-.005em;text-align:left}
*{box-sizing:border-box}a{color:inherit}
:focus-visible{outline:2px solid currentColor;outline-offset:3px;border-radius:3px}
.in{max-width:1120px;margin:auto;padding-inline:20px}
.top{display:flex;align-items:center;gap:4px 24px;min-height:64px}
.top a,button{min-height:44px;display:inline-flex;align-items:center}
a{text-decoration:none}a:hover,button:hover{text-decoration:underline;text-underline-offset:5px}
.me{font-weight:650;font-size:17px}
.top time{margin-left:auto;color:var(--sub)}
button{font:inherit;min-width:44px;padding:0;border:0;background:none;color:inherit;cursor:pointer;justify-content:center}
.foot{padding-block:56px 72px}
ul{display:flex;flex-wrap:wrap;gap:8px 56px;margin:0;padding:0;list-style:none}
li a{display:block;padding:8px 0;max-width:24em}small{display:block;font-size:14px;color:var(--sub)}b{font-size:17px;font-weight:600}
@media(max-width:600px){.top time{display:none}.top .pdf{margin-left:auto}}
@media print{:host{display:none}}`;

const wrap = (inner: string) =>
  `<div class="site-chrome"><template shadowrootmode="open"><style>${css}</style>${inner}</template></div>`;

export const bandTop = (p: Post) => '<style>@media print{th,td,td *{white-space:normal!important;overflow-wrap:anywhere}}</style>' + wrap(`<div class="in top"><a class="me" href="${url()}">woo94</a><a href="${url('posts/')}">글</a>
<time datetime="${p.date}">${fmtDate(p.date)}</time><button class="pdf" type="button" onclick="window.print()">PDF로 저장</button><button type="button" onclick="flipTheme()" aria-label="밝은 화면과 어두운 화면 바꾸기">${themeIcon}</button></div>`);

export function bandFoot(p: Post, posts: Post[]) {
  const older = posts[posts.findIndex((x) => x.href === p.href) + 1];
  return wrap(`<nav class="in foot" aria-label="이어서 볼 글"><ul>${older ? `<li><a href="${older.href}"><small>이전 글</small><b>${esc(older.title)}</b></a></li>` : ''}<li><a href="${url('posts/')}"><small>글</small><b>전체 목록</b></a></li><li><a href="${url()}"><small>처음</small><b>방으로 돌아가기</b></a></li></ul></nav>`);
}
