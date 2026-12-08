# 올리기 갭 — Wagtail 8.1 · Django 6 · Python 3.12

조사일: 2026-12-08. 고치거나 설치하지 않고 코드·문서만 읽었다.

- 설치된 판: Python 3.10 · Django 4.0.10 · Wagtail 2.16.3. `py -3.15 ..\setup\kituv.py pip list -p .venv`로 확인했다(py 런처에 3.12가 없어서 3.15로 실행). `pip check`는 이상 없음.
- 기준 체크리스트: `notes/request.md`의 「유지할 기능」 8개(메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · API · 데이터). `notes/keep.md`에는 체크리스트 항목이 없다. 8개에 없는 영향은 「목록 밖」으로 적었다.
- 「확인」 칸: 확인 = 코드와 문서로 직접 확인함. 추측 = 문서에 없어서 추론함.

| 구분 | 판정 | 무엇 | 근거 (파일:줄) | 요구 범위 / 바뀐 점 (출처) | 체크리스트 영향 | 확인 |
|---|---|---|---|---|---|---|
| 패키지 | **막음** | Python 판 | `runtime.txt:1` (3.10.2), `Dockerfile:1` (python:3.9-slim), `Dockerfile:33` (python3.9 venv), `.venv` 3.10 | Django 6.0은 Python 3.12~3.14만 지원한다 [D6.0]. Wagtail 8.1은 Python 3.11 이상이고 3.10 지원을 끊었다 [W표][W8.1][P-wagtail] | 전체 | 확인 |
| 패키지 | **막음** | Django | `requirements/base.txt:1` (`>=4.0,<4.1`), 설치된 판 4.0.10 | Wagtail 8.1은 `Django>=5.2`를 요구하고, 지원 표에는 5.2 · 6.0 · 6.1이 있다 [P-wagtail][W표] | 전체 | 확인 |
| 패키지 | **막음** | Wagtail | `requirements/base.txt:3` (`>=2.16,<2.17`), 설치된 판 2.16.3 | 2.16은 Django 3.2 · 4.0과 Python 3.7~3.10만 지원한다. Django 6.0은 Wagtail 8.0부터 지원한다 [W표]. 공식 권장은 기능 릴리스를 한 단계씩 올리고, Django · Python은 따로 올리는 것이다 [W표] | 전체 | 확인 |
| 패키지 | **막음** | wagtailfontawesome | `requirements/base.txt:4` (`<1.2`), 설치된 판 1.1.4, `settings/base.py:65` | 패키지 훅이 `wagtail.core`와 `wagtail.wagtailcore`만 import한다 (`.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:11-13`, 최신 1.2.1도 같다 [GitLab]). `wagtail.core`는 5.0에서 제거됐다 [W5.0]. 최신판은 1.2.1(2020-01)이고 의존성이 `wagtail>=1.4.0`이라 상한이 없다. 그래서 pip은 설치를 막지 않고, 실행할 때 ImportError가 난다 [P-wfa]. 기동할 때 바로 깨지는지 첫 요청에서 깨지는지는 **추측** | 전체 | 확인 (실패 시점은 추측) |
| 패키지 | **막음** | django-debug-toolbar | `requirements/base.txt:5` (`<4`), 설치된 판 3.8.1, `urls.py:5,24`, `settings/base.py:66,78` | Django 6.0 지원을 처음 선언한 판은 6.2.0이다 [DDT] | 전체 (운영 설정도 `base.py`를 물려받음) | 범위는 확인, 3.8.1이 실제로 깨지는지는 추측 |
| 패키지 | 위험 | django-dotenv | `requirements/base.txt:2` (`==1.4.1`), `manage.py:5,9`, `wsgi.py:12,16` | 최신판 1.4.2가 2017-12에 나왔고, Python 분류자가 3.4까지다 [P-dotenv] | 전체 (기동) | 추측 |
| 패키지 | 위험 | Wagtail을 따라 올라가는 간접 의존성 | 설치된 판: modelcluster 5.3, taggit 2.1.0, DRF(djangorestframework) 3.15.1, django-filter 21.1, Willow 1.4.1, treebeard 4.7.1 | 8.1의 요구: modelcluster `>=6.5,<7`, taggit `>=5,<7`, DRF `>=3.18`, django-filter `>=23.3`, Willow `>=1.11`, treebeard `>=4.8,<6` [P-wagtail]. requirements에 고정돼 있지 않아서 Wagtail과 함께 올라간다 | 블로그 (태그 = taggit), API (DRF), 데이터 (페이지 트리 = treebeard) | 범위는 확인, 동작 변화는 추측 |
| 패키지 | **막음 (운영)** | 운영 의존성 | `requirements/production.txt:2` (elasticsearch 5.5.3), `:4` (dj-database-url 0.4.1), `:7` (whitenoise<5.1), `:8` (boto3 1.9.189), `:9` (google-cloud-storage 1.20.0), `:10` (django-storages<1.9), `:12` (botocore<1.13), `:14` (django-redis 5.2.0), `:15` (django_cache_url 2.0.0) | whitenoise는 6.11.0부터 Django 6.0을 지원한다 [WN]. django-redis 최신 7.0.0은 Django `>=5.2`를 요구한다 [P]. boto3 · botocore · google-cloud-storage는 Python 분류자가 3.7까지, dj-database-url · django-cache-url은 3.5까지다 [P]. django-storages 최신 1.14.6도 분류자가 Django 5.1까지다 [P] | 운영 배포 전체 | 범위는 확인, Python 3.12와 Django 6에서 실제로 깨지는지는 추측 |
| 패키지 | 문제 없음 | psycopg2, uwsgi | `requirements/production.txt:6` (`<3.0`), `:5` (`>=2.0.17,<2.1`) | psycopg2는 2.9.9부터 Python 3.12를 지원하고, 이 판이 범위 안에 있다 [PG]. uwsgi가 몇 판부터 Python 3.12를 지원하는지는 확인하지 못했다. 범위 안의 최신은 2.0.31이다 | – | psycopg2는 확인, uwsgi는 추측 |
| 코드 | **막음** | `wagtail.core` import | `urls.py:9`, `settings/base.py:60`, `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8` | 3.0에서 이름이 바뀌었고 5.0에서 제거됐다. `wagtail updatemodulepaths`로 한꺼번에 바꿀 수 있다 [W3.0][W5.0] | 전체 | 확인 |
| 코드 | **막음** | 마이그레이션 8개의 `wagtail.core` import | `base/migrations/0001:8-9`, `0002:6-7` · `blog/migrations/0001:10-11`, `0003:6-7` · `breads/migrations/0001:8-9`, `0003:6-7` · `locations/migrations/0001:9-10`, `0003:6-7` | 근거는 위 줄과 같다. 이대로는 `migrate`를 실행할 수 없다 | 데이터 | 확인 |
| 코드 | **막음** | `edit_handlers` 모듈과 옛 패널 클래스 | `base/models.py:8-19`, `blog/models.py:13,16,18`, `breads/models.py:7-8,14`, `locations/models.py:10,13` | 5.0에서 `wagtail.admin.edit_handlers` 모듈과 `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`이 제거됐다 [W5.0] | 전체 (모델 import 실패) | 확인 |
| 코드 | **막음** | modeladmin | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72` | 6.0에서 제거됐다. 대안은 snippets나 외부 패키지 `wagtail-modeladmin`이다 [W5.1][W6.0] | 전체 (관리 기능이지만 import가 실패하면 사이트 전체가 안 뜸) | 확인 |
| 코드 | **막음** | 검색어 기록용 `Query` | `search/views.py:6`, `:38-41` | 6.0부터 `wagtail.search`에 없다. `wagtail.contrib.search_promotions`로 옮겨졌고, 이 앱은 이미 `settings/base.py:44`에 들어 있다 [W5.0][W6.0] | 전체 (URLconf import 실패) | 확인 |
| 코드 | 위험 | 검색 일치 방식 | `search/views.py:20-36`, `blog/models.py:91-92`, `breads/models.py:143-144`, `locations/models.py:160-162` | 5.0부터 `search()`는 정확한 단어만 일치시키고, 6.0에서 `partial_match`가 제거됐다 [W5.0][W6.0]. 단어 일부로 찾던 검색은 결과가 줄어들 수 있다 | **검색** | 변경 내용은 확인, 결과가 얼마나 달라질지는 추측 |
| 코드 | 위험 | 검색 설정 `INDEX` | `settings/base.py:182` | 8.0에서 `INDEX`가 `INDEX_PREFIX`로 바뀌었다 [W8.0]. 지금 쓰는 database 백엔드에도 영향이 있는지는 **추측** | 검색 | 변경 내용은 확인, 영향은 추측 |
| 코드 | **막음 (운영)** | Elasticsearch 5 백엔드 | `settings/production.py:51,54,62` | ES5 · ES6 백엔드는 6.0에서 제거됐고, ES7이나 ES8을 써야 한다 [W6.0]. `RequestsHttpConnection`이 elasticsearch 8.x에 남아 있는지는 확인하지 못했다 | 검색 (`ELASTICSEARCH_ENDPOINT`를 설정한 경우만) | 백엔드 제거는 확인, 연결 클래스는 추측 |
| 코드 | 위험 | 파일 저장소 설정 | `settings/production.py:92,101,110` | Django 5.1에서 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`가 제거됐고 `STORAGES`로 바꿔야 한다 [D4.2][D5.1]. 옛 설정을 남겨 두면 어떻게 되는지는 문서에 없다. **오류 없이 무시되고 S3 · GCS 대신 로컬에 저장될 것으로 추측** | 데이터 (이미지 링크), 메뉴 (정적 JS) | 제거는 확인, 동작은 추측 |
| 코드 | 위험 | 외부 연동 API v2 | `api.py:15-17`, `urls.py:22` | 8.1에서는 동작한다. 8.2부터 경고가 나고 9.0에서 제거될 예정이다 [W8.1]. 2.16에서 8.1 사이에 응답 필드가 바뀌었는지는 릴리스 노트에서 찾지 못했다 | **API** | 일정은 확인, 응답이 바뀌는지는 추측 |
| 코드 | 위험 낮음 | 문의 메일 발송 | `base/models.py:341` (`AbstractEmailForm`) | 8.0의 폼 관련 변경은 이 저장소가 쓰지 않는 `submissions_list_view_class`뿐이다 [W8.0]. Django 6.0의 EmailMessage 변경은 Wagtail 내부에서 처리될 것으로 **추측** [D6.0] | 문의 | 추측 |
| 코드 | 위험 낮음 | 블로그 태그 경로 (routable page) | `blog/models.py:181-198` | 8.0 · 8.1 노트에 관련 변경이 없다 | 블로그 | 추측 |
| 코드 | 위험 낮음 | `USE_L10N` | `settings/base.py:152` | Django 5.0에서 제거됐다 [D5.0]. 값이 원래 True였으니 날짜와 영업시간 표시는 그대로일 것이다 | 블로그 (날짜), 매장 (영업시간) | 추측 |
| 코드 | 위험 | `BASE_URL` | `settings/dev.py:7`, `settings/production.py:34` | 5.0부터 인식하지 않는다. 대신 `WAGTAILADMIN_BASE_URL`을 쓴다 [W3.0][W5.0] | 목록 밖 (관리자 알림 메일의 링크) | 확인 |
| 코드 | 위험 낮음 | 관리 화면 아이콘 | `base/blocks.py:48,59,66`, `base/wagtail_hooks.py:43,51,64` (`fa-*`) | 6.0에서 아이콘 폰트가 제거됐다 [W6.0] | 목록 밖 (편집 화면) | 제거는 확인, 화면에 어떻게 보일지는 추측 |
| 코드 | 위험 낮음 | 사이트맵 | `urls.py:21`, `settings/base.py:189` (`WAGTAIL_I18N_ENABLED`) | 8.1부터 다국어 설정이 켜져 있으면 모든 로케일의 페이지가 들어간다 [W8.1]. 지금 데이터에는 로케일이 하나뿐이라 달라지지 않을 것이다 | 목록 밖 | 추측 |
| 코드 | 문제 없음 | 기본 키 타입 | `settings/base.py:91` (AutoField를 직접 지정) | Django 6.0에서 기본값이 BigAutoField로 바뀌었지만, 직접 지정해 두면 그대로 유지된다 [D6.0] | 데이터 | 확인 |
| 템플릿 | **막음** | fontawesome 템플릿 태그 | `templates/includes/head.html:30-31` | 위의 wagtailfontawesome 패키지를 빼면 `{% load wagtailfontawesome %}`가 오류를 내고, 이 파일을 쓰는 모든 화면이 500이 된다 | 전체 | 확인 (Django 템플릿 규칙) |
| 템플릿 | 위험 낮음 | 템플릿 변수 `self` | `templates/base.html:7,12`, `templates/includes/header.html:27` | 메뉴의 active 표시와 경로 표시가 `self`에 기대고 있다. 8.x 노트에는 `self`를 없앤다는 언급이 없다 | 메뉴 | 추측 |
| 템플릿 | 기존 문제 | 태그 화면에 `page`가 넘어가지 않음 | `blog/models.py:198`, `templates/blog/blog_index_page.html:16-18` | 지금도 태그 화면에는 제목과 태그 목록이 비어 있다. 업그레이드 때문에 생긴 변화와 섞이지 않도록 기준으로 기록해 둬야 한다 | 블로그 | 확인 (코드) |
| 템플릿 | 위험 낮음 | 문의 폼 HTML | `templates/base/form_page.html:27,37-50` | Django 5.0부터 입력란에 `aria-describedby`와 `aria-invalid`가 붙는다 [D5.0]. 마크업만 바뀌고 전송과 감사 화면은 그대로일 것이다 | 문의 | 변경은 확인, 영향은 추측 |
| 프런트 | 위험 | 푸터 소셜 아이콘 | `templates/includes/footer.html:9,17,25` | 아이콘 CSS가 wagtailfontawesome 패키지에서 온다 (`head.html:31`). 패키지를 빼고 다른 CSS를 넣지 않으면 아이콘이 사라진다 | 목록 밖 | 추측 |
| 프런트 | 위험 낮음 | ☰ 메뉴 | `templates/base.html:42-43`, `templates/includes/header.html:8` | jQuery와 Bootstrap은 저장소 안의 정적 파일이라 버전 올리기와 상관없다. 다만 운영에서는 위의 파일 저장소 설정이 정적 파일 제공 방식을 바꿀 수 있다 | **메뉴** | 추측 |
| 데이터 | 위험 | StreamField 저장 형식 | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` | 3.0부터 5.x까지는 `use_json_field=True`가 필수였고, 6.0부터는 이 옵션이 아무 효과가 없다 [W3.0][W5.0][W6.0]. JSONField로 바꾸는 마이그레이션이 생기는데, 기존 본문이 어떻게 변환되는지는 **추측** | **데이터**, 본문이 있는 모든 화면 | 요구는 확인, 변환 결과는 추측 |
| 데이터 | **막음** | 초기 데이터의 검색어 기록 | `base/fixtures/bakerydemo.json:1142-1181` (`wagtailsearch.query` · `querydailyhits`) | 모델이 `search_promotions`로 옮겨졌다 [W5.0][W6.0]. 그래서 `load_initial_data.py:41`의 loaddata가 실패하고, 이 명령을 부르는 `docker-entrypoint.sh:16`과 `.gitpod.yml:13`도 멈출 것이다 | 데이터 (초기 적재) | 이동은 확인, 실패는 추측 |
| 데이터 | **막음** | 초기 데이터의 페이지 권한 | `base/fixtures/bakerydemo.json:1451-1516` (`permission_type`) | `permission_type` 필드가 6.0에서 제거됐고 `permission` FK로 바뀌었다 [W5.1][W6.0] | 데이터 (초기 적재) | 제거는 확인, 실패는 추측 |
| 데이터 | 위험 | 기존 DB의 검색어 기록 | (DB) | 5.0 노트는 `copy_daily_hits_from_wagtailsearch` 명령으로 옮기라고 안내한다 [W5.0] | 목록 밖 (관리 화면의 인기 검색어) | 확인 |
| 데이터 | 위험 낮음 | SQLite 요구 사항 | `settings/base.py:116-120` | Wagtail 3.0부터 SQLite JSON1 확장이 필요하고 [W3.0], Django 5.1부터 SQLite 3.31 이상이 필요하다 [D5.1]. Python 3.12에 들어 있는 SQLite가 이 조건을 채울 것으로 **추측** | 데이터 | 추측 |
| 데이터 | 문제 없음 | 이미지 형식 | `base/fixtures/media/original_images/` (jpg · jpeg 38개, png 1개) | 8.0의 AVIF · WebP 변환 기본값 변경은 해당하지 않는다 [W8.0] | 데이터 | 확인 |

## 출처

- [W표] https://docs.wagtail.org/en/stable/releases/upgrading.html
- [W3.0] [W5.0] [W5.1] [W6.0] [W7.0] [W8.0] [W8.1]: `https://docs.wagtail.org/en/stable/releases/<판>.html`
- [D4.2] [D5.0] [D5.1] [D6.0]: `https://docs.djangoproject.com/en/<판>/releases/<판>/`
- [P-wagtail] https://pypi.org/pypi/wagtail/8.1/json
- [P-wfa] https://pypi.org/pypi/wagtailfontawesome/json
- [GitLab] https://gitlab.com/alexgleason/wagtailfontawesome/-/raw/master/wagtailfontawesome/wagtail_hooks.py
- [DDT] https://django-debug-toolbar.readthedocs.io/en/latest/changes.html
- [P-dotenv] https://pypi.org/pypi/django-dotenv/json
- [WN] https://whitenoise.readthedocs.io/en/stable/changelog.html
- [PG] https://www.psycopg.org/docs/news.html
- [P]: 해당 패키지의 `https://pypi.org/pypi/<이름>/json`

## 덧붙임

- 업그레이드 순서: Django 6은 Wagtail 8.0 이상에서만 쓸 수 있다. Python 3.12는 Wagtail 5.2부터 지원한다 [W표]. 그래서 Wagtail을 먼저 한 단계씩 올리고 Django와 Python은 따로 올리면, 막는 줄들이 판마다 차례로 드러난다.
