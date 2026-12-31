import { defineConfig } from 'astro/config';

// woo94woo94.github.io 저장소면 base는 '/'. 다른 이름의 저장소면 BASE=/저장소이름 으로 빌드한다.
export default defineConfig({
  site: process.env.SITE ?? 'https://woo94woo94.github.io',
  base: process.env.BASE ?? '/',
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: 'never' },
  devToolbar: { enabled: false },
});
