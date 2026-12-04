from config import settings
from nova.files import create_file, list_files


def test_create_and_list_approved_file(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "approved_directory", str(tmp_path))
    created = create_file("nova/test.txt", "hello")
    assert created["ok"] is True
    assert created["path"].replace("\\", "/").endswith("nova/test.txt")

    items = list_files("nova")
    assert any(item["name"] == "test.txt" for item in items)
