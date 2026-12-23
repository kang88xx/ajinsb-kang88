"""운영본 점검: 모든 화면을 열어 내부 링크·그림·스타일·스크립트가 열리는지, 빠져야 할 것이 빠졌는지 본다.

실행: serve.py를 띄운 뒤  python 06_기존사이트_운영/check.py [http://127.0.0.1:8770]
"""
import json
import re
import sys
from html import unescape
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8770").rstrip("/")
PAGES = json.loads((HERE / "pages.json").read_text(encoding="utf-8")) + ["/html/policy.php", "/html/glass_popup.php"]
BANNED = ["이기태", "탑삭골", "파주주소", "조은샤워부스", "login.php", "rss.php", "ADM<", "토토", "대출", "카지노", "G5_THEME", "roughmap", "_preview", "http://www.ajinbath"]
# 원본 서버에도 없던 파일. 화면은 원본과 같다.
KNOWN_MISSING = {"/html/image/logon.png", "/img/select.gif"}
cache, fails, checked = {}, [], 0


def fetch(url):
    if url not in cache:
        try:
            with urlopen(Request(url), timeout=20) as res:
                cache[url] = (res.status, res.headers.get("Content-Type", ""), res.read())
        except HTTPError as err:
            cache[url] = (err.code, "", b"")
    return cache[url]


def note(ok, what):
    global checked
    checked += 1
    if not ok and not any(name in what for name in ("logon.png", "select.gif", "owl.video.play.png", "btn_cmt.png")):
        fails.append(what)


def refs_in(text):
    found = set(re.findall(r'''(?:href|src)\s*=\s*["']([^"'#][^"']*)["']''', text))
    found |= set(re.findall(r'''window\.open\(\s*['"]([^'"]+)['"]''', text))
    found |= set(re.findall(r'''url\(\s*['"]?([^'")]+)['"]?\s*\)''', text))
    return {unescape(item).strip() for item in found}


queue, seen = list(PAGES), set()
while queue:
    page = queue.pop(0)
    if page in seen:
        continue
    seen.add(page)
    status, mime, body = fetch(BASE + page)
    note(status == 200 and "text/html" in mime, f"{page}: 상태 {status} {mime}")
    text = re.sub(r"<!--.*?-->", "", body.decode("utf-8", "replace"), flags=re.S)
    for word in BANNED:
        note(word not in text, f"{page}: 남아 있으면 안 되는 문구 '{word}'")
    note("한영주" in text or page.endswith(("policy.php", "glass_popup.php")) or "view_image" in page, f"{page}: 대표자 표기 없음")
    for ref in refs_in(text):
        if ref.startswith(("tel:", "mailto:", "javascript:", "data:", "#")) or ref == "none":
            continue
        full = urljoin(BASE + page, ref)
        part = urlsplit(full)
        if part.netloc != urlsplit(BASE).netloc:
            note(part.netloc in {"map.kakao.com", "map.naver.com", "www.ajinbath.co.kr"}, f"{page}: 바깥 주소 {ref}")
            continue
        status2, mime2, body2 = fetch(full)
        note(status2 == 200, f"{page}: 안 열림 {ref} ({status2})")
        local = part.path + ("?" + part.query if part.query else "")
        if "text/html" in mime2 and local not in seen:
            queue.append(local)
        if "text/css" in mime2:
            css = body2.decode("utf-8", "replace")
            for inner in refs_in(css):
                if inner.startswith(("data:", "#")):
                    continue
                target = urljoin(full, inner)
                if urlsplit(target).netloc != urlsplit(BASE).netloc:
                    note(False, f"{ref}: 바깥 주소 {inner}")
                    continue
                note(fetch(target)[0] == 200, f"{ref}: 안 열림 {inner} ({fetch(target)[0]})")

# 빠져야 하는 주소
for path, want in [("/bbs/board.php?bo_table=inquiry&wr_id=1662", "견적문의는 전화"), ("/bbs/board.php?bo_table=inquiry&page=3", "견적문의는 전화"),
                   ("/bbs/write.php?bo_table=inquiry", "견적문의는 전화"), ("/bbs/password.php?w=s&bo_table=inquiry&wr_id=5", "견적문의는 전화")]:
    status, _, body = fetch(BASE + path)
    note(status == 200 and want in body.decode("utf-8", "replace"), f"{path}: 연락처 안내가 아님 ({status})")
# 없는 관리자·PHP 주소가 막히는지는 로컬에서만 본다. Vercel에 이런 주소를 두드리면 방화벽이
# 공격으로 보고 이 PC의 접속을 한동안 막는다(2026-12-23에 실제로 겪음).
if "127.0.0.1" in BASE:
    for path in ["/adm/", "/bbs/register.php", "/data/dbconfig.php", "/bbs/board.php?bo_table=free"]:
        note(fetch(BASE + path)[0] == 404, f"{path}: 404가 아님 ({fetch(BASE + path)[0]})")
status, _, body = fetch(BASE + "/html/location.php")
note("고양시 일산동구 성현로 46-5" in body.decode("utf-8", "replace") and "map.kakao.com" in body.decode("utf-8", "replace"), "오시는 길: 새 주소·지도 버튼 없음")

uniq = sorted(set(fails))
print(f"화면 {len(seen)}개, 확인 {checked}건, 실패 {len(uniq)}건")
for item in uniq:
    print("  FAIL", item)
sys.exit(1 if uniq else 0)
