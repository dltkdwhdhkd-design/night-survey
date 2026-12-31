# 야간조사반
한밤의 폐교에서 장비로 증거를 모아 열두 귀신 가운데 누구인지 밝히고 살아 나오는 1인칭 조사 게임. 한 조 네 명까지, 혼자 연습도 된다.

- `index.html` : 게임 본편. 혼자 조사, 조 만들기, 방 번호로 들어가기, 선생님 방(최대 4조 16명, QR, 조 나누기, 조별 지도와 정신력 보기, 멈춤)
- `src/main.js` 시작 화면과 판 진행, `src/play.js` 1인칭 현장, `src/ui.js` 수첩·차량·결과, `src/teach.js` 선생님 화면
- `src/site.js` 차량의 현장 지도, `src/tut.js` 튜토리얼, `src/mirror.js` 비치는 벽거울
- `src/sim.js` 판을 굴리는 심판(방을 연 기기에서만 돈다), `src/data.js` 귀신·증거·장비·난이도 값, `src/nav.js` 길 찾기, `src/host.js`·`src/net.js` 접속
- `models/bld/` 1·2층 건물, 장비, 조원 모델. `tools/bld/` 만드는 스크립트. 건물 형상을 바꾸면 `bake2.py` 로 조명을 다시 굽는다
- 주소 뒤 `?q=lite` 가볍게, `?q=high` 좋게

## 그 밖의 화면
- `school.html` : 폐교 둘러보기. 건물 바깥과 2층 복도를 손전등 들고 걷는다 (`?p=in` 복도부터, `?q=lite` 태블릿용, `?q=high` 고화질)
- `sounds.html` : 음악과 효과음 모아 듣기. 실제 녹음과 공개 음원을 `tools/sound2/pack.py` 로 다듬어 넣었다. 출처는 `CREDITS.md`
- `ghost.html` : 귀신 형체 1 보기(서 있기, 쳐다보기, 걸어오기, 쫓아오기, 비명, 밝게 살펴보기, 뼈대 보기)
- `art-request.html` : 이미지 AI 요청서
- `src/ghost.js` : 형체 불러오기, 동작, 머리카락·옷자락 물리
- `models/ghost1/` : 모델과 질감. `ghost1-lite.glb` 는 태블릿용
- `src/env.js` : 폐교 안팎 모델과 외벽 재질(칠·옛 칠·미장·벽돌을 겹쳐 벗겨짐 지도로 섞음)
- `src/sound.js` : 상황 따라 겹치는 음악, 자리에서 나는 효과음
- `src/walk.js` : 둘러보기 화면
- `models/ext/`, `models/school/` : 외관, 복도 모델과 구운 조명. `tex/` 질감, `tex/lite/` 태블릿용
- `tools/env/` : 폐교를 만드는 스크립트
- `tools/ghost1/` : 모델을 만드는 스크립트(Blender `bpy`, numpy). `sculpt2.py` 가 얼굴·몸의 뼈, 힘줄, 주름을 깎는다
- 인체 원형: MakeHuman 기본 메시와 형태 자료(CC0). three.js(MIT)
