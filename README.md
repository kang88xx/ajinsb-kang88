# 아진샤워부스 홈페이지 (ajinbath.co.kr)

기존 홈페이지를 PHP·DB 없이 열리는 정적 파일로 옮긴 운영본이다. Vercel에 올린다.

- `public/` 사이트 파일. 직접 고치지 않는다. 원본 보관본에서 `build_live.py`로 다시 만들어 덮어쓴다(이 저장소 밖에 있다).
- `vercel.json` 옛 주소(`/html/pro1.php`, `/bbs/board.php?bo_table=gallery&wr_id=24` 등)를 정적 파일로 잇는 규칙.
- `serve.py` 로컬에서 열어 보기: `python serve.py` 후 http://127.0.0.1:8770/
- `check.py` 링크·그림 점검: `python check.py`

지금은 검색 차단 상태다(`robots.txt`, `X-Robots-Tag`). 도메인을 연결하고 https를 확인한 뒤 푼다.
