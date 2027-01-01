# woo94 홈페이지

Astro로 만든 정적 사이트입니다. 배포 대상은 GitHub Pages입니다.

| 하고 싶은 일 | 방법 |
| --- | --- |
| 작업하며 보기 | `npm install` 후 `npm run dev` (비공개 초안과 빈자리까지 보입니다) |
| 파일로 미리보기 | `npm run preview:all` 후 `dist-preview/index.html` 열기 |
| 글 넣기 | `npm run add -- 파일.html --section study --slug llm-basics --title "제목" --date 2026-12-30` |
| 글 공개하기 | `drafts/<분야>/`의 파일을 `content/<분야>/`로 옮기기 |
| 공개용 빌드 | `npm run build` (`content/`의 글만 들어갑니다) |
| 사이트에 올리기 | `main`에 푸시하면 GitHub Actions가 https://woo94woo94.github.io/homepage/ 에 올립니다 |
| 소개 문구 고치기 | `src/lib/profile.ts` |
| 분야 고치기 | `src/lib/posts.ts`의 `SECTIONS` |

첫 화면의 방 그림은 `src/room/render.py`로 그리고 `src/room/encode.py`로 줄입니다(Blender의 `bpy` 필요). 문구와 만든 것은 `src/lib/profile.ts`에서 고칩니다.

첫 화면의 낮밤은 해 높이 계산(`src/lib/chrome.ts`)으로, 날씨는 `public/weather.js`가 Open-Meteo에서 15분마다 받아 정합니다. 무료 조건은 광고와 구독이 없는 개인 사이트이고, 출처 링크를 남겨야 합니다. 시간과 날씨를 골라 보는 칸은 초안 빌드에만 나옵니다.

`drafts/`와 `private-terms.txt`는 git에 올라가지 않습니다. `private-terms.txt`에 회사명 같은 단어를 한 줄에 하나씩 적으면, 공개용 빌드에 그 단어가 있을 때 빌드가 멈춥니다.
