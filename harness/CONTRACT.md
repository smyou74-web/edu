# bakerydemo 올리기 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능(회귀 테스트)과, 「다 올렸다」고 볼 조건의 목록이다.
- 요청: `notes/request.md` · 문제 기록: `notes/problems.md`(P-01~P-19) · 작업 규칙: `CLAUDE.md`
- 테스트가 「맞다」고 볼 값은 **2022년 원본이 실제로 낸 출력**이다. 원본 = 태그 `legacy-start`(커밋 `e6ce35a`, bakerydemo `64a1021`, 2022-04-11)를 원본 가상환경 `.venv`(Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3)로 돌린 결과다. 규칙으로 계산하지 않고, 올린 뒤의 코드가 낸 값을 베끼지 않는다.
- 표의 번호(K1 · D1 …)는 「기능 한 줄 → 테스트 → 테스트 출력」을 잇는 고리다. 사람은 기능 이름으로 읽는다.
- 〔미정〕은 CLAUDE.md에 아직 정하지 않은 자리다. 정하기 전에는 채우지 않는다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 완료 기준 · 변경 범위 | 올리기 전 | 사람이 정하고 Claude가 받아 적는다 |
| 유지할 기능 표의 「기대값」 · 「확인하는 테스트」 칸 | 기능 중심 테스트(feature-tests) — 채웠다(태그 `tests-baseline`) | 기대값은 Claude가 `tests/capture_expected.py`를 원본 `.venv`로 한 번 돌려 떴다(사람이 승인, 2026-12-08). 테스트 칸은 Claude |

## 목표

| 항목 | 지금 (원본) | 목표 | 근거 |
|---|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12.x | `notes/request.md` · `notes/gap.md` 「패키지 · Python 판」 |
| Django | 4.0.10 | 6.x — 6.0과 6.1 모두 Wagtail 8.1이 지원한다 〔사람이 정함: 6.0 또는 6.1〕 | `notes/request.md` · `notes/gap.md` 「패키지 · Django」 |
| Wagtail | 2.16.3 | 8.1.x | `notes/request.md` · `notes/gap.md` 「패키지 · Wagtail」 |

- 목표 판으로 한 번에 올린다(CLAUDE.md 「공통 규칙」).
- 목표 판을 돌릴 가상환경: 〔미정 — CLAUDE.md의 앱 Python `.\.venv\Scripts\python.exe`는 원본 3.10 가상환경이다〕

## 유지할 기능 (회귀 테스트: 올리기 전후 모두 통과)

기능 이름은 `notes/request.md` 「유지할 기능」 그대로다. `notes/keep.md`에는 체크리스트 항목이 없다(요청 문장뿐).

| 번호 | 유지할 기능 (사람이 읽는 이름) | 기대값 (2022 원본 출력) | 확인하는 테스트 |
|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | `tests/expected/k1_menu.json` | `tests.test_features.FeatureTests.test_k1_menu` |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | `tests/expected/k2_blog.json` | `tests.test_features.FeatureTests.test_k2_blog` |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | `tests/expected/k3_breads.json` | `tests.test_features.FeatureTests.test_k3_breads` |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | `tests/expected/k4_locations.json` | `tests.test_features.FeatureTests.test_k4_locations` |
| K5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | `tests/expected/k5_search.json` | `tests.test_features.FeatureTests.test_k5_search` |
| K6 | 문의: 문의를 보내면 감사 화면이 뜬다 | `tests/expected/k6_contact.json` | `tests.test_features.FeatureTests.test_k6_contact` |
| K7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | `tests/expected/k7_api.json` | `tests.test_features.FeatureTests.test_k7_api` |
| K8 | 데이터: DB의 페이지와 이미지가 그대로다 | `tests/expected/k8_data.json` | `tests.test_features.FeatureTests.test_k8_data` |

- 기대값을 뜬 환경은 `tests/expected/_source.json`에 있다(태그 · 커밋 · Python · Django · Wagtail 판 · 고정 시각). 기대값과 테스트는 태그 `tests-baseline`(커밋 `392dff7`)에 있다. 원본 `.venv`에서 `Ran 8 tests … OK`.
- 테스트가 보는 것: 사람이 보는 글 · 순서 · 링크(글, 주소), API와 사이트맵은 응답 그대로. HTML 태그 · class는 보지 않는다.
- 실행마다 바뀌는 부분: CSRF 토큰과 그림(렌디션) 주소는 화면 글과 링크만 읽으므로 비교에 들어가지 않는다. 매장 영업 상태 문구(K4)는 빼지 않고, 시각을 2022-04-12 화 · 04-13 수 · 04-17 일 10:00으로 고정해 비교한다(`tests/support.py`의 `FROZEN_TIMES`). `notes/problems.md` 「공통 준비」 4번은 영업 상태를 빼고 비교한다고 적었는데, 이 테스트는 고정해서 비교한다.
- 원본 버그 B1~B6(화 · 목 늘 닫힘, 요일 코드 노출, 태그 목록 정렬 없음, 태그 화면 제목, 검색 꼬리표 · 2쪽, 빗금 없는 주소 301)은 「지금 동작」이라 기대값에 그대로 있다. 목록은 `tests/test_features.py` 맨 위 설명.
- 테스트를 돌리는 데이터: 원본 서버와 같은 예제 데이터(`load_initial_data`)를 메모리 테스트 DB에 넣고, 그림은 임시 폴더(MEDIA_ROOT)에 둔다. 기대값을 뜰 때와 같은 `tests/support.py`를 쓴다. 실제 DB `bakerydemodb`와 `bakerydemo/media/`는 쓰지 않는다.

## 완료 기준 (모두 채워야 「됐다」)

| 번호 | 기준 | 확인 방법 | 통과 조건 |
|---|---|---|---|
| D1 | 목표 판으로 돈다 | 목표 가상환경의 Python으로 `-c "import sys, django, wagtail; print(sys.version.split()[0], django.get_version(), wagtail.__version__)"` | `3.12.x 6.x 8.1.x` |
| D2 | 의존성이 서로 맞는다 | `py -3.15 ..\setup\kituv.py pip check -p <목표 가상환경>` | `All installed packages are compatible` |
| D3 | Django 점검 | 목표 Python으로 `manage.py check` | `System check identified no issues` |
| D4 | 마이그레이션이 모델과 맞는다 | 목표 Python으로 `manage.py makemigrations --check --dry-run` | `No changes detected` |
| D5 | 유지할 기능 | 목표 Python으로 `manage.py test` | K1~K8의 테스트 8개가 모두 실행되고 통과한다(`Ran 8 tests` · `OK`). `Ran 0 tests`, `skipped`, `expected failures`가 있으면 통과가 아니다 |
| D6 | 기대값이 그대로다 | `git status --short tests/expected` · `git diff tests-baseline -- tests/expected` | 둘 다 출력 없음 |
| D7 | 막는 문제가 풀렸다 | `notes/problems.md`에서 판정이 「막음」인 문제(P-01~P-04, P-06~P-09, P-11, P-14)의 「확인 방법」 | 문제마다 「완료 상태」를 채운다 |

- 「위험」 문제(P-05, P-10, P-12, P-13, P-15~P-19)는 D5의 K 테스트가 지킨다. 어느 K인지는 `notes/problems.md` 각 문제의 「체크리스트」 칸을 따른다.
- 같은 테스트가 원본 `.venv`에서도 통과해야 한다(기대값이 원본 출력이라서). D5를 원본 `.venv`로 돌려 통과한 것은 「됐다」의 근거가 아니다.

## 변경 범위

### 고칠 파일

근거는 `notes/problems.md`의 문제 번호다. `requirements/`는 CLAUDE.md 「폴더」대로 묻고 고친다.

| 파일 | 문제 | 비고 |
|---|---|---|
| `requirements/base.txt` | P-02 · P-03 · P-04 · P-05 | 묻고 고친다 |
| `requirements/production.txt` | P-14 | 묻고 고친다 |
| `runtime.txt` · `Dockerfile` | P-01 · P-14 | |
| `bakerydemo/settings/base.py` | P-03 · P-04 · P-06 · P-08 · P-10 · P-19 | |
| `bakerydemo/settings/production.py` | P-14 · P-15 | |
| `bakerydemo/urls.py` | P-04 · P-06 | |
| `bakerydemo/base/blocks.py` · `bakerydemo/base/models.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` | P-06 · P-12 | |
| `bakerydemo/base/templatetags/navigation_tags.py` | P-06 | |
| `bakerydemo/base/wagtail_hooks.py` | P-08 | |
| `bakerydemo/search/views.py` | P-06 · P-09 | |
| `bakerydemo/base/management/commands/load_initial_data.py` | P-06 | |
| `bakerydemo/*/migrations/` 기존 8개 · 새 마이그레이션 | P-07 · P-12 | 새 마이그레이션은 더하기만 한다 |
| `bakerydemo/templates/includes/head.html` | P-03 | |
| `bakerydemo/base/fixtures/bakerydemo.json` | P-11 | `wagtailsearch.*` 줄과 `permission_type` 줄만. K8(데이터)과 얽혀 있어 〔사람이 정함〕 |
| `manage.py` · `bakerydemo/wsgi.py` | P-05 | django-dotenv가 Python 3.12에서 안 될 때만 |

- `notes/problems.md` 「올리지 않은 줄」에 있는 것(`BASE_URL`, 관리 화면 아이콘, 푸터 소셜 아이콘 등)은 사람이 정한 뒤에만 고친다. 푸터를 고치기로 하면 `bakerydemo/templates/includes/footer.html`이 더해진다.

### 고치지 않을 파일

| 파일 · 폴더 | 이유 |
|---|---|
| `tests/expected/` | 기대값(2022 원본 출력). CLAUDE.md 「폴더」 |
| `notes/request.md` | 목표와 유지할 기능의 기준 |
| `bakerydemo/templates/` (`head.html` 빼고) | 화면 출력이 기대값과 같아야 한다 |
| `bakerydemo/static/` · `bakerydemo/base/fixtures/media/` | 화면 출력(☰ 메뉴 JS · CSS)과 원본 그림 |
| `bakerydemo/api.py` | v2 API는 Wagtail 8.1에서 그대로 동작한다(`notes/gap.md` 「외부 연동 API v2」). K7 응답이 기대값과 같아야 한다 |
| `.venv/` · `bakerydemodb` | 원본 가상환경과 실제 DB. 셋업이 만든 것이고 기대값을 뜨는 바탕이다 |
| `.claude/` | 작업 규칙. CLAUDE.md 「폴더」대로 묻고 고친다(올리기 작업의 범위가 아니다) |
