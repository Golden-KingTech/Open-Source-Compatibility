import json
import sys

from open_source_compatibility.cli import main
from open_source_compatibility.checker import run_checks
from open_source_compatibility.host import probe_python


def test_probe_current_interpreter():
    result = probe_python(sys.executable, ["pytest", "osc-nonexistent-package-42"])
    assert result["python_version"]
    assert result["dependencies"]["pytest"]
    assert result["dependencies"]["osc-nonexistent-package-42"] is None


def test_missing_host_is_not_reported_as_pass():
    report = run_checks({"dependencies": {"pytest": ">=8"}}, host_unavailable=True)
    assert report.python_version == "Not detected"
    assert report.checks[0].status == "warn"
    assert report.checks[-1].status == "warn"


def test_json_and_html_are_composable(monkeypatch, capsys, tmp_path):
    path = tmp_path / "report.html"
    monkeypatch.setattr(sys, "argv", ["osc-check", "--json", "--html-report", str(path)])
    assert main() == 0
    output = capsys.readouterr()
    assert json.loads(output.out)["score"] == 100
    assert path.exists()
    assert "HTML report written" in output.err


def test_strict_rejects_warning(monkeypatch, tmp_path):
    config = tmp_path / "config.json"
    config.write_text('{"dependencies":{"pytest":">=999"}}', encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["osc-check", "--config", str(config), "--strict"])
    assert main() == 1


def test_maximum_minor_version_includes_patch_releases():
    assert run_checks({"max_python": "3.12"}, host={"python_version": "3.12.9", "dependencies": {}}).checks[0].status == "pass"
