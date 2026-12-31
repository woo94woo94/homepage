import fs from 'node:fs';
import path from 'node:path';
import matter from 'gray-matter';
import { Marked } from 'marked';
import katex from 'katex';

/** 분야. 더하려면 여기에 한 줄을 더하고 content/ 아래에 같은 이름의 폴더를 만든다. */
export const SECTIONS = [
  { id: 'dev', name: '개발' },
  { id: 'study', name: '공부' },
  { id: 'life', name: '일상' },
] as const;
export type Section = (typeof SECTIONS)[number];

export interface Post {
  section: Section; slug: string; title: string; date: string; summary: string;
  series?: string; source?: string;
  kind: 'html' | 'md'; body: string; draft: boolean; href: string;
}

export const showDrafts = !!process.env.DRAFTS;
const base = (process.env.BASE ?? '/').replace(/\/?$/, '/');
export const url = (p = '') => base + p.replace(/^\//, '');

function readDir(root: string, draft: boolean): Post[] {
  return SECTIONS.flatMap((section) => {
    const d = path.join(process.cwd(), root, section.id);
    if (!fs.existsSync(d)) return [];
    return fs.readdirSync(d).filter((f) => /^[a-z0-9-]+\.(html|md)$/.test(f)).map((f): Post => {
      const { data, content } = matter(fs.readFileSync(path.join(d, f), 'utf8'));
      for (const k of ['title', 'date', 'summary']) if (!data[k]) throw new Error(`${root}/${section.id}/${f}: ${k} 값이 없습니다`);
      const slug = f.replace(/\.\w+$/, '');
      return {
        section, slug, title: String(data.title), summary: String(data.summary), series: data.series,
        source: data.source,
        date: data.date instanceof Date ? data.date.toISOString().slice(0, 10) : String(data.date),
        kind: f.endsWith('.html') ? 'html' : 'md', body: content, draft, href: url(`${section.id}/${slug}/`),
      };
    });
  });
}

/** 최신 글이 먼저 온다. */
export function allPosts(): Post[] {
  const posts = [...readDir('content', false), ...(showDrafts ? readDir('drafts', true) : [])];
  const seen = new Set<string>();
  for (const p of posts) {
    if (seen.has(p.href)) throw new Error(`주소가 같은 글이 두 개입니다: ${p.href}`);
    seen.add(p.href);
  }
  return posts.sort((a, b) => b.date.localeCompare(a.date) || a.title.localeCompare(b.title, 'ko'));
}

export const fmtDate = (d: string) => {
  const [y, m, day] = d.split('-').map(Number);
  return `${y}년 ${m}월 ${day}일`;
};
export const esc = (s: string) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

/** 비공개 claude.ai 문서 링크는 사이트 안의 글로 바꾸고, 해당 글이 없으면 링크만 걷어 낸다. */
export function relink(html: string, posts: Post[]): string {
  const map = new Map(posts.filter((p) => p.source).map((p) => [p.source!, p.href]));
  return html.replace(/<a\b[^>]*href="(https:\/\/claude\.ai\/[^"]*)"[^>]*>([\s\S]*?)<\/a>/g,
    (_, href, text) => (map.has(href) ? `<a href="${map.get(href)}">${text}</a>` : text));
}

const marked = new Marked({
  gfm: true,
  renderer: {
    code({ text, lang }) {
      if (lang === 'latex') return `<div class="math">${katex.renderToString(text, { displayMode: true, output: 'mathml', throwOnError: false })}</div>`;
      return `<pre tabindex="0"><code>${esc(text)}</code></pre>`;
    },
    table(t) {
      const cell = (c: any, tag: string) => {
        const num = tag === 'td' && /^[-+−]?[\d.]+(원|%|배)?$/.test(c.text.replace(/[*,\s]/g, ''));
        return `<${tag}${num ? ' class="num"' : ''}>${(this as any).parser.parseInline(c.tokens)}</${tag}>`;
      };
      return `<div class="table" tabindex="0" role="region" aria-label="표"><table><thead><tr>${t.header.map((c) => cell(c, 'th')).join('')}</tr></thead><tbody>${t.rows.map((r) => `<tr>${r.map((c) => cell(c, 'td')).join('')}</tr>`).join('')}</tbody></table></div>`;
    },
  },
});
export const renderMd = (md: string) => marked.parse(md) as string;
