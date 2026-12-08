"""기능 중심 테스트 — 올리기 전후에 「지금 동작」이 그대로인지 본다.

- 기능 목록: notes/request.md 「유지할 기능」 8줄 = 테스트 8개(K1~K8).
  notes/keep.md에는 체크리스트 줄이 없어(요청 문장뿐) request.md를 썼다.
- 기대값: tests/expected/*.json = 2022 원본(태그 legacy-start · 원본 가상환경 .venv)이 실제로 낸 출력.
  tests/capture_expected.py로 한 번 떴다. 고치지 않는다. 테스트가 실패하면 테스트와 기대값은 두고 멈춘다.
- 데이터: 원본 서버와 같은 예제 데이터(load_initial_data). 매장 영업 상태가 보는 시각은 고정한다(support.FROZEN_TIMES).
- 확인: 사람이 보는 글 · 순서 · 링크(글, 주소). HTML 태그 · class · 그림 주소(렌디션) · CSRF 값은 보지 않는다.

원본 버그 — 「옳은 동작」이 아니라 「지금 동작」이라 기대값에 그대로 들어 있다(고치면 테스트가 깨진다. 고칠지는 사람이 정한다):
  B1 (K4) 화요일 · 목요일에는 영업시간 안이어도 늘 닫힘으로 나온다.
     locations/choices.py의 요일 코드는 TUES · THUR인데, locations/models.py:185-186은 strftime('%a').upper()로 TUE · THU를 만든다.
  B2 (K4) 영업시간 표의 요일이 사람이 읽는 이름이 아니라 코드(MON, TUES …)로 보인다.
  B3 (K2) 태그로 거른 글 목록에는 정렬이 없다(blog/models.py:206 get_posts). 전체 목록만 최신 글 먼저(:173-174).
     예: /blog/tags/yeast/ = Wild Yeast(2019-01-12) → Bread and Circuses(02-14) → Joy of (Baking) Soda(02-08).
  B4 (K2) 태그 화면은 page 없이 그린다(blog/models.py:181-198). 그래서 창 제목이 "Wagtail demo bakery"뿐이다
     (목록은 "Wagtail demo bakery Wagtail Bakeries Blog").
  B5 (K5) 검색 결과에서 빵의 꼬리표만 "Bread"로 콜론이 없다("Blog post:" · "Location:"에는 있다).
     /search/?q=bread&page=2는 결과가 6개뿐인데도 1쪽과 같은 결과를 보인다.
  B6 (K5) /search?q=…(빗금 없음)은 /search/?q=…로 한 번 돌아간다(301). 글 안의 태그 링크도 빗금이 없어 301을 거친다.
  참고(버그 아님, 지금 동작): 매장 "london"의 이름은 Vik이라 "london"으로 검색하면 결과가 없다.
"""
import difflib
import json
import shutil
import tempfile

from django.test import Client, TestCase, override_settings

from tests import support


def _expected(name):
    path = support.EXPECTED_DIR / f"{name}.json"
    if not path.exists():
        raise AssertionError(f"기대값이 없다: {path} — 기대값은 원본에서 tests/capture_expected.py로만 뜬다")
    return json.loads(path.read_text(encoding="utf-8"))


def _pretty(value):
    return json.dumps(value, ensure_ascii=False, indent=1, sort_keys=True).splitlines()


class FeatureTests(TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        # 예제 데이터가 복사하는 그림과 화면이 만드는 렌디션은 임시 폴더에 둔다(bakerydemo/media는 그대로).
        cls._media = tempfile.mkdtemp(prefix="bakerydemo-test-media-")
        cls._media_override = override_settings(MEDIA_ROOT=cls._media)
        cls._media_override.enable()
        try:
            super().setUpClass()
        except Exception:
            cls._media_override.disable()
            shutil.rmtree(cls._media, ignore_errors=True)
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._media_override.disable()
            shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        support.load_site_data()

    def check_feature(self, name):
        """기능 하나를 관찰해 원본 출력(기대값)과 견준다. 다르면 다른 곳만 보여 준다."""
        expected = _expected(name)
        observed = json.loads(json.dumps(support.observe(name, Client())))
        if observed != expected:
            diff = difflib.unified_diff(_pretty(expected), _pretty(observed),
                                        "원본 출력(tests/expected)", "지금 출력", lineterm="", n=2)
            self.fail(f"{name}: 원본 출력과 다르다\n" + "\n".join(diff))

    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    # 본다: 홈에서 링크만 따라 닿는 화면 목록, 화면마다 위쪽 메뉴(☰ 단추 글 포함)의 글과 링크 순서.
    # ☰ 단추를 눌러 펼치는 것(JS · CSS)은 브라우저가 하므로 여기서는 단추와 메뉴 링크가 있는지까지만 본다.
    def test_k1_menu(self):
        self.check_feature("k1_menu")

    # 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
    # 본다: /blog/ 글 순서, 글마다 화면, 보이는 태그마다 거른 목록, 태그 없는 주소와 없는 태그의 알림. 원본 버그 B3 · B4.
    def test_k2_blog(self):
        self.check_feature("k2_blog")

    # 빵: 빵마다 원산지와 종류가 보인다
    # 본다: /breads/ 목록과 넘김(2쪽, 잘못된 쪽), 빵마다 상세 화면의 원산지 · 종류 · 재료 글.
    def test_k3_breads(self):
        self.check_feature("k3_breads")

    # 매장: 영업시간과 영업 상태 문구가 보인다
    # 본다: 매장 목록, 매장마다 영업시간과 영업 상태를 화 · 수 · 일 10:00(고정 시각)에. 원본 버그 B1 · B2.
    def test_k4_locations(self):
        self.check_feature("k4_locations")

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    # 본다: 검색어마다 결과 글과 링크 순서, 결과 2쪽, 빈 검색, 위쪽 검색창 주소. 원본 버그 B5 · B6.
    def test_k5_search(self):
        self.check_feature("k5_search")

    # 문의: 문의를 보내면 감사 화면이 뜬다
    # 본다: 문의 화면의 입력란 글, 다 채워 보낸 뒤의 감사 화면, 빈칸으로 보낸 뒤의 화면.
    def test_k6_contact(self):
        self.check_feature("k6_contact")

    # 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
    # 본다: 목록(넘김 포함)과 페이지마다 상세의 JSON 전체(이름과 값).
    def test_k7_api(self):
        self.check_feature("k7_api")

    # 데이터: DB의 페이지와 이미지가 그대로다
    # 본다: 사이트맵의 페이지마다 응답 코드 · 제목 · 고친 날, 이미지 API의 목록과 상세.
    def test_k8_data(self):
        self.check_feature("k8_data")
