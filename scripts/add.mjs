// 글 추가: npm run add -- <파일.html|md> --section study --slug llm-basics --title "제목" --date 2026-12-30
//   선택: --series "AI 모델" --summary 요약 --source 원본주소
// 항상 drafts/에 넣는다. 공개하려면 파일을 content/<section>/ 로 옮긴다.
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { scan } from './check-private.mjs';
const { values: v, positionals: [file] } = parseArgs({ allowPositionals: true, options: Object.fromEntries(['section', 'slug', 'title', 'date', 'source', 'summary', 'series'].map((k) => [k, { type: 'string' }])) });
if (!file || !['dev', 'study', 'life'].includes(v.section) || !/^[a-z0-9-]+$/.test(v.slug ?? '') || !v.title || !/^\d{4}-\d\d-\d\d$/.test(v.date ?? '')) {
  console.error('사용법: npm run add -- <파일> --section dev|study|life --slug 영문-주소 --title 제목 --date YYYY-MM-DD'); process.exit(1);
}
const ext = path.extname(file);
if (!['.html', '.md'].includes(ext)) { console.error('html 또는 md 파일만 넣을 수 있습니다'); process.exit(1); }
let body = fs.readFileSync(file, 'utf8');
// Claude 문서에서 내보낸 마크다운은 첫 제목과 날짜 줄이 페이지 제목과 겹치므로 뺀다.
if (ext === '.md') body = body.replace(/^# .*\n+/, '').replace(/^\d{4}년 .*@\S+\n+/, '');
const text = (ext === '.html' ? body.match(/<p[^>]*>([\s\S]*?)<\/p>/)?.[1] ?? '' : body.split('\n').find((l) => l && !/^[#|>-]/.test(l)) ?? '').replace(/<[^>]+>|\*\*/g, '').trim();
const summary = v.summary ?? text.match(/^.{20,120}?[.?!](?=\s|$)/)?.[0] ?? text.slice(0, 110);
const q = JSON.stringify;
const out = path.join('drafts', v.section, `${v.slug}${ext}`);
if (fs.existsSync(out) || fs.existsSync(out.replace('drafts', 'content'))) { console.error(`이미 있는 주소입니다: ${out}`); process.exit(1); }
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, `---\ntitle: ${q(v.title)}\ndate: ${q(v.date)}\nsummary: ${q(summary)}\n${['series', 'source'].map((k) => (v[k] ? `${k}: ${q(v[k])}\n` : '')).join('')}---\n${body}`);
console.log(`넣었습니다: ${out}`);
const hits = scan(body);
if (hits.length) console.log(`공개하기 전에 확인할 표현:\n  ${hits.join('\n  ')}`);
