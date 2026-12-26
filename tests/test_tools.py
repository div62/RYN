import pytest
import safety
from tools import files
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