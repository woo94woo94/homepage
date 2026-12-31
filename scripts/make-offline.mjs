// 미리보기용: 절대 경로를 상대 경로로 바꿔 파일을 더블클릭해도 열리게 한다.
import fs from 'node:fs';
import path from 'node:path';
const dir = process.argv[2];
for (const f of fs.readdirSync(dir, { recursive: true })) {
  if (!/\.(html|css)$/.test(f)) continue;
  const up = '../'.repeat(f.split(path.sep).length - 1) || './';
  const file = path.join(dir, f);
  fs.writeFileSync(file, fs.readFileSync(file, 'utf8')
    .replace(/((?:href|src)=")\/(?!\/)([^"#]*)(#[^"]*)?"/g, (_, a, p, h = '') => `${a}${up}${p === '' || p.endsWith('/') ? p + 'index.html' : p}${h}"`)
    .replace(/((?:srcset|data-base)=")\/(?!\/)/g, (_, a) => `${a}${up}`)
    .replace(/"href":"\/([^"]*\/)"/g, (_, p) => `"href":"${up}${p}index.html"`)
    .replace(/url\((["']?)\/(?!\/)/g, (_, q) => `url(${q}${up}`));
}
