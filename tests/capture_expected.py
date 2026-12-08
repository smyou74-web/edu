"""기대값 뜨기 — 2022 원본(태그 legacy-start · 원본 가상환경 .venv)이 실제로 낸 출력을 tests/expected/에 쓴다.

사람이 승인한 한 번만 쓰는 도구다(2026-12-08). 저장소 루트에서 실행한다:

    .\\.venv\\Scripts\\python.exe tests\\capture_expected.py

- 원본 판(Python 3.10 · Django 4.0.10 · Wagtail 2.16.3)이 아니거나, 앱 코드가 legacy-start와 다르거나,
  tests/expected/에 이미 파일이 있으면 아무것도 쓰지 않고 멈춘다.
- 실제 DB(bakerydemodb)와 그림 폴더(bakerydemo/media)는 건드리지 않는다: 메모리 테스트 DB와 임시 그림 폴더를 쓴다.
- 관찰하는 방법은 테스트와 같은 tests/support.py를 쓴다.
"""
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ORIGINAL = {"python": (3, 10), "django": "4.0.10", "wagtail": "2.16.3", "tag": "legacy-start"}
APP_PATHS = ["bakerydemo", "manage.py", "requirements", "requirements.txt"]


def stop(message):
    print("멈춤: " + message)
    sys.exit(1)


def git(*args):
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8")


def check_original():
    if sys.version_info[:2] != ORIGINAL["python"]:
        stop(f"원본 Python {ORIGINAL['python']}이 아니다: {platform.python_version()}")
    import django
    import wagtail
    if django.get_version() != ORIGINAL["django"] or wagtail.__version__ != ORIGINAL["wagtail"]:
        stop(f"원본 판이 아니다: Django {django.get_version()} · Wagtail {wagtail.__version__}")
    if git("diff", "--quiet", ORIGINAL["tag"], "--", *APP_PATHS).returncode != 0:
        stop(f"앱 코드가 {ORIGINAL['tag']}와 다르다(git diff {ORIGINAL['tag']} -- {' '.join(APP_PATHS)})")
    untracked = git("ls-files", "--others", "--exclude-standard", "--", *APP_PATHS).stdout.strip()
    if untracked:
        stop("앱 폴더에 git이 모르는 파일이 있다:\n" + untracked)


def main():
    os.chdir(REPO)  # 설정의 템플릿 경로(bakerydemo/templates)가 저장소 루트 기준이다
    sys.path.insert(0, str(REPO))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")

    import django
    django.setup()
    check_original()

    from tests import support
    expected_dir = support.EXPECTED_DIR
    if expected_dir.exists() and any(expected_dir.iterdir()):
        stop(f"{expected_dir.relative_to(REPO)}에 이미 기대값이 있다. 기대값은 한 번만 뜬다.")

    from django.test import Client
    from django.test.runner import DiscoverRunner
    from django.test.utils import override_settings

    runner = DiscoverRunner(verbosity=0, interactive=False)
    runner.setup_test_environment()
    old_config = runner.setup_databases()  # 메모리 테스트 DB(실제 DB가 아니다)
    media = tempfile.mkdtemp(prefix="bakerydemo-expected-media-")
    try:
        with override_settings(MEDIA_ROOT=media):
            support.load_site_data()
            client = Client()
            results = {name: support.observe(name, client) for name in support.OBSERVERS}
    finally:
        runner.teardown_databases(old_config)
        runner.teardown_test_environment()
        shutil.rmtree(media, ignore_errors=True)

    expected_dir.mkdir(parents=True, exist_ok=True)
    for name, observed in results.items():
        text = json.dumps(observed, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
        (expected_dir / f"{name}.json").write_bytes(text.encode("utf-8"))

    import wagtail
    source = {
        "what": "2022 원본이 실제로 낸 출력. tests/capture_expected.py로 떴다. 고치지 않는다.",
        "tag": ORIGINAL["tag"],
        "commit": git("rev-parse", ORIGINAL["tag"] + "^{commit}").stdout.strip(),
        "python": platform.python_version(),
        "django": django.get_version(),
        "wagtail": wagtail.__version__,
        "frozen_times": {label: moment.isoformat() for label, moment in support.FROZEN_TIMES.items()},
        "default_time": support.DEFAULT_TIME.isoformat(),
        "files": sorted(f"{name}.json" for name in results),
    }
    text = json.dumps(source, ensure_ascii=False, indent=1) + "\n"
    (expected_dir / "_source.json").write_bytes(text.encode("utf-8"))
    print(f"기대값 {len(results)}개를 {expected_dir.relative_to(REPO)}에 썼다.")


if __name__ == "__main__":
    main()
