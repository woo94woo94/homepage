// 빌드 결과에 비공개 링크나 private-terms.txt의 단어가 있으면 빌드를 실패시킨다.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const terms = ['claude.ai/artifact/', '사내 자료', ...(fs.existsSync('private-terms.txt') ? fs.readFileSync('private-terms.txt', 'utf8').split('\n').map((s) => s.trim()).filter(Boolean) : [])];
export const scan = (text) => terms.filter((t) => text.toLowerCase().includes(t.toLowerCase()));
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const dir = process.argv[2];
  let bad = 0;
  for (const f of fs.readdirSync(dir, { recursive: true })) {
    if (!/\.(html|js|css|xml|json)$/.test(f)) continue;
    const hits = scan(fs.readFileSync(path.join(dir, f), 'utf8'));
    if (hits.length) { bad++; console.error(`${f}: ${hits.join(', ')}`); }
  }
  if (bad) { console.error('공개하면 안 되는 표현이 있어 멈췄습니다.'); process.exit(1); }
  console.log('비공개 표현 검사 통과');
}
