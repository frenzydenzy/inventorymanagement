import json
import subprocess
import sys
from pathlib import Path
import pytest
import yaml
from ai_code_secure.cli import generate_test_fixture, init_repo, main


def test_generate_test_fixture_detects_all_rules_and_preserves_existing_file(tmp_path: Path, monkeypatch):
    init_repo(tmp_path)
    fixture_path = tmp_path / "tests" / "fixtures" / "security-demo.js"
    monkeypatch.setattr(sys, "argv", ["ai-code-secure", "generate-test", "--output", str(fixture_path)])
    main()

    context_path = tmp_path / "context.json"
    context_path.write_text(json.dumps({"changed_files": [{"path": "tests/fixtures/security-demo.js", "status": "A"}]}))
    output_path = tmp_path / "findings.json"
    scanner_path = tmp_path / ".ai-code-secure" / "skills" / "vulnerability-review" / "scripts" / "static_rule_scanner.py"
    subprocess.run(
        [sys.executable, str(scanner_path), "--context", str(context_path), "--output", str(output_path), "--repo-root", str(tmp_path)],
        check=True,
    )
    findings = json.loads(output_path.read_text(encoding="utf-8"))["findings"]
    assert {finding["rule_id"] for finding in findings} == {"CX-001", "CX-002", "CX-003", "SQ-001", "SQ-002"}

    original = fixture_path.read_text(encoding="utf-8")
    with pytest.raises(FileExistsError):
        generate_test_fixture(fixture_path)
    with pytest.raises(SystemExit) as exit_info:
        main()
    assert exit_info.value.code == 2
    assert fixture_path.read_text(encoding="utf-8") == original


def test_generate_test_fixture_default_output(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["ai-code-secure", "generate-test"])
    main()
    fixture_path = tmp_path / "tests" / "fixtures" / "ai_code_secure_vulnerable.js"
    assert fixture_path.is_file()
    assert "TEST FIXTURE ONLY" in fixture_path.read_text(encoding="utf-8")


def test_generate_test_fixture_module_entry_point(tmp_path: Path):
    output = tmp_path / "module-fixture.js"
    subprocess.run(
        [sys.executable, "-m", "ai_code_secure", "generate-test", "--output", str(output)],
        check=True,
    )
    assert output.is_file()


@pytest.mark.parametrize("has_findings", [True, False])
def test_vulnerability_markdown_report(tmp_path: Path, has_findings):
    init_repo(tmp_path)
    config_path = tmp_path / "ai-code-secure.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config["reporting"]["vulnerability_reports_dir"] = "docs/custom-reports"
    config["reporting"]["artifacts_dir"] = ".ai-code-secure/custom-artifacts"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    context_path = tmp_path / "context.json"
    context_path.write_text(json.dumps({"metadata": {"feature_branch": "feature/demo", "commit_sha": "1234567890abcdef"}}))
    vulnerability_path = tmp_path / "vulnerability.json"
    finding = {
        "rule_id": "CX-002", "title": "Hardcoded credential", "severity": "HIGH",
        "file_path": "src/app.js", "line_number": 4, "description": "Credential found",
        "remediation_plan": "Use an environment variable", "snippet": "SUPER_SECRET_EXAMPLE_VALUE",
    }
    vulnerability_path.write_text(json.dumps({"findings": [finding] if has_findings else [], "remediation_required": has_findings}))
    renderer = tmp_path / ".ai-code-secure/skills/vulnerability-review/scripts/render_vulnerability_report.py"
    subprocess.run(
        [sys.executable, str(renderer), "--config", str(config_path), "--context", str(context_path), "--vulnerability", str(vulnerability_path)],
        cwd=tmp_path,
        check=True,
    )
    report_path = tmp_path / "docs/custom-reports/vulnerability-feature-demo-1234567.md"
    markdown = report_path.read_text(encoding="utf-8")
    assert (tmp_path / ".ai-code-secure/custom-artifacts/vulnerability-report.md").read_text(encoding="utf-8") == markdown
    assert "SUPER_SECRET_EXAMPLE_VALUE" not in markdown
    assert ("CX-002" in markdown) == has_findings
    assert ("No vulnerabilities or quality findings were reported." in markdown) != has_findings


def test_vulnerability_markdown_rejects_missing_remediation_decision(tmp_path: Path):
    init_repo(tmp_path)
    context_path = tmp_path / "context.json"
    context_path.write_text(json.dumps({"metadata": {"feature_branch": "feature/demo", "commit_sha": "1234567890abcdef"}}))
    vulnerability_path = tmp_path / "vulnerability.json"
    vulnerability_path.write_text(json.dumps({"findings": []}))
    renderer = tmp_path / ".ai-code-secure/skills/vulnerability-review/scripts/render_vulnerability_report.py"
    result = subprocess.run(
        [sys.executable, str(renderer), "--context", str(context_path), "--vulnerability", str(vulnerability_path)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert not (tmp_path / "docs/vulnerability_report/vulnerability-feature-demo-1234567.md").exists()


@pytest.mark.parametrize("has_configured_directory", [True, False])
def test_vulnerability_markdown_default_directory(tmp_path: Path, has_configured_directory):
    init_repo(tmp_path)
    if not has_configured_directory:
        config_path = tmp_path / "ai-code-secure.yaml"
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        del config["reporting"]["vulnerability_reports_dir"]
        config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    context = tmp_path / "context.json"
    context.write_text(json.dumps({"metadata": {"feature_branch": "feature/demo", "commit_sha": "1234567890abcdef"}}))
    vulnerability = tmp_path / "vulnerability.json"
    vulnerability.write_text(json.dumps({"findings": [], "remediation_required": False}))
    renderer = tmp_path / ".ai-code-secure/skills/vulnerability-review/scripts/render_vulnerability_report.py"
    subprocess.run(
        [sys.executable, str(renderer), "--context", str(context), "--vulnerability", str(vulnerability)],
        cwd=tmp_path,
        check=True,
    )
    assert (tmp_path / "docs/vulnerability_report/vulnerability-feature-demo-1234567.md").is_file()
    assert not (tmp_path / "docs/impact-reports/vulnerability-feature-demo-1234567.md").exists()


def test_publish_vulnerability_report_isolated_and_rejects_stale_run(tmp_path: Path):
    repo = tmp_path / "repo"
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-b", "main", str(repo)], check=True, capture_output=True)
    subprocess.run(["git", "init", "--bare", str(remote)], check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Developer"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=repo, check=True)
    init_repo(repo, platform="github")
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-m", "initialize"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "checkout", "-b", "feature/report-test"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "remote", "add", "origin", str(remote)], cwd=repo, check=True)
    subprocess.run(["git", "push", "-u", "origin", "feature/report-test"], cwd=repo, check=True, capture_output=True)
    scanned_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    subprocess.run(["git", "checkout", "-b", "ai-remediation/report-test"], cwd=repo, check=True, capture_output=True)
    (repo / "agent-scratch.txt").write_text("leave untouched", encoding="utf-8")
    context = tmp_path / "context.json"
    context.write_text(json.dumps({"metadata": {"feature_branch": "feature/report-test", "commit_sha": scanned_commit}}))
    report = tmp_path / "report.md"
    report.write_text("# Vulnerability Analysis Report\n", encoding="utf-8")
    publisher = repo / ".ai-code-secure/skills/vulnerability-review/scripts/publish_vulnerability_report.py"
    command = [
        sys.executable, str(publisher), "--context", str(context), "--report", str(report),
        "--branch", "feature/report-test", "--commit", scanned_commit,
    ]
    subprocess.run(command, cwd=repo, check=True, capture_output=True, text=True)

    report_path = f"docs/vulnerability_report/vulnerability-feature-report-test-{scanned_commit[:7]}.md"
    remote_report = subprocess.check_output(
        ["git", "--git-dir", str(remote), "show", f"feature/report-test:{report_path}"], text=True,
    )
    assert remote_report == "# Vulnerability Analysis Report\n"
    changed = subprocess.check_output(
        ["git", "--git-dir", str(remote), "diff-tree", "--no-commit-id", "--name-only", "-r", "feature/report-test"], text=True,
    ).splitlines()
    assert changed == [report_path]
    message = subprocess.check_output(["git", "--git-dir", str(remote), "log", "-1", "--format=%s", "feature/report-test"], text=True)
    assert "[skip ci]" in message
    assert subprocess.check_output(["git", "branch", "--show-current"], cwd=repo, text=True).strip() == "ai-remediation/report-test"
    assert (repo / "agent-scratch.txt").read_text(encoding="utf-8") == "leave untouched"

    stale = subprocess.run(command, cwd=repo, capture_output=True, text=True)
    assert stale.returncode != 0
    assert "advanced since the scan" in stale.stderr

    for protected_branch in ("main", "master", "ai-remediation/report-test"):
        context.write_text(json.dumps({"metadata": {"feature_branch": protected_branch, "commit_sha": scanned_commit}}))
        protected_command = [*command[:-4], "--branch", protected_branch, "--commit", scanned_commit]
        rejected = subprocess.run(protected_command, cwd=repo, capture_output=True, text=True)
        assert rejected.returncode != 0
        assert "only be published to feature branches" in rejected.stderr


def test_agent_two_specs_and_scanner(tmp_path: Path):
    init_repo(tmp_path)

    agent_md = tmp_path / ".ai-code-secure" / "agents" / "vulnerability-review.agent.md"
    skill_md = tmp_path / ".ai-code-secure" / "skills" / "vulnerability-review" / "SKILL.md"
    scanner_py = (
        tmp_path / ".ai-code-secure" / "skills" / "vulnerability-review" / "scripts" / "static_rule_scanner.py"
    )

    assert agent_md.exists()
    assert skill_md.exists()
    assert scanner_py.exists()

    skill_content = skill_md.read_text(encoding="utf-8")
    assert "<reporting.artifacts_dir>/vulnerability-report.json" in skill_content
    assert "<reporting.vulnerability_reports_dir>/vulnerability-<sanitized_branch>-<short_sha>.md" in skill_content
    assert "remediation_required" in skill_content
    assert "omits raw source snippets" in skill_content

    _, fm, _ = agent_md.read_text(encoding="utf-8").split("---", 2)
    meta = yaml.safe_load(fm)
    assert meta["name"] == "vulnerability-review"
    assert meta["mode"] == "read-only"
    assert meta["output_artifact"] == ".ai-code-secure/artifacts/vulnerability-report.json"

    # Create sample vulnerable JS file and clean JS file
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "vuln.js").write_text(
        'const API_KEY = "supersecretkey12345";\n'
        'function run(input) {\n'
        '  try { return eval(input); } catch (e) {}\n'
        '}\n',
        encoding="utf-8",
    )
    (tmp_path / "src" / "clean.js").write_text(
        'export function add(a, b) { return a + b; }\n',
        encoding="utf-8",
    )

    context_path = tmp_path / ".ai-code-secure" / "artifacts" / "context-report.json"
    context_path.parent.mkdir(parents=True, exist_ok=True)
    context_path.write_text(
        json.dumps(
            {
                "metadata": {"feature_branch": "feature/test", "base_branch": "main"},
                "changed_files": [
                    {"path": "src/vuln.js", "status": "M"},
                    {"path": "src/clean.js", "status": "A"},
                ],
            }
        ),
        encoding="utf-8",
    )

    output_path = tmp_path / ".ai-code-secure" / "artifacts" / "static-findings.json"
    subprocess.run(
        [
            sys.executable,
            str(scanner_py),
            "--context",
            str(context_path),
            "--output",
            str(output_path),
            "--repo-root",
            str(tmp_path),
        ],
        check=True,
    )

    results = json.loads(output_path.read_text(encoding="utf-8"))
    rule_ids = {f["rule_id"] for f in results["findings"]}
    assert {"CX-001", "CX-002", "SQ-001"}.issubset(rule_ids)
    assert all(f["file_path"] == "src/vuln.js" for f in results["findings"])