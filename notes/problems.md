# 문제 기록 초안 — Wagtail 8.1 · Django 6 · Python 3.12 올리기

작성일: 2026-12-08. 상태: **초안**이다. 무엇을 올릴지는 사람이 고른다. 코드는 고치지 않았다.

- 바탕: `notes/gap.md`의 표 38줄. 「유지할 기능」은 `notes/request.md`의 8개(메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · API · 데이터)를 따랐다. `notes/keep.md`에는 체크리스트 항목이 없다.
- 출처 약어([W5.0], [D6.0] 같은 것)와 「확인 / 추측」의 뜻은 `notes/gap.md`를 따른다.
- 명령은 저장소 루트(`bakerydemo\`)의 PowerShell에서 친다는 가정으로 적었다.

## 고른 기준

- **문제로 올림**: gap.md에서 판정이 「막음」인 줄, 그리고 「위험」 · 「위험 낮음」 가운데 체크리스트 영향이 8개 기능 중 하나이거나 「전체」인 줄.
- **올리지 않음**: 판정이 「문제 없음」 · 「기존 문제」인 줄, 그리고 영향이 「목록 밖」인 줄. 맨 아래에 이유를 한 줄씩 적었다.
- 같은 방법으로 함께 풀고 같은 방법으로 확인하는 줄은 한 문제로 묶었다. 그래서 문제로 올린 29줄이 19개 문제가 됐다.

## 한눈에

| 번호 | 문제 | 판정 | 체크리스트 | 함께 풀 문제 | 풀어야 하는 시점 |
|---|---|---|---|---|---|
| P-01 | 실행 환경이 Python 3.12가 아니다 | 막음 | 전체, 데이터 | P-02 | Wagtail 5.2 이상과 함께 |
| P-02 | requirements가 Django 4.0 · Wagtail 2.16에 묶여 있다 | 막음 | 전체 | P-01, P-04, P-06~P-09, P-11 | 판마다 |
| P-03 | wagtailfontawesome이 새 Wagtail에서 import되지 않는다 | 막음 | 전체 | (푸터 아이콘 결정) | 5.0 전 (2.16에서도 가능) |
| P-04 | django-debug-toolbar 3.x가 Django 6을 지원하지 않는다 | 막음 | 전체 | P-02 | Django 6으로 갈 때 |
| P-05 | django-dotenv가 Python 3.12에서 동작하는지 모른다 | 위험 (추측) | 전체 | P-01 | Python 3.12로 갈 때 |
| P-06 | 코드가 `wagtail.core`와 옛 패널을 import한다 | 막음 | 전체 | P-07 | 3.0 이후, 5.0 전 |
| P-07 | 마이그레이션 8개가 `wagtail.core`를 import한다 | 막음 | 데이터 | P-06, P-11, P-12 | 3.0 이후, 5.0 전 |
| P-08 | modeladmin이 6.0에서 제거된다 | 막음 | 전체 | P-02 | 6.0 전 |
| P-09 | 검색 화면이 옮겨진 `Query`를 옛 경로로 import한다 | 막음 | 전체, 검색 | P-10, P-11 | 5.0 이후, 6.0 전 |
| P-10 | 검색 결과가 달라질 수 있다 | 위험 | 검색 | P-09 | 5.0과 8.0에서 각각 |
| P-11 | 초기 데이터(fixture)를 적재할 수 없게 된다 | 막음 | 데이터 | P-07, P-09, P-12 | 5.0~6.0 |
| P-12 | StreamField 저장 형식이 JSON으로 바뀐다 | 위험 | 데이터 | P-07, P-11 | 3.0~5.x |
| P-13 | 외부 연동 API 응답이 달라질 수 있다 | 위험 | API | P-02 | 판마다 |
| P-14 | 운영 의존성과 Elasticsearch 5 백엔드 | 막음 (운영) | 전체 (운영), 검색 | P-01, P-15 | ES는 6.0 전 |
| P-15 | 운영의 파일 저장소 설정이 무시될 수 있다 | 위험 | 데이터, 메뉴 | P-14, P-16 | Django 5.1 전 |
| P-16 | 메뉴의 active 표시와 ☰ 메뉴 | 위험 낮음 | 메뉴 | P-15 | 판마다 |
| P-17 | 블로그 순서와 태그 필터 | 위험 낮음 | 블로그 | P-02 | 판마다 |
| P-18 | 문의를 보낸 뒤의 감사 화면 | 위험 낮음 | 문의 | P-02 | 판마다 |
| P-19 | 블로그 날짜와 매장 영업시간 표시 | 위험 낮음 | 블로그, 매장 | – | Django 5.0으로 갈 때 |

「풀어야 하는 시점」은 [W표] · [W3.0] · [W5.0] · [W5.1] · [W6.0] · [D5.0] · [D5.1]에서 기능이 생기거나 사라진 판을 근거로 했다. 공식 권장은 Wagtail을 기능 릴리스 하나씩 올리고, Django와 Python은 따로 올리는 것이다 [W표].

---

## 공통 준비: 업그레이드 전 기준 기록

여러 문제의 확인 방법이 「업그레이드 전과 비교」다. 그래서 **아무것도 바꾸기 전에** 한 번 기록해 둔다. 아래에서 「기준 기록」이라고 부른다.

1. DB를 복사해 둔다.
   ```powershell
   New-Item -ItemType Directory -Force ..\baseline\before | Out-Null
   Copy-Item bakerydemodb ..\baseline\bakerydemodb.before
   ```
2. 개수를 적어 둔다. 업그레이드 뒤에는 `wagtail.core.models`를 `wagtail.models`로 바꿔 친다.
   ```powershell
   .venv\Scripts\python manage.py shell -c "from wagtail.core.models import Page; from wagtail.images.models import Image; from wagtail.contrib.forms.models import FormSubmission; print(Page.objects.count(), Image.objects.count(), FormSubmission.objects.count())"
   ```
3. 개발 서버(`.venv\Scripts\python manage.py runserver`)를 띄운 채로 화면과 API를 저장한다.
   ```powershell
   $pages = [ordered]@{
     'home'='/'; 'blog'='/blog/'; 'tag-yeast'='/blog/tags/yeast/'; 'tag-grain'='/blog/tags/grain/';
     'tag-fermentation'='/blog/tags/fermentation/'; 'post'='/blog/wild-yeast/';
     'breads'='/breads/'; 'bread'='/breads/anpan/'; 'locations'='/locations/'; 'location'='/locations/reykjavik/';
     'search-london'='/search/?q=london'; 'search-lond'='/search/?q=lond'; 'search-chocolate'='/search/?q=chocolate';
     'search-yeast'='/search/?q=yeast'; 'search-circus'='/search/?q=circus';
     'contact'='/contact-us/'; 'gallery'='/gallery/'; 'about'='/about/';
     'api-pages'='/api/v2/pages/?limit=50'; 'api-page62'='/api/v2/pages/62/';
     'api-blog'='/api/v2/pages/?type=blog.BlogPage&fields=*'; 'api-bread'='/api/v2/pages/?type=breads.BreadPage&fields=*'
   }
   foreach ($k in $pages.Keys) { curl.exe -s "http://localhost:8000$($pages[$k])" -o "..\baseline\before\$k.html" }
   ```
4. 업그레이드 뒤에는 같은 명령을 `after` 폴더로 돌린다. 그다음 `git diff --no-index ..\baseline\before ..\baseline\after`로 비교한다.
   - 이미지 주소(렌디션 파일 이름)와 문의 화면의 CSRF 토큰은 원래 달라질 수 있으니 빼고 본다. 렌디션 이름이 바뀌는지는 **추측**이다.
   - 매장의 영업 상태 문구는 시각에 따라 바뀐다. 같은 시간대에 비교하거나 그 줄은 빼고 본다.

---

## P-01 실행 환경이 Python 3.12가 아니다

- **판정**: 막음 · **체크리스트**: 전체, 데이터
- **gap 줄**: 패키지 · Python 판 / 데이터 · SQLite 요구 사항
- **근거**
  - `runtime.txt:1`(python-3.10.2), `Dockerfile:1`(python:3.9-slim), `Dockerfile:33`(python3.9 venv). `.venv`는 Python 3.10이다.
  - Django 6.0은 Python 3.12~3.14만 지원한다 [D6.0]. Wagtail 8.1은 Python 3.11 이상을 요구한다 [W표][W8.1].
  - DB는 SQLite다(`bakerydemo/settings/base.py:116-120`). Wagtail 3.0부터 JSON1 확장이 필요하고 [W3.0], Django 5.1부터 SQLite 3.31 이상이 필요하다 [D5.1].
- **완료 상태**: `runtime.txt`, `Dockerfile`, `.venv`가 모두 Python 3.12를 쓴다. 그 Python의 SQLite가 3.31 이상이고 JSON 함수가 동작한다.
- **확인 방법**
  ```powershell
  .venv\Scripts\python -c "import sys, sqlite3; print(sys.version); print(sqlite3.sqlite_version); print(sqlite3.connect(':memory:').execute('select json_array(1)').fetchone())"
  Select-String -Path runtime.txt, Dockerfile -Pattern 'python'
  docker build -t bakerydemo-check .
  docker run --rm --entrypoint /venv/bin/python bakerydemo-check -V
  ```
  기대 결과: 3.12.x, SQLite 3.31 이상, `('[1]',)`. 이미지 안의 Python도 3.12.x.
- **함께 풀 문제**: P-02. Wagtail 2.16은 Python 3.10까지만 지원하고, 3.12는 Wagtail 5.2부터 지원한다 [W표]. 그래서 Python만 먼저 올릴 수는 없다.

## P-02 requirements가 Django 4.0 · Wagtail 2.16에 묶여 있다

- **판정**: 막음 · **체크리스트**: 전체
- **gap 줄**: 패키지 · Django / Wagtail / Wagtail을 따라 올라가는 간접 의존성 (범위)
- **근거**
  - `requirements/base.txt:1`(`Django>=4.0,<4.1`), `:3`(`wagtail>=2.16,<2.17`). 설치된 판은 Django 4.0.10과 Wagtail 2.16.3이다.
  - Wagtail 8.1은 `Django>=5.2`를 요구한다 [P-wagtail]. Django 6.0은 Wagtail 8.0부터 지원한다 [W표].
  - 간접 의존성도 함께 올라가야 한다. 8.1은 modelcluster `>=6.5,<7`, taggit `>=5,<7`, DRF `>=3.18`, django-filter `>=23.3`, Willow `>=1.11`, treebeard `>=4.8,<6`을 요구한다. 지금은 5.3 · 2.1.0 · 3.15.1 · 21.1 · 1.4.1 · 4.7.1이다 [P-wagtail].
- **완료 상태**: Wagtail 8.1과 Django 6.0이 설치되어 있다. 간접 의존성이 위 범위 안에 있다. `pip check`가 이상 없고, `manage.py check`가 오류 없이 끝난다.
- **확인 방법**
  ```powershell
  py -3.15 ..\setup\kituv.py pip list -p .venv
  py -3.15 ..\setup\kituv.py pip check -p .venv
  .venv\Scripts\python -c "import django, wagtail; print(django.get_version(), wagtail.__version__)"
  .venv\Scripts\python manage.py check
  ```
  `py -3.12`가 잡히면 3.15 대신 써도 된다.
- **함께 풀 문제**: P-01, P-04, P-06, P-07, P-08, P-09, P-11. 막음으로 분류한 코드 문제를 모두 풀어야 `manage.py check`가 통과한다. 판마다 사라지는 기능이 달라서, 한 판씩 올리며 그 판에서 막히는 문제를 푼다 [W표].

## P-03 wagtailfontawesome이 새 Wagtail에서 import되지 않는다

- **판정**: 막음 · **체크리스트**: 전체
- **gap 줄**: 패키지 · wagtailfontawesome / 템플릿 · fontawesome 템플릿 태그
- **근거**
  - `requirements/base.txt:4`(`<1.2`), `bakerydemo/settings/base.py:65`, `bakerydemo/templates/includes/head.html:30-31`.
  - 패키지 훅이 `wagtail.core`나 `wagtail.wagtailcore`만 import한다(`.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:11-13`, 최신 1.2.1도 같다 [GitLab]). `wagtail.core`는 5.0에서 제거됐다 [W5.0].
  - 의존성에 상한이 없어서 pip은 설치를 막지 않는다 [P-wfa].
  - 패키지만 빼면 `head.html`의 `{% load wagtailfontawesome %}`가 오류를 내서 모든 화면이 500이 된다.
- **완료 상태**: requirements, `INSTALLED_APPS`, 템플릿 어디에도 `wagtailfontawesome`이 없다. 기준 기록의 모든 주소가 200으로 열린다.
- **확인 방법**
  ```powershell
  git grep -n wagtailfontawesome -- requirements bakerydemo
  foreach ($k in $pages.Keys) { curl.exe -s -o NUL -w "%{http_code} $($pages[$k])`n" "http://localhost:8000$($pages[$k])" }
  ```
  첫 명령은 아무것도 출력하지 않아야 한다. `$pages`는 「공통 준비」 3번의 목록이다.
- **함께 풀 문제**: 이 패키지를 빼면 푸터 소셜 아이콘이 사라질 수 있다(「올리지 않은 줄」 참고). 대신 쓸 CSS를 넣을지 함께 정한다. 이 문제는 판과 무관하게 Wagtail 2.16에서 먼저 풀 수 있다. 다만 편집 화면의 `fa-*` 아이콘이 빈칸이 될 수 있다(추측, 목록 밖).

## P-04 django-debug-toolbar 3.x가 Django 6을 지원하지 않는다

- **판정**: 막음 · **체크리스트**: 전체
- **gap 줄**: 패키지 · django-debug-toolbar
- **근거**
  - `requirements/base.txt:5`(`<4`), 설치된 판 3.8.1.
  - `bakerydemo/urls.py:5,24`가 조건 없이 import하고, `bakerydemo/settings/base.py:66,78`에서 늘 로드한다. 운영 설정도 `base.py`를 물려받는다.
  - Django 6.0 지원을 처음 선언한 판은 6.2.0이다 [DDT]. 3.8.1이 Django 6에서 실제로 깨지는지는 **추측**이다.
- **완료 상태**: Django 6에서 사이트가 뜬다. 툴바는 Django 6을 지원하는 판(6.2.0 이상)이거나, 개발 설정에서만 로드된다.
- **확인 방법**
  - `py -3.15 ..\setup\kituv.py pip list -p .venv`에서 django-debug-toolbar 판을 본다.
  - `.venv\Scripts\python manage.py check`가 통과하고 `/`가 200인지 본다.
  - 개발에서 툴바를 계속 쓴다면, `INTERNAL_IPS`를 켠 상태에서 화면에 툴바가 보이는지 본다.
- **함께 풀 문제**: P-02. Django 판과 함께 올라가야 한다.

## P-05 django-dotenv가 Python 3.12에서 동작하는지 모른다

- **판정**: 위험 (추측) · **체크리스트**: 전체 (기동)
- **gap 줄**: 패키지 · django-dotenv
- **근거**: `requirements/base.txt:2`(`==1.4.1`), `manage.py:5,9`, `bakerydemo/wsgi.py:12,16`. 최신판 1.4.2가 2017-12에 나왔고, Python 분류자가 3.4까지다 [P-dotenv].
- **완료 상태**: Python 3.12 venv에서 `dotenv` 모듈이 django-dotenv의 것이고, `manage.py`가 `.env` 값을 읽는다.
- **확인 방법**
  ```powershell
  .venv\Scripts\python -c "import dotenv; print(dotenv.__file__, hasattr(dotenv, 'read_dotenv'))"
  ```
  기대 결과: `True`. 그다음 `.env`에 `BAKERY_DOTENV_CHECK=1` 한 줄을 넣고 아래를 친다. `1`이 나와야 한다. 확인한 뒤 그 줄은 지운다.
  ```powershell
  .venv\Scripts\python manage.py shell -c "import os; print(os.environ.get('BAKERY_DOTENV_CHECK'))"
  ```
- **함께 풀 문제**: P-01.

## P-06 코드가 `wagtail.core`와 옛 패널을 import한다

- **판정**: 막음 · **체크리스트**: 전체
- **gap 줄**: 코드 · `wagtail.core` import / `edit_handlers` 모듈과 옛 패널 클래스
- **근거**
  - `wagtail.core`: `bakerydemo/urls.py:9`, `bakerydemo/settings/base.py:60`, `bakerydemo/base/blocks.py:3`, `bakerydemo/base/models.py:16-17`, `bakerydemo/blog/models.py:14-15`, `bakerydemo/breads/models.py:10-11`, `bakerydemo/locations/models.py:9,11`, `bakerydemo/base/templatetags/navigation_tags.py:3`, `bakerydemo/search/views.py:5`, `bakerydemo/base/management/commands/load_initial_data.py:8`.
  - 옛 패널: `bakerydemo/base/models.py:8-19`, `bakerydemo/blog/models.py:13,16,18`, `bakerydemo/breads/models.py:7-8,14`, `bakerydemo/locations/models.py:10,13`.
  - 3.0에서 이름이 바뀌었고 5.0에서 옛 이름이 제거됐다. `wagtail updatemodulepaths`로 한꺼번에 바꿀 수 있다 [W3.0][W5.0].
- **완료 상태**: 마이그레이션을 뺀 코드에 `wagtail.core`, `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 없다. `manage.py check`가 통과한다.
- **확인 방법**
  ```powershell
  git grep -n -E "wagtail\.core|edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- bakerydemo ":(exclude)bakerydemo/*/migrations/*"
  .venv\Scripts\python manage.py check
  ```
  첫 명령은 아무것도 출력하지 않아야 한다.
- **함께 풀 문제**: P-07. 같은 이름 바꾸기다. `updatemodulepaths`가 마이그레이션 파일까지 바꿔 주는지는 **추측**이다. 새 이름은 3.0에서 생기고 옛 이름은 5.0에서 사라지므로, 3.0~4.x 사이에서 푼다.

## P-07 마이그레이션 8개가 `wagtail.core`를 import한다

- **판정**: 막음 · **체크리스트**: 데이터
- **gap 줄**: 코드 · 마이그레이션 8개의 `wagtail.core` import
- **근거**: `bakerydemo/base/migrations/0001_initial.py:8-9`, `0002_auto_20170329_0055.py:6-7` · `bakerydemo/blog/migrations/0001_initial.py:10-11`, `0003_auto_20170329_0055.py:6-7` · `bakerydemo/breads/migrations/0001_initial.py:8-9`, `0003_auto_20170329_0055.py:6-7` · `bakerydemo/locations/migrations/0001_initial.py:9-10`, `0003_auto_20170329_0055.py:6-7`. 근거 문서는 P-06과 같다. 이대로는 `migrate`를 실행할 수 없다.
- **완료 상태**: 마이그레이션 폴더에 `wagtail.core`가 없다. 빈 DB와 기존 DB 사본 모두에서 `migrate`가 성공한다.
- **확인 방법**
  ```powershell
  git grep -n "wagtail.core" -- "bakerydemo/*/migrations/*"
  .venv\Scripts\python manage.py migrate
  .venv\Scripts\python manage.py showmigrations
  ```
  첫 명령은 아무것도 출력하지 않아야 한다. `migrate`는 기준 기록의 DB 사본으로 돌린다. `showmigrations`는 모든 줄이 `[X]`여야 한다. 빈 DB 쪽은 P-11에서 확인한다.
- **함께 풀 문제**: P-06(같은 이름 바꾸기), P-12(같은 마이그레이션 흐름), P-11(빈 DB 적재).

## P-08 modeladmin이 6.0에서 제거된다

- **판정**: 막음 · **체크리스트**: 전체 (관리 기능이지만, import가 실패하면 사이트 전체가 뜨지 않는다)
- **gap 줄**: 코드 · modeladmin
- **근거**: `bakerydemo/settings/base.py:57`, `bakerydemo/base/wagtail_hooks.py:1-2,71-72`. 5.1에서 deprecated, 6.0에서 제거됐다. 대안은 snippets나 외부 패키지 `wagtail-modeladmin`이다 [W5.1][W6.0].
- **완료 상태**: 코드와 설정에 `wagtail.contrib.modeladmin`이 없고 사이트가 뜬다. 관리 화면에서 빵 재료 · 빵 종류 · 원산지 · 사람 · 푸터 문구를 계속 편집할 수 있다. 푸터 문구는 모든 화면에 보이는 내용이다.
- **확인 방법**
  ```powershell
  git grep -n modeladmin -- bakerydemo
  .venv\Scripts\python manage.py check
  ```
  첫 명령은 아무것도 출력하지 않아야 한다. 그다음 `/admin/`에 로그인해 위 다섯 가지를 열어 본다.
- **함께 풀 문제**: P-02. 6.0으로 넘어가기 전에 푼다.

## P-09 검색 화면이 옮겨진 `Query`를 옛 경로로 import한다

- **판정**: 막음 · **체크리스트**: 전체 (URLconf import 실패), 검색
- **gap 줄**: 코드 · 검색어 기록용 `Query`
- **근거**: `bakerydemo/search/views.py:6`, `:38-41`. `Query`는 5.0에서 `wagtail.contrib.search_promotions`로 옮겨졌고, 6.0부터 `wagtail.search`에 없다 [W5.0][W6.0]. 이 앱은 이미 `bakerydemo/settings/base.py:44`에 들어 있다.
- **완료 상태**: 코드에 `wagtail.search.models` import가 없다. `/search/?q=london`이 200이다. 검색할 때마다 search_promotions 쪽 기록이 늘어난다.
- **확인 방법**
  ```powershell
  git grep -n "wagtail.search.models" -- bakerydemo
  curl.exe -s -o NUL -w "%{http_code}`n" "http://localhost:8000/search/?q=london"
  .venv\Scripts\python manage.py shell -c "from wagtail.contrib.search_promotions.models import QueryDailyHits as H; print(sum(H.objects.values_list('hits', flat=True)))"
  ```
  첫 명령은 아무것도 출력하지 않아야 한다. 마지막 명령은 검색 한 번 전후로 돌린다. 합계가 1 늘어야 한다.
- **함께 풀 문제**: P-10(검색 결과), P-11(fixture 안의 `Query`). 5.0 이후, 6.0 전에 푼다.

## P-10 검색 결과가 달라질 수 있다

- **판정**: 위험 · **체크리스트**: 검색
- **gap 줄**: 코드 · 검색 일치 방식 / 검색 설정 `INDEX`
- **근거**
  - 검색 코드는 `bakerydemo/search/views.py:20-36`, 검색 대상 필드는 `bakerydemo/blog/models.py:91-92`, `bakerydemo/breads/models.py:143-144`, `bakerydemo/locations/models.py:160-162`다.
  - 5.0부터 `search()`는 정확한 단어만 일치시키고, 6.0에서 `partial_match`가 제거됐다 [W5.0][W6.0]. 결과가 얼마나 달라질지는 **추측**이다.
  - `bakerydemo/settings/base.py:182`의 `INDEX`는 8.0에서 `INDEX_PREFIX`로 바뀌었다 [W8.0]. database 백엔드에 영향이 있는지는 **추측**이다.
- **완료 상태**
  - 기준 기록의 검색어마다 결과의 제목 · 순서 · 개수가 업그레이드 전과 같다. 다른 점이 있으면 받아들일지 정해서 적어 둔다. 검색어는 london, lond(단어 일부), chocolate, yeast, circus다.
  - `INDEX` 설정이 정리되어 `manage.py check`에 경고가 없다.
  - `update_index`가 성공한다.
- **확인 방법**
  ```powershell
  .venv\Scripts\python manage.py update_index
  ```
  그다음 「공통 준비」 4번처럼 `search-*.html`을 비교한다. `lond`처럼 단어 일부로 찾는 검색이 업그레이드 전에 결과를 냈다면, 그 결과가 남는지가 핵심이다.
- **함께 풀 문제**: P-09.

## P-11 초기 데이터(fixture)를 적재할 수 없게 된다

- **판정**: 막음 · **체크리스트**: 데이터 (초기 적재)
- **gap 줄**: 데이터 · 초기 데이터의 검색어 기록 / 초기 데이터의 페이지 권한
- **근거**
  - `bakerydemo/base/fixtures/bakerydemo.json:1142-1181`(`wagtailsearch.query` · `querydailyhits`): 모델이 search_promotions로 옮겨졌다 [W5.0][W6.0].
  - `bakerydemo/base/fixtures/bakerydemo.json:1451-1516`(`permission_type`): 이 필드는 6.0에서 제거됐고 `permission` FK로 바뀌었다 [W5.1][W6.0].
  - 그래서 `bakerydemo/base/management/commands/load_initial_data.py:41`의 loaddata가 실패하고, 이 명령을 부르는 `docker-entrypoint.sh:16`과 `.gitpod.yml:13`도 멈출 것이다. 실패 자체는 **추측**이다.
- **완료 상태**: 빈 DB에서 `migrate` 다음 `load_initial_data`가 성공한다. 페이지 · 이미지 · 문의 제출 개수가 기준 기록과 같다. fixture 기준으로는 페이지 31, 이미지 37, 문의 제출 1이다.
- **확인 방법**
  - 기준 기록에서 DB를 복사해 둔 것을 확인한다.
  - 저장소의 `bakerydemodb`를 다른 이름으로 옮긴다.
  - 아래를 친다.
    ```powershell
    .venv\Scripts\python manage.py migrate
    .venv\Scripts\python manage.py load_initial_data
    ```
  - 「공통 준비」 2번의 개수 명령을 돌려 기준 기록과 비교한다.
  - 끝나면 옮겨 둔 DB를 되돌린다.
- **함께 풀 문제**: P-07(마이그레이션이 돌아야 적재할 수 있음), P-09(같은 `Query` 이동), P-12(fixture 본문이 문자열 JSON이다. JSONField로 바뀐 뒤 그대로 들어가는지는 **추측**).

## P-12 StreamField 저장 형식이 JSON으로 바뀐다

- **판정**: 위험 · **체크리스트**: 데이터, 본문이 있는 모든 화면
- **gap 줄**: 데이터 · StreamField 저장 형식
- **근거**
  - StreamField 정의: `bakerydemo/base/models.py:124,174,306,350`, `bakerydemo/blog/models.py:70`, `bakerydemo/breads/models.py:101`, `bakerydemo/locations/models.py:142`.
  - 3.0~5.x에서는 `use_json_field=True`가 필수였고, 6.0부터는 효과가 없다 [W3.0][W5.0][W6.0]. 그래서 JSON 컬럼으로 바꾸는 마이그레이션이 생긴다. 기존 본문이 어떻게 변환되는지는 **추측**이다.
- **완료 상태**: `makemigrations --check`가 변경 없음으로 끝난다. 기존 DB 사본에 `migrate`한 뒤, 본문이 있는 모든 화면이 기준 기록과 같은 본문을 보여 준다.
- **확인 방법**
  ```powershell
  .venv\Scripts\python manage.py makemigrations --check --dry-run
  ```
  그다음 「공통 준비」 4번처럼 `home`, `about`, `post`, `bread`, `location`, `contact`, `gallery`를 비교한다. 이미지 주소의 차이는 빼고 본다.
- **함께 풀 문제**: P-07, P-11. 3.0~5.x 사이에 마이그레이션을 만든다.

## P-13 외부 연동 API 응답이 달라질 수 있다

- **판정**: 위험 · **체크리스트**: API
- **gap 줄**: 코드 · 외부 연동 API v2 / 패키지 · 간접 의존성 (DRF)
- **근거**
  - `bakerydemo/api.py:15-17`, `bakerydemo/urls.py:22`.
  - v2 API는 8.1에서 동작한다. 8.2부터 경고가 나고 9.0에서 제거될 예정이다 [W8.1].
  - DRF가 3.15.1에서 3.18 이상으로 올라간다 [P-wagtail]. 2.16에서 8.1 사이에 응답 필드가 바뀌었는지는 릴리스 노트에서 찾지 못했다. **추측**이다.
- **완료 상태**: 기준 기록의 `api-*` 응답과 키 · 값이 같다. 다른 점이 있으면 받아들일지 정해서 적어 둔다. 9.0에서 제거될 예정이라는 점은 따로 결정할 일로 적어 둔다.
- **확인 방법**: 키 순서 차이를 없애고 비교한다. `after` 폴더도 같은 방법으로 만든 뒤 `git diff --no-index ..\baseline\before\api ..\baseline\after\api`로 비교한다.
  ```powershell
  New-Item -ItemType Directory -Force ..\baseline\before\api | Out-Null
  foreach ($k in 'api-pages','api-page62','api-blog','api-bread') { .venv\Scripts\python -m json.tool --sort-keys "..\baseline\before\$k.html" "..\baseline\before\api\$k.json" }
  ```
  `/api/v2/images/`와 `/api/v2/documents/`는 체크리스트에 없어서 넣지 않았다. 필요하면 같은 방법으로 더한다.
- **함께 풀 문제**: P-02.

## P-14 운영 의존성과 Elasticsearch 5 백엔드

- **판정**: 막음 (운영) · **체크리스트**: 전체 (운영 배포), 검색 (ES를 쓸 때)
- **gap 줄**: 패키지 · 운영 의존성 / 코드 · Elasticsearch 5 백엔드
- **근거**
  - `requirements/production.txt:2`(elasticsearch 5.5.3), `:4`(dj-database-url 0.4.1), `:7`(whitenoise<5.1), `:8`(boto3 1.9.189), `:9`(google-cloud-storage 1.20.0), `:10`(django-storages<1.9), `:12`(botocore<1.13), `:14`(django-redis 5.2.0), `:15`(django_cache_url 2.0.0).
  - whitenoise는 6.11.0부터 Django 6.0을 지원한다 [WN]. django-redis 최신 7.0.0은 Django `>=5.2`를 요구한다 [P].
  - 나머지는 Python 분류자가 3.5~3.7에 멈춰 있다 [P]. Python 3.12에서 실제로 깨지는지는 **추측**이다.
  - Elasticsearch: `bakerydemo/settings/production.py:51,54,62`. ES5 · ES6 백엔드는 6.0에서 제거됐다 [W6.0]. `RequestsHttpConnection`이 elasticsearch 8.x에 있는지는 **추측**이다.
- **완료 상태**
  - `requirements/production.txt`가 Python 3.12 이미지에서 설치되고 이미지가 빌드된다.
  - 운영 설정으로 `manage.py check --deploy`가 오류 없이 끝난다. 경고는 따로 판단한다.
  - ES를 쓰는 경우, ES7이나 ES8 백엔드로 `update_index`가 성공한다.
- **확인 방법**: `Dockerfile:52`가 `production.txt`를 설치한다.
  ```powershell
  docker build -t bakerydemo-check .
  docker run --rm -e DJANGO_SECRET_KEY=check --entrypoint /venv/bin/python bakerydemo-check manage.py check --deploy
  ```
  ES 환경이 있으면 `-e ELASTICSEARCH_ENDPOINT=...`를 더해 `manage.py update_index`를 돌린다. uwsgi가 Python 3.12에서 뜨는지는 `docker compose up`으로 컨테이너 로그에서 `spawned uWSGI`를 보면 함께 확인된다(`.travis.yml`이 쓰던 방법이다).
- **함께 풀 문제**: P-01(이미지의 Python), P-15(whitenoise · django-storages 판과 `STORAGES` 설정을 함께 바꿈).

## P-15 운영의 파일 저장소 설정이 무시될 수 있다

- **판정**: 위험 · **체크리스트**: 데이터 (이미지 링크), 메뉴 (정적 JS)
- **gap 줄**: 코드 · 파일 저장소 설정
- **근거**: `bakerydemo/settings/production.py:92,101,110`. Django 5.1에서 `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`가 제거됐고 `STORAGES`로 바꿔야 한다 [D4.2][D5.1]. 옛 설정을 남겨 두면 어떻게 되는지는 문서에 없다. 오류 없이 무시될 것으로 **추측**한다.
- **완료 상태**: 운영 설정에서 정적 파일 저장소가 `CompressedManifestStaticFilesStorage`다. 버킷 환경 변수가 있으면 미디어 저장소가 S3나 GCS 클래스다. 업그레이드 전 이미지에서 같은 명령으로 본 값과 같다.
- **확인 방법**: 업그레이드 전후 이미지에서 똑같이 돌려 비교한다.
  ```powershell
  docker run --rm -e DJANGO_SECRET_KEY=check -e AWS_STORAGE_BUCKET_NAME=dummy --entrypoint /venv/bin/python bakerydemo-check manage.py shell -c "from django.core.files.storage import default_storage as d; from django.contrib.staticfiles.storage import staticfiles_storage as s; print(d.__class__.__name__, s.__class__.__name__)"
  ```
  기대 결과: `S3Boto3Storage CompressedManifestStaticFilesStorage`. 버킷 변수가 가짜라서 클래스 이름만 확인하는 명령이다.
- **함께 풀 문제**: P-14, P-16.

## P-16 메뉴의 active 표시와 ☰ 메뉴

- **판정**: 위험 낮음 · **체크리스트**: 메뉴
- **gap 줄**: 템플릿 · 템플릿 변수 `self` / 프런트 · ☰ 메뉴
- **근거**
  - active 표시와 경로 표시는 `self`에 기댄다: `bakerydemo/templates/base.html:7,12`, `bakerydemo/templates/includes/header.html:27`, `bakerydemo/templates/tags/top_menu.html:5`. 8.x 노트에는 `self`를 없앤다는 언급이 없다. **추측**이다.
  - ☰ 메뉴는 저장소 안의 정적 JS에 기댄다: `bakerydemo/templates/base.html:42-43`, `bakerydemo/templates/includes/header.html:8`. 운영에서는 P-15의 영향을 받는다. **추측**이다.
- **완료 상태**: 기준 기록의 모든 화면에서 위 메뉴 6개와 `active` 표시가 업그레이드 전과 같다. 좁은 화면에서 ☰를 누르면 메뉴가 열린다. 개발과 운영 설정 모두에서 그렇다.
- **확인 방법**
  ```powershell
  Compare-Object (Select-String -Path ..\baseline\before\blog.html -Pattern 'presentation').Line (Select-String -Path ..\baseline\after\blog.html -Pattern 'presentation').Line
  ```
  아무것도 출력되지 않으면 메뉴 줄이 같은 것이다. 다른 화면도 파일 이름만 바꿔 같은 방법으로 본다.
  - 브라우저 창을 좁히거나 개발자 도구의 기기 모드에서 ☰를 눌러 본다.
  - 운영 이미지에서는 화면 HTML에 있는 `bootstrap` 스크립트 주소를 `curl.exe -I`로 열어 200인지 본다.
- **함께 풀 문제**: P-15.

## P-17 블로그 순서와 태그 필터

- **판정**: 위험 낮음 · **체크리스트**: 블로그
- **gap 줄**: 코드 · 블로그 태그 경로 (routable page) / 패키지 · 간접 의존성 (taggit)
- **근거**
  - 순서: `bakerydemo/blog/models.py:173-174`(`-date_published`).
  - 태그 경로: `bakerydemo/blog/models.py:181-198`. 태그 거르기는 `:206`의 `get_posts`, 태그 목록은 `:213-218`의 `get_child_tags`이고 `sorted(set(tags))`를 쓴다.
  - taggit이 2.1.0에서 5 이상으로 올라간다 [P-wagtail]. 동작 변화는 **추측**이다.
- **완료 상태**
  - `/blog/`의 글 순서가 업그레이드 전과 같다.
  - `/blog/tags/yeast/`(3개), `/blog/tags/grain/`(2개), `/blog/tags/fermentation/`(2개)에 그 태그의 글만, 업그레이드 전과 같은 목록으로 나온다.
  - 없는 태그로 가면 `/blog/`로 돌아간다.
- **확인 방법**
  ```powershell
  Select-String -Path ..\baseline\before\blog.html, ..\baseline\after\blog.html -Pattern 'blog-list-title'
  curl.exe -s -o NUL -w "%{http_code} %{redirect_url}`n" http://localhost:8000/blog/tags/no-such-tag/
  ```
  첫 명령으로 두 결과의 제목 순서를 견준다. `tag-*.html`도 같은 방법으로 본다. 둘째 명령은 `302 http://localhost:8000/blog/`가 나와야 한다.
- **참고**: 태그 화면의 제목과 태그 목록이 비어 있는 것은 **지금 동작**이다(「올리지 않은 줄」 참고). 업그레이드 뒤에도 같으면 정상으로 본다.
- **함께 풀 문제**: P-02.

## P-18 문의를 보낸 뒤의 감사 화면

- **판정**: 위험 낮음 · **체크리스트**: 문의
- **gap 줄**: 코드 · 문의 메일 발송 / 템플릿 · 문의 폼 HTML
- **근거**
  - `bakerydemo/base/models.py:342`(`FormPage(AbstractEmailForm)`), `bakerydemo/templates/base/form_page.html:27,37-50`.
  - 8.0의 폼 관련 변경은 이 저장소가 쓰지 않는 기능뿐이다 [W8.0]. Django 6.0에서 EmailMessage가 바뀌었다 [D6.0]. Django 5.0부터 입력란에 aria 속성이 붙는다 [D5.0]. 감사 화면까지 영향이 갈지는 **추측**이다.
- **완료 상태**: `/contact-us/`에서 다섯 칸(Subject, Your Name, Your Email, Purpose, Body)을 채워 보내면 감사 화면이 뜬다. 문의 제출 수가 1 늘어난다. 개발 서버 콘솔에 메일 내용이 찍힌다.
- **확인 방법**
  ```powershell
  .venv\Scripts\python manage.py shell -c "from wagtail.contrib.forms.models import FormSubmission as F; print(F.objects.count())"
  ```
  보내기 전후로 돌려 1 늘었는지 본다. 그 사이에 브라우저에서 문의를 보내고, `runserver` 창에 `Subject: Contact message from Wagtail Demo site`가 찍히는지 본다.
- **함께 풀 문제**: P-02.

## P-19 블로그 날짜와 매장 영업시간 표시

- **판정**: 위험 낮음 · **체크리스트**: 블로그 (날짜), 매장 (영업시간 · 영업 상태 문구)
- **gap 줄**: 코드 · `USE_L10N`
- **근거**
  - `bakerydemo/settings/base.py:152`. 이 설정은 Django 5.0에서 제거됐다 [D5.0]. 값이 원래 True였으니 표시가 그대로일 것으로 **추측**한다.
  - 표시 위치: 날짜는 `bakerydemo/templates/blog/blog_index_page.html:38-39`, 영업시간은 `bakerydemo/templates/locations/location_page.html:41-52`, 영업 상태 문구는 `:22-25`(`bakerydemo/locations/models.py:185-186`의 `datetime.now()`를 쓴다).
- **완료 상태**: `/blog/`의 날짜 문자열과 `/locations/reykjavik/`의 영업시간 문자열이 업그레이드 전과 글자 그대로 같다. 영업 상태 문구가 두 가지 중 하나로 나온다.
- **확인 방법**: 「공통 준비」 4번의 비교에서 `blog.html`과 `location.html`을 본다. 영업 상태 문구는 시각에 따라 바뀌니, 같은 시간대에 기록했는지 확인하거나 그 줄은 빼고 본다.
- **함께 풀 문제**: 없음.

---

## 얽힌 묶음

| 묶음 | 문제 | 왜 함께 푸나 |
|---|---|---|
| 버전 본체 | P-01, P-02, P-04, P-06, P-07, P-08, P-09 | Python 3.12는 Wagtail 5.2 이상, Django 6은 Wagtail 8.0 이상이 필요하다 [W표]. 코드에서 제거되는 기능이 5.0(`wagtail.core` · 옛 패널)과 6.0(modeladmin · `Query`)에 몰려 있어서, 해당 판으로 넘어가기 전에 풀어야 한다 |
| 검색 | P-09, P-10, P-11 | `Query` 이동이 검색 화면 코드(P-09)와 fixture(P-11)에 함께 걸린다. 검색 결과 비교(P-10)는 P-09가 풀린 뒤에만 할 수 있다 |
| 데이터 · 마이그레이션 | P-07, P-11, P-12 | 마이그레이션 import를 고쳐야 StreamField 마이그레이션을 만들 수 있고, 둘 다 돼야 빈 DB 적재(P-11)를 확인할 수 있다 |
| 운영 | P-14, P-15, P-16 | whitenoise · django-storages를 올리는 일(P-14)과 `STORAGES`로 바꾸는 일(P-15)이 같은 설정 파일에서 일어난다. ☰ 메뉴(P-16)는 그 결과에 기댄다 |

## 올리지 않은 줄

| gap.md 줄 | 이유 |
|---|---|
| 패키지 · psycopg2, uwsgi | 문제 없음: psycopg2는 범위 안에 3.12 지원판(2.9.9 이상)이 있다. uwsgi는 추측이라 P-14의 확인 방법에서 함께 본다 |
| 코드 · `BASE_URL` | 목록 밖: 관리자 알림 메일의 링크에만 영향이 있다 |
| 코드 · 관리 화면 아이콘 | 목록 밖: 편집 화면에만 영향이 있다 |
| 코드 · 사이트맵 | 목록 밖이고, 로케일이 하나뿐이라 달라지지 않을 것이다 |
| 코드 · 기본 키 타입 | 문제 없음: `settings/base.py:91`에서 AutoField를 직접 지정해 두었다 |
| 템플릿 · 태그 화면에 `page`가 넘어가지 않음 | 기존 문제: 업그레이드 전부터 그렇다. P-17에서 기준으로 적어 두었다 |
| 프런트 · 푸터 소셜 아이콘 | 목록 밖: 다만 P-03을 풀면 영향을 받으니, 그때 함께 정한다 |
| 데이터 · 기존 DB의 검색어 기록 | 목록 밖: 관리 화면의 인기 검색어에만 영향이 있다. 옮기려면 `copy_daily_hits_from_wagtailsearch`를 쓴다 [W5.0] |
| 데이터 · 이미지 형식 | 문제 없음: 원본이 jpg · jpeg · png뿐이라 8.0의 AVIF · WebP 변경에 해당하지 않는다 |
