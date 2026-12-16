# Y2K CANON 카드 (꾹 눌러봐 Y2K)

누끼 딴 인물 사진으로 만든 Y2K 퓨처리즘 포스터를 **두께 있는 3D 카드 웹페이지**로 만든 프로젝트.
claude.ai 채팅에서 작업하던 걸 Claude Code로 옮겨 이어서 작업한다.
사용자는 한국어로 대화한다. 답도 한국어로, 짧고 쉽게.

## 작업 규칙 (사용자가 직접 정한 것)
- **지시하지 않은 건 바꾸지 말 것.** 요청받은 부분만 고치고, 그 밖에 손댄 게 있으면 꼭 말할 것.
- 페이지 버튼과 안내 문구는 **일본어**, 버튼은 **Y2K 퓨처리즘 스타일**(크롬 알약, 무지개 테두리).
- 돈(크레딧)이 드는 그림·영상 생성은 **실행 전에 예상 비용부터** 말할 것. 결제·충전은 하지 말 것.
- 할 수 없는 일은 먼저 안 된다고 말할 것.

## 폴더 구조
```
site/            실제 페이지 (이 폴더만 있으면 페이지가 돌아감)
  index.html     페이지 전체 (Three.js r128 CDN, Google Fonts). 레이어 위치는 안의 `const LAY=` 에 들어 있음
  base.jpg       카드 앞면 바닥층: 물방울 파란 배경 + 오른쪽 흰 세로띠(파란 세로글씨 CANON IXY DIGITAL 50) + 인물 그림자
  person.png     인물(흰 스티커 테두리 포함). 카드 위로 220px까지 튀어나오게 만든 층
  title.png      왼쪽 위 초록 CANON(남색 테두리) + 흰 글씨 敏感なカメラ(남색 테두리). 인물보다 위층
  sensitive.png  분홍 버블 SENSITIVE 글씨 + 반짝이 장식 (사용자가 준 이미지에서 따낸 것)
  camera.png     은색 디카(액정: 티셔츠 연두색 + 입체 외계인 + AUTO/배터리/[36]/날짜 표시)
  snap.jpg       디카 셔터 누르면 액정에 뜨는 사진
  ic/*.png       입체(두께) 아이콘 7개 + 반응용 변형 이미지(다마고치 얼굴 4종, 로딩 단계, 외계인 눈감음)
  bg.jpg         페이지 뒤 배경(은빛 유리 빛줄기). CSS로 두 겹을 엇갈려 움직임
  y2k.jpg        WebGL 안 될 때 보이는 평면 대체 이미지
  layers.json    레이어 위치 정보 (export.py가 만듦)
src/
  uploads/       사용자가 준 원본 이미지들
  intermediate/  누끼·정리된 중간 소재 (person_final2.png = 인물 누끼, camera.png/screen.npy = 디카 누끼와 액정 영역, icons/ = 아이콘 시트에서 하나씩 자른 것, sens_new.png = SENSITIVE 누끼)
  export.py      소재로 site/ 의 레이어 이미지 전부 다시 만드는 스크립트
  embed_layers.py  layers.json 을 index.html 에 다시 넣는 스크립트
  record_video.py  페이지를 9:16 MP4로 녹화하는 스크립트
  fonts/         Audiowide.ttf
output/          영상 flow.mp4(카드1→2→블루스크린), 전체 화면 이미지 card1/card2_full_pc.png·_phone.png, 예전 영상 Y2K_card_interaction.mp4, 평면 미리보기
```

## 페이지 미리보기
```
cd site
python -m http.server 8000
```
브라우저에서 http://localhost:8000 (파일을 더블클릭해서 열면 이미지 로딩이 막힘).

## 페이지 기능 (index.html)
- 카드: Three.js. 두께 있는 둥근 카드, 옆면(두께)은 검정 광택(예전 무지갯빛 크롬), 뒷면은 카드2와 같은 검정 바탕 + 꽃 + 글자 로고(site/back_flower.png, back_logo.png). 예전 홀로그램 CANON 뒷면은 src/index_card1_before_blackback.html 에 남아 있음
- 층 순서(앞쪽이 위): 바닥(base) < 아이콘 < 인물 < 제목(CANON) < SENSITIVE < 디카. 층마다 z 높이가 달라 기울이면 입체감
- 문지르면 모든 층이 말랑하게 눌림(셰이더, 눌린 자국은 서서히 복구). 아이콘·디카 위에서는 눌림 대신 손가락 커서
- 잡아당기면 회전, 놓으면 관성 후 가까운 면(앞/뒤)으로 돌아옴. 마우스 위치 따라 살짝 기울어짐
- 아이콘 클릭 반응: 다마고치 얼굴 바뀜 / CD 회전 / 외계인 눈 깜빡 / 로딩 게이지 차고 Complete! / 편지 하트 / 나비 날아갔다 옴 / 헤드셋 음표(소리 없음)
- SENSITIVE 글자 사이 보라색 배경은 잘라냄(글자 사이로 카드 배경이 보임, 띠 바깥 별·하트·물방울은 그대로). src/cut_sensitive.py (원본 src/intermediate/sensitive_before_cut.png → intermediate/sensitive_cut_noglow.png, 손으로 지우는 곳은 keep[...]=0 줄)
  그 위에 I GIVE UP 처럼 글자 뒤 반짝이 빛번짐(연보라·분홍 반투명 + 반짝이 가루 + 하늘빛 별)으로 글자 사이를 살짝 채움: src/glow_sensitive.py → site/sensitive.png (번지는 정도 GROW, 진하기 A_MAX, 별 N_STAR, 가루 N_DUST). 빛번짐 없는 것: intermediate/sensitive_cut_noglow.png
- SENSITIVE 글자는 계속 흔들림(index.html 의 wobble('sensitive',t), 동작 줄이기 설정이면 멈춤. 바꾸기 전: src/index_card1_before_wobble.html)
- 디카 클릭: 화면 하얀 플래시 + 액정에 snap.jpg 3초
- 위 문구(ぎゅっと押してみて, 안내)와 아래 버튼 4개는 사용자 요청으로 카드1·2 모두 삭제함(지금은 카드만 있음, 뒷면은 잡아 돌려서 봄). 삭제 전: src/index_card1_before_nobuttons.html, card2/src/index_before_nobuttons.html
- 페이지 전체(카드1·2 같음, site/xp.css + site/xp.js, card2/site 에도 같은 파일): 진짜 같은 윈도우 바탕화면 + 작업표시줄 + 미디어 플레이어 창
  - 바탕: desk/wall.jpg(원본 사진을 EDSR로 4배 선명하게 → 아이콘 줄은 옆 그림을 거울로 뒤집어 채움) + desk/icons/iNN.png(아이콘 그림만 GrabCut 으로 오림) + 아이콘 이름은 진짜 글자(Tahoma). 아이콘 누르면 파랗게 선택됨
    만드는 스크립트: src/make_desk_icons.py (4배 사진 src/intermediate/desktop_x4.png 필요, 아이콘 이름 목록도 여기), 아이콘 위치 src/intermediate/desk_icons.json → xp.js 안 ICONS
  - 작업표시줄: start 버튼·트레이 아이콘은 사진 조각(desk/start.png, tray.png), 'Windows Media Player' 작업 버튼과 시계(실제 시간)는 진짜 글자
  - 미디어 플레이어 창(#wmp): wmp/top.png(제목줄·메뉴) + 가운데 검정 화면에 카드 + wmp/bot.png(조작부). 원본 src/uploads/wmp_window.jpg, 조각은 src/make_wmp_and_desk.py 앞부분
  - 재생 버튼: 소리 없음(사용자 요청으로 노래 뺌). 재생/일시정지 버튼 모양, 재생바 손잡이 이동, 윗줄 '再生中: 곡이름 시간'만 나옴. 곡 이름·길이는 각 index.html 의 window.XP_SONG (title, len)
  - 재생 누르면 재생바 밑(볼륨 오른쪽)에 곡 정보 'Sensitive - Clark Rainbow' 가 뜸(카드1만. XP_SONG 의 sub 글자, subUrl 누르면 YouTube Music 채널 새 탭). 카드2는 sub 가 없어 안 뜸. 위치는 xp.css 의 #wmp .sub
  - 카드를 넘어가도 플레이어 내용 유지: 넘어갈 때(__goCard 안 window.__xpSave) 곡·재생 위치·재생 상태를 window.name 에 적고, 도착한 쪽 xp.js 가 이어서 재생·표시(카드1 곡이 카드2에서도 계속). 재생 안 했으면 각 카드 자기 곡. 새로고침하면 원래대로. 넣기 전: src/xp_before_carry.js
  - 플레이어 화면(카드 뒤)은 회색 #8a8a8a (xp.css). 창 크기는 xp.css 의 #wmp width (지금 min(78vw,470px,화면높이 기준 x0.78), 예전 min(96vw,600px,..)). 창 속 카드 둘레 여백은 index.html fit() 의 CH*1.2, CW*1.28 (예전 1.3/1.4, 작을수록 카드가 큼)
  - 카드1만: 스티커 캐릭터 5명(site/girls/g0~4.png, 원본 src/uploads/girls_stickers.jpg, 오린 것 src/intermediate/girls/)이 바탕화면 위를 돌아다님. 화면 끝(작업표시줄 위)과 서로에게 부딪히면 튕김. 플레이어 창 뒤로 지나감. site/girls.js (크기 S, 속도 sp)
  - 에러 창은 플레이어 창 뒤, 바탕화면 위에 뜸. 블루스크린 0.65초 전에 플레이어 창이 닫힘(살짝 작아지며 사라짐, 작업표시줄 버튼도 없어짐) → 바탕·작업표시줄이 블루스크린으로 바뀜. card2/site/index.html 의 verify() 끝부분
- 카드 눌림 효과: 예전보다 약하게(깊이 x0.45, 반경 .075, 자국 회복 빠르게). 바꾸기 전: src/index_card1_before_wmp.html, card2/src/index_before_wmp.html
- 디카 액정 화면: 고양이 사진(src/uploads/lcd_cat.webp, 고양이 쪽으로 당겨 자름) + AUTO/배터리/[36]/날짜. 외계인 없앰. src/cat_lcd.py 가 site/camera.png·y2k.jpg 의 액정 부분만 덮어씀(원본은 src/intermediate/camera_layer_before_cat.png, y2k_before_cat.jpg). export.py 는 소재(camera.png 중간파일)가 없어 다시 못 돌림
- "동작 줄이기" 설정이면 배경 움직임 등 꺼짐

## 이미지 레이어 다시 만들기 (그림을 바꿀 때만)
프로젝트 루트에서:
```
pip install opencv-python numpy cairocffi
python src/export.py
python src/embed_layers.py
```
- cairocffi는 cairo 라이브러리가 필요함(Windows는 GTK cairo DLL 설치 필요). 안 되면 Pillow로 그리는 부분을 바꾸거나 WSL에서 실행.
- 글꼴 Archivo Black, Anonymous Pro, Noto Sans CJK JP, Audiowide(src/fonts)가 시스템에 설치돼 있어야 함.
- 주요 위치 값은 export.py 안에 있음: 아이콘 배치 `layout=[...]`(이름, 중심x, 중심y, 크기, 기울기), 인물 `PS2`(배율)·`PX2`·`PY2`, CANON `CX0,CY0`, 敏感なカメラ 글자 크기 `set_font_size(40)`, SENSITIVE 위치 `sy0_ = 1045...`, 디카 위치 `place(camR,548,...)`.
- 카드 이미지 기준 크기 1080x1440px. 페이지에서 카드는 3x4 단위.

## 영상 녹화
```
pip install playwright && playwright install chromium   (ffmpeg 필요)
python src/record_video.py test 90,300,470   # 확인용 프레임만
python src/record_video.py                   # 전체 → output/card_tmp.mp4
```
- 9:16, 1080x1920, 30fps, 약 25초, 소리 없음. 하얀 동그라미 커서는 녹화용 표시.
- 순서: 혼자 흔들림 → 얼굴 문지르기 → 잡아당겨 회전 → 아이콘 8번 클릭 → 디카 셔터 → キラキラ 켜고 카드 3번 클릭 → 뒤집기 → 정면. 순서·시간은 스크립트의 timeline 부분에서 수정.
- 반드시 가짜 시계를 `pause_at` 으로 멈춘 뒤 `run_for` 로 진행해야 함(안 그러면 애니메이션이 너무 빨리 지나감).

## 원본 소재 (src/uploads)
person_original.jpg(인물), camera_original.jpg(디카+크롬별), chrome_stars.jpg, y2k_icons_sheet.png(아이콘 시트, 투명배경),
bg_water_blue_card.png(현재 카드 배경), bg_silver_glass_page.png(현재 페이지 배경), sensitive_pink.png(현재 SENSITIVE),
bg_blue_y2k_old.png / bg_purple_old.png(예전에 쓰던 배경)

## 지금까지 결정된 것 (바꾸라는 말 없으면 유지)
- 아이콘은 다마고치, CD, 외계인, 헤드셋, 로딩창, 편지, 나비 7개만. 크롬 별 아이콘은 쓰지 않음
- 아이콘은 인물만 빼고 다른 것들 위에 오는 게 원래 요청이었음(현재 3D 페이지에서는 인물·글자·디카 아래 층)
- 인물 흰 스티커 테두리 유지, 인물 화질은 원본(저화질 효과는 되돌림)
- 오른쪽에만 흰 세로띠(왼쪽 띠는 없앰)
- claude.ai 아티팩트 "꾹 눌러봐 Y2K"로도 올라가 있지만, 앞으로는 이 폴더 파일이 원본

## 카드2 (card2/ 폴더, ON REPEAT)
- 카드1과 같은 3D 페이지 구조. `card2/site/` 가 페이지, `card2/src/export2.py` 한 번 실행하면 레이어 이미지 + index.html 의 LAY 까지 갱신(card2 폴더에서 `python src/export2.py`).
- 소재: src/uploads (person_original.jpg, bg_green_card.webp, icons_green_sheet.webp, walkman_original.jpg). 누끼: src/intermediate (person_cut.png, ic_*.png, walkman.png)
- 구성: 하늘·초록 언덕 배경(src/uploads/bg_sky_hill_card.jpg, 예전 초록 물방울은 bg_green_card.webp) / 파란 크롬 SONY + 敏感なMP3 / 부풀린 크롬 글씨 ON REPEAT(지금은 숨김: export2.py 의 SHOW_WORD=False) / 파란 워크맨 NW-S615F(두께·둥근 모서리·광택·헤어라인 질감은 src/walkman3d.py, 액정 그림은 그대로) / 오른쪽 흰 띠 SONY NW-S615F
- 아이콘: 지금은 없음(layout=[]). 네잎클로버·예전 8개 위치는 export2.py 의 layout 주석에 남아 있음
- 워크맨 클릭: 액정에 재생 화면(さいせいちゅう, 이퀄라이저) 4초 + 음표
- 인물 사진: person2_original.jpg(하늘색 저지, 누끼 src/intermediate/person2_cut.png, 배율 PS=1.25). 예전 사진 person_original.jpg
- 인물 사진은 왼쪽 아래 바닥에 붙임(PX=0, PY=H-사진높이). 잘린 아래·왼쪽 선은 카드 끝과 겹쳐 안 보임, 잘린 윗변엔 흰 스티커 테두리
- 왼쪽 아래 뉴스 자막 박스(caption.png): 위 흰 줄 'Hanni, 22歳', 아래 파란 박스 '時々、私と世界が / 戦っているような気がするんです'. export2.py 의 CAP_NAME, CAP_LINES 로 수정. 글꼴 M PLUS 1p
- 앞면 형식(지금): 이미지 고르기 캡차 화면. 위 파란 칸 'Click anywhere / Trust your instincts' + 오른쪽 작은 그림(아래 그림 칸 사진 = 하늘 배경+인물을 작게. 예전 고양이 사진은 카드1 디카 액정으로 감), 가운데 3x3 그림 칸(배경·인물이 칸으로 나뉨, 제목·자막은 칸 위에 그대로), 아래 줄 새로고침/헤드폰/정보 아이콘 + VERIFY 버튼(워크맨에 안 가리게 x=440). 워크맨은 칸과 상관없이 맨 위 그대로
- I GIVE UP! 글씨(giveup.png): 분홍 버블 크롬, 인물 오른쪽 머리에 -14도 비스듬히(오른쪽이 내려감), z 0.09(자막·워크맨 아래), 카드1 SENSITIVE 처럼 계속 흔들림(wobble('giveup',t)). 지금 그림은 빛번짐 버전 src/uploads/giveup_text2.webp → src/cut_giveup2.py(회색 배경 빼고 빛번짐은 반투명으로 남김) → intermediate/giveup2_cut.png. 예전 그림 giveup_text.webp / cut_giveup.py. 위치·크기는 export2.py 의 GU_W,GU_ANG,GU_CX,GU_CY. 넣기 전: card2/src/export2_before_giveup.py, card2/src/index_before_giveup.html
- VERIFY: 칸을 1개 이상 체크하고 누르면 버튼이 눌린 모양(진한 파랑, 살짝 작아짐)이 되고, 2초 뒤 에러 창(error.png, 원본 src/uploads/error_window.jpg)이 카드 뒤에 1개 → 1초 뒤 2·3개 → 그다음부터는 끊김 없이 쭉 빨라지며(간격 x0.87씩, 최소 25ms) 모두 59개 뜨다가(index.html verify() 의 times, dt. 예전 묶음식 1·2·4·8·16·28 은 card2/src/index_before_errorflow.html) 배경이 블루스크린(bsod.jpg, 원본 src/uploads/bsod.jpg)으로 바뀜(html.bsod). 체크 없이 누르면 아무 일 없음. 새로고침하면 원래대로. 클릭 영역은 LAY.verify
- 칸 체크: 3x3 칸을 누르면 흰 테두리+옅은 파랑+왼쪽 위 파란 체크, 다시 누르면 해제. index.html 의 tiles/tileAt/updTiles. 칸 위치는 LAY.grid (export2.py 가 넣음). 체크 넣기 전 백업: card2/src/export2_before_tilecheck.py, card2/src/index_before_tilecheck.html
- 캡차 전 버전 스크립트: card2/src/export2_before_captcha.py (오른쪽 흰 세로띠 SONY NW-S615F 는 캡차 형식에서 빠짐)
- 뒷면: 검정 바탕 + 가운데 무지개 꽃(site/back_flower.png) + 아래 글자 로고(site/back_logo.png). index.html 의 drawBack 에서 그림. 카드 옆면(두께)도 검정 광택(edgeMat, 바꾸기 전: card2/src/index_before_blackedge.html). 원본 src/uploads/back_flower.jpg, back_logo.jpg
- claude.ai 아티팩트 "카드2 ON REPEAT" (slug 6fcf85da-945b-498c-93f1-dbf38c7858cd)로도 올라가 있음. 원본은 card2/ 폴더

## 카드1·2 연결 (linked/)
- 카드1 디카 클릭: 플래시 + 액정에 카드2 작은 사진(site/lcd_next.jpg) → 1.1초 뒤 하얗게 덮이며(0.22초) 카드2로 이동
- 카드2 워크맨 클릭: 음표 + 액정에 카드1 작은 사진(card2/site/lcd_next.jpg) → 1.1초 뒤 하얗게 덮이며 카드1로 이동. 도착한 쪽은 하얀 화면에서 0.45초 동안 밝아짐(#flash)
- 액정 사진은 src/make_lcd_thumbs.py 가 각 카드의 y2k.jpg 로 만듦(build_linked.py 가 자동 실행). 카드1의 snap.jpg, 카드2의 재생 화면(drawLcd)은 지금 안 쓰임
- 각 index.html 의 `const NEXT_CARD=` 가 갈 곳(카드1: 'card2/index.html', 카드2: '../index.html'). 시간은 __goCard(NEXT_CARD, 1100) 의 숫자
- `python src/build_linked.py` → linked/ (카드1이 맨 위, 카드2는 linked/card2/). 미리보기는 linked 에서 http.server
- site/ 나 card2/site/ 를 따로 열면 다른 카드로 넘어가는 링크는 깨짐(연결본은 linked/ 로 볼 것)
- claude.ai 아티팩트 "Y2K 카드 1·2" (slug ffc0cc56-b976-4475-8b02-69f251efe6dc) = 연결본. 예전 "꾹 눌러봐 Y2K", "카드2 ON REPEAT" 아티팩트는 연결 전 버전 그대로
- record_video.py 는 디카 셔터 장면에서 카드2로 넘어가므로, 녹화하려면 손봐야 함
- 연결본 흐름 영상: `python src/build_linked.py` 후 `node src/record_flow.js` → output/flow.mp4 (확인용: `node src/record_flow.js test 60,300`). Node 용 playwright + ffmpeg 필요.
  순서: 카드1 → 카드 한 바퀴 돌리기 → 나비·로딩창 아이콘 → 재생 → 다마고치 → 디카 → 카드2 → 칸 4개 체크 → VERIFY → 에러 → 창 닫힘 → 블루스크린 1.5초 후 끝. 9:16 1080x1920 30fps
  커서: 윈도우 화살표, 버튼·아이콘·칸 위에서는 손가락(직접 그린 SVG, record_flow.js 의 ARROW/HAND). 블루스크린에서는 숨김
  소리: 마우스 딸깍(누를 때·뗄 때) + 버튼 위에서 누르면 '톡' 버튼 소리 + 에러 창 뜰 때마다 '띠-동'. src/click_audio.py 가 직접 합성(무료) → 녹화 끝에 자동으로 영상에 합침. 크기는 VOL(2번째 영상보다 약 40% 작게)
  페이지 자체에는 소리 없음(영상에만)
  linked/ 를 메모리에서 고쳐(위치 훅 window.__rec) 띄우므로 서버가 따로 필요 없음. 인터넷에서 three.js 를 못 받는 곳이면 THREE_JS=three.min.js경로 를 붙여 실행
