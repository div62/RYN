import pytest
import safety
from tools import apps, files
@pytest.fixture
def project(tmp_path, monkeypatch):
    folder = tmp_path / "project"
    folder.mkdir()
    monkeypatch.setattr(files, "PROJECT_DIR", folder)
    monkeypatch.setattr(safety, "ALLOWED_DIRS", [folder])
    return folder
def test_reads_file_in_project(project):
    (project / "notes.txt").write_text("hello", encoding="utf-8")
    assert files.read_file("notes.txt") == "hello"
@pytest.mark.parametrize("name", [".env", ".ENV", ".env.local"])
def test_blocks_env_files(project, name):
    (project / name).write_text("SECRET=1", encoding="utf-8")
    assert files.read_file(name).startswith("Blocked")
def test_blocks_files_outside_project(project):
    (project.parent / "outside.txt").write_text("private", encoding="utf-8")
    assert files.read_file("../outside.txt").startswith("Blocked")
    assert files.read_file(str(project.parent / "outside.txt")).startswith("Blocked")
FAKE_APPS = [
    {"Name": "Google Chrome", "AppID": "Chrome"},
    {"Name": "Visual Studio Code", "AppID": "Code"},
    {"Name": "Visual Studio 2022", "AppID": "VS"},
]
def test_finds_app_by_short_name():
    assert apps.find_apps("VS Code", FAKE_APPS)[0]["AppID"] == "Code"
def test_returns_all_matches_when_unsure():
    assert len(apps.find_apps("visual", FAKE_APPS)) == 2
def test_unknown_app_opens_nothing(monkeypatch):
    monkeypatch.setattr(apps, "list_apps", lambda: FAKE_APPS)
    monkeypatch.setattr(apps.subprocess, "Popen", lambda *a: pytest.fail("opened"))
    assert "No app" in apps.open_app("calc & del")