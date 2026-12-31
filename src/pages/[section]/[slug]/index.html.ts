// 인터랙티브 HTML 글. 원본 문서와 스크립트를 그대로 두고 위아래에 띠만 끼워 넣는다.
import { allPosts, esc, relink, type Post } from '../../../lib/posts';
import { bandFoot, bandTop, fontFace, themeBoot } from '../../../lib/chrome';

export const getStaticPaths = () =>
  allPosts().filter((p) => p.kind === 'html').map((post) => ({ params: { section: post.section.id, slug: post.slug }, props: { post } }));

export function GET({ props }: { props: { post: Post } }) {
  const { post } = props;
  const posts = allPosts();
  const head = `<title>${esc(post.title)} | woo94</title>
<meta name="description" content="${esc(post.summary)}">${post.draft ? '<meta name="robots" content="noindex">' : ''}
<script>${themeBoot}</script><style>${fontFace()}</style>`;
  const html = relink(post.body.trimStart(), posts)
    .replace(/<meta name="claude:search"[^>]*>\s*/, '')
    .replace(/<title>[\s\S]*?<\/title>/, () => head)
    .replace(/<body[^>]*>/, (b) => b + bandTop(post))
    .replace(/<\/body>(?![\s\S]*<\/body>)/, () => bandFoot(post, posts) + '</body>');
  return new Response(html, { headers: { 'content-type': 'text/html; charset=utf-8' } });
}
