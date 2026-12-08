# bakerydemo — 현행 판으로 올리기

레거시 bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 올린 뒤에도 지킬 것은 `notes/request.md`의 「유지할 기능」 그대로다. 그 목록을 여기에 옮겨 적지 않는다.

| 문서 | 내용 |
|---|---|
| `notes/request.md` | 목표와 유지할 기능(기준) |
| `notes/problems.md` | 올리기를 막는 것과 깨질 위험(P-01~), 문제마다 완료 상태와 확인 방법 |

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` | 고치기 전에 묻는다 |
| `.claude/` | 고치기 전에 묻는다 |

## 실행 환경

명령은 이 저장소 폴더(`manage.py`가 있는 곳)에서 Windows PowerShell 표기로 친다. 가상환경을 활성화하지 않고 앱 Python을 직접 부른다.

- 앱 Python: `.\.venv\Scripts\python.exe`
- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv\Scripts\python.exe manage.py test`

## 보고 틀

1. 결론 한 줄
2. 근거가 있는 표 (근거 = 파일:줄 또는 명령 출력)
3. 사람이 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 공통 규칙

- 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다.
- 커밋과 태그는 사람이 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.
