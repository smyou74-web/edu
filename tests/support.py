"""기능 중심 테스트(test_features.py)와 기대값 뜨기(capture_expected.py)가 함께 쓰는 부품.

- 데이터: 원본 서버와 같은 예제 데이터를 넣는다(셋업과 같은 `load_initial_data`). 그림은 임시 폴더(MEDIA_ROOT)에 둔다.
- 시각: 매장 영업 상태가 쓰는 현재 시각을 고정한다(`frozen_time`).
- 관찰: 화면은 사람이 보는 글(공백만 정리)과 링크(글, 주소)를 순서대로 읽는다. 태그 이름 · class 같은 HTML 세부는 보지 않는다.
  API와 사이트맵은 응답 그대로 읽는다.
"""
import contextlib
import datetime
import io
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock
from urllib.parse import quote, urljoin, urlsplit

from django.core.management import call_command
from django.db import transaction

TESTS_DIR = Path(__file__).resolve().parent
EXPECTED_DIR = TESTS_DIR / "expected"

# 매장 영업 상태를 보는 시각(현지 시각, 시간대 없음 — 원본 코드가 datetime.now()를 쓴다).
FROZEN_TIMES = {
    "2022-04-12 화 10:00": datetime.datetime(2022, 4, 12, 10, 0),
    "2022-04-13 수 10:00": datetime.datetime(2022, 4, 13, 10, 0),
    "2022-04-17 일 10:00": datetime.datetime(2022, 4, 17, 10, 0),
}
DEFAULT_TIME = FROZEN_TIMES["2022-04-13 수 10:00"]

SEARCH_TERMS = ["", "london", "lond", "chocolate", "circus", "yeast", "bread", "zzzz"]

CONTACT_PATH = "/contact-us/"
CONTACT_FORM = {
    "subject": "Opening hours",
    "your_name": "Test Visitor",
    "your_email": "visitor@example.com",
    "purpose": "Question",
    "body": "Are you open on public holidays?",
}

# 링크 주소에서 지우는 이 사이트의 호스트(예제 데이터의 사이트 127.0.0.1:8000, 테스트 클라이언트 testserver)
SITE_HOSTS = {"127.0.0.1:8000", "127.0.0.1", "testserver", "localhost", "localhost:8000"}
# 홈에서 링크를 따라갈 때 들어가지 않는 곳(화면이 아닌 곳)
NOT_SCREENS = ("/admin", "/django-admin", "/api/", "/documents/", "/static/", "/media/", "/__debug__",
               "/search", "/sitemap.xml")

SITEMAP_NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


# ---------------------------------------------------------------- 데이터 · 시각

def load_site_data():
    """원본 서버와 같은 예제 데이터를 지금 DB에 넣는다(셋업이 쓴 명령 그대로). 그림은 MEDIA_ROOT로 복사된다."""
    with contextlib.redirect_stdout(io.StringIO()):
        call_command("load_initial_data")


@contextlib.contextmanager
def frozen_time(moment):
    """매장 영업 상태(locations.models의 datetime.now())가 보는 시각을 moment로 고정한다."""
    from bakerydemo.locations import models as location_models

    class FrozenDatetime(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return moment if tz is None else moment.replace(tzinfo=tz)

    with mock.patch.object(location_models, "datetime", FrozenDatetime, create=True):
        yield


@contextlib.contextmanager
def rolled_back():
    """안에서 DB에 쓴 것(검색어 기록 · 문의 제출)을 끝나면 되돌린다. 기능마다 같은 데이터에서 시작하게 한다."""
    with transaction.atomic():
        yield
        transaction.set_rollback(True)


# ---------------------------------------------------------------- 화면 읽기

def _words(parts):
    return " ".join(" ".join(parts).split())


class _ScreenReader(HTMLParser):
    """HTML을 사람이 보는 글과 링크로 읽는다. <main> 앞(top) · 안(main) · 뒤(bottom)로 나눈다."""

    NO_TEXT = {"script", "style", "template"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.part = "top"
        self._skip = 0
        self._in_title = False
        self._title = []
        self._text = {"top": [], "main": [], "bottom": []}
        self.links = {"top": [], "main": [], "bottom": []}
        self._open_links = []

    def _add_text(self, text):
        self._text[self.part].append(text)
        for link in self._open_links:
            link[1].append(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in self.NO_TEXT:
            self._skip += 1
        elif tag == "title":
            self._in_title = True
        elif tag == "main":
            self.part = "main"
        elif tag == "a":
            self._open_links.append([attrs.get("href"), [], self.part])
        elif tag == "img" and attrs.get("alt"):
            self._add_text(" " + attrs["alt"] + " ")

    def handle_endtag(self, tag):
        if tag in self.NO_TEXT:
            self._skip = max(0, self._skip - 1)
        elif tag == "title":
            self._in_title = False
        elif tag == "main":
            self.part = "bottom"
        elif tag == "a" and self._open_links:
            href, parts, part = self._open_links.pop()
            self.links[part].append([_words(parts), href])

    def handle_data(self, data):
        if self._skip:
            return
        if self._in_title:
            self._title.append(data)
        else:
            self._add_text(" " + data + " ")

    def title(self):
        return _words(self._title)

    def text(self, part):
        return _words(self._text[part])


def site_href(href, base="/"):
    """링크 주소를 이 사이트 안의 경로로 맞춘다(호스트를 떼고 상대 주소를 푼다). 바깥 주소는 그대로 둔다."""
    if href is None or href.startswith(("#", "mailto:", "tel:", "javascript:")):
        return href
    full = urljoin("http://testserver" + base, href)
    parts = urlsplit(full)
    if parts.netloc not in SITE_HOSTS:
        return href
    path = parts.path + ("?" + parts.query if parts.query else "")
    return path + ("#" + parts.fragment if parts.fragment else "")


def read_response(response, parts=("title", "main")):
    """응답 하나를 관찰값으로 만든다: 상태 코드, 거친 주소(리다이렉트), 제목, 글, 링크."""
    final_path = response.wsgi_request.get_full_path()
    observed = {"status": response.status_code}
    if getattr(response, "redirect_chain", None):
        observed["redirects"] = [[site_href(url, final_path), code] for url, code in response.redirect_chain]
    reader = _ScreenReader()
    reader.feed(response.content.decode(response.charset or "utf-8"))
    reader.close()
    for part in parts:
        if part == "title":
            observed["title"] = reader.title()
        else:
            observed[part + "_text"] = reader.text(part)
            observed[part + "_links"] = [[text, site_href(href, final_path)] for text, href in reader.links[part]]
    return observed


def get_screen(client, path, parts=("title", "main")):
    return read_response(client.get(path, follow=True), parts)


def screen_target(href):
    """링크가 이 사이트의 화면을 가리키면 그 경로(물음표 · # 뒤는 뗀다)를, 아니면 None을 돌려준다."""
    if not href or not href.startswith("/"):
        return None
    path = urlsplit(href).path
    if not path or path.startswith(NOT_SCREENS):
        return None
    return path


def get_json(client, path):
    response = client.get(path)
    return {"status": response.status_code, "body": response.json()}


def sitemap_entries(client):
    response = client.get("/sitemap.xml")
    root = ET.fromstring(response.content)
    entries = []
    for url in root.findall("sm:url", SITEMAP_NS):
        loc = url.findtext("sm:loc", default="", namespaces=SITEMAP_NS)
        lastmod = url.findtext("sm:lastmod", default=None, namespaces=SITEMAP_NS)
        entries.append({"path": site_href(loc), "lastmod": lastmod})
    return response.status_code, entries


def _api_pages(client, endpoint):
    """API 목록을 처음부터 끝까지 넘겨 가며 읽는다(기본 한 번에 20개)."""
    results = {}
    offset = 0
    while True:
        path = endpoint if offset == 0 else f"{endpoint}?offset={offset}"
        observed = get_json(client, path)
        results[path] = observed
        body = observed["body"]
        items = body.get("items", []) if isinstance(body, dict) else []
        total = body.get("meta", {}).get("total_count", 0) if isinstance(body, dict) else 0
        offset += len(items)
        if not items or offset >= total:
            return results


# ---------------------------------------------------------------- 기능마다 관찰

def observe_k1_menu(client):
    """홈에서 링크만 따라가 닿는 화면과, 화면마다 위쪽(메뉴 · ☰ 단추 · 경로 표시)의 글과 링크."""
    screens = {}
    queue = ["/"]
    while queue:
        path = queue.pop(0)
        if path in screens:
            continue
        observed = get_screen(client, path, ("title", "top", "main"))
        screens[path] = {key: observed[key] for key in ("status", "redirects", "title", "top_text", "top_links")
                         if key in observed}
        for _, href in observed["top_links"] + observed["main_links"]:
            target = screen_target(href)
            if target and target not in screens and target not in queue:
                queue.append(target)
    return {"reachable_from_home": sorted(screens), "screens": screens}


def observe_k2_blog(client):
    """블로그 목록 · 글 · 태그 화면의 글과 링크(순서 그대로)."""
    screens = {"/blog/": get_screen(client, "/blog/")}
    posts = [href for _, href in screens["/blog/"]["main_links"]
             if href and href.startswith("/blog/") and not href.startswith("/blog/tags/") and href != "/blog/"]
    for path in dict.fromkeys(posts):
        screens[path] = get_screen(client, path)
    tag_paths = []
    for observed in list(screens.values()):
        tag_paths += [href for _, href in observed["main_links"] if href and href.startswith("/blog/tags/")]
    for path in sorted(set(tag_paths)):
        screens[path] = get_screen(client, path)
    # 태그 없는 주소와 없는 태그: 블로그 목록으로 돌아가고, 없는 태그면 위쪽에 알림 글이 뜬다.
    for path in ("/blog/tags/", "/blog/tags/no-such-tag/"):
        screens[path] = get_screen(client, path, ("title", "top", "main"))
    return {"screens": screens}


def observe_k3_breads(client):
    """빵 목록(페이지 넘김 포함)과 빵 상세 화면의 글과 링크."""
    screens = {}
    for path in ("/breads/", "/breads/?page=2", "/breads/?page=x"):
        screens[path] = get_screen(client, path)
    breads = [href for _, href in screens["/breads/"]["main_links"]
              if href and href.startswith("/breads/") and href.rstrip("/") != "/breads" and "?" not in href]
    for path in dict.fromkeys(breads):
        screens[path] = get_screen(client, path)
    return {"screens": screens}


def observe_k4_locations(client):
    """매장 목록과 매장 상세를 고정한 시각마다 본다(영업시간 · 영업 상태 문구)."""
    index = get_screen(client, "/locations/")
    locations = [href for _, href in index["main_links"]
                 if href and href.startswith("/locations/") and href != "/locations/"]
    at_times = {}
    for label, moment in FROZEN_TIMES.items():
        with frozen_time(moment):
            at_times[label] = {path: get_screen(client, path) for path in dict.fromkeys(locations)}
    return {"index": index, "at_times": at_times}


def observe_k5_search(client):
    """검색어마다 결과 화면의 글과 링크, 결과 2쪽, 위쪽 검색창이 보내는 주소."""
    screens = {}
    for term in SEARCH_TERMS:
        path = "/search/?q=" + quote(term)
        screens[path] = get_screen(client, path)
    for path in ("/search/?q=bread&page=2", "/search/", "/search?q=london"):
        screens[path] = get_screen(client, path)
    return {"screens": screens}


def observe_k6_contact(client):
    """문의 화면, 다 채워 보낸 뒤의 화면(감사 화면), 빈칸으로 보낸 뒤의 화면."""
    return {
        "form": get_screen(client, CONTACT_PATH),
        "sent": read_response(client.post(CONTACT_PATH, CONTACT_FORM, follow=True)),
        "sent_empty": read_response(client.post(CONTACT_PATH, {}, follow=True)),
    }


def observe_k7_api(client):
    """/api/v2/pages/ 목록(넘김 포함)과 페이지마다 상세 응답(JSON 그대로)."""
    listing = _api_pages(client, "/api/v2/pages/")
    ids = []
    for observed in listing.values():
        ids += [item["id"] for item in observed["body"].get("items", [])]
    detail = {f"/api/v2/pages/{page_id}/": get_json(client, f"/api/v2/pages/{page_id}/") for page_id in ids}
    return {"list": listing, "detail": detail}


def observe_k8_data(client):
    """사이트맵의 페이지마다 응답 코드와 제목, 이미지 API의 목록과 상세."""
    status, entries = sitemap_entries(client)
    pages = {}
    for entry in entries:
        observed = get_screen(client, entry["path"], ("title",))
        pages[entry["path"]] = {"lastmod": entry["lastmod"], "status": observed["status"], "title": observed["title"]}
    listing = _api_pages(client, "/api/v2/images/")
    ids = []
    for observed in listing.values():
        ids += [item["id"] for item in observed["body"].get("items", [])]
    images = {f"/api/v2/images/{image_id}/": get_json(client, f"/api/v2/images/{image_id}/") for image_id in ids}
    return {"sitemap_status": status, "pages": pages, "image_list": listing, "images": images}


OBSERVERS = {
    "k1_menu": observe_k1_menu,
    "k2_blog": observe_k2_blog,
    "k3_breads": observe_k3_breads,
    "k4_locations": observe_k4_locations,
    "k5_search": observe_k5_search,
    "k6_contact": observe_k6_contact,
    "k7_api": observe_k7_api,
    "k8_data": observe_k8_data,
}


def observe(name, client):
    """기능 하나를 같은 조건(기본 시각 고정, 끝나면 DB 되돌림)에서 관찰한다."""
    with rolled_back(), frozen_time(DEFAULT_TIME):
        return OBSERVERS[name](client)
