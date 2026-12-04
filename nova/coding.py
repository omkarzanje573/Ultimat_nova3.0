from pathlib import Path

from config import settings
from nova.files import _safe_target
from nova.tools import audit


TEMPLATES = {
    "python": {
        "README.md": "# Python project\n",
        "main.py": "def main():\n    print('NOVA project ready')\n\n\nif __name__ == '__main__':\n    main()\n",
        "tests/test_main.py": "def test_placeholder():\n    assert True\n",
    },
    "javascript": {
        "package.json": '{\n  "name": "nova-project",\n  "private": true,\n  "scripts": {"test": "node --test"}\n}\n',
        "index.js": "console.log('NOVA project ready');\n",
        "test/project.test.js": "const test = require('node:test');\nconst assert = require('node:assert');\ntest('placeholder', () => assert.ok(true));\n",
    },
}


def create_project(name: str, language: str = "python") -> dict:
    language = language.lower()
    if language not in TEMPLATES:
        raise ValueError("Supported project types: python, javascript")
    target = _safe_target(name)
    if target.exists():
        raise FileExistsError("Project directory already exists")
    target.mkdir(parents=True)
    for relative, content in TEMPLATES[language].items():
        file = target / relative
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")
    audit("create_project", f"{language}:{target}", approved=True)
    return {"ok": True, "path": str(target), "language": language}
