import argparse
import json
import re
import subprocess
from pathlib import Path

import yaml


def command(*args):
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description="Ensure a remediation PR exists for human review")
    parser.add_argument("--config", type=Path, default=Path("ai-code-secure.yaml"))
    parser.add_argument("--context", type=Path, required=True)
    parser.add_argument("--vulnerability", type=Path, required=True)
    parser.add_argument("--remediation", type=Path, required=True)
    parser.add_argument("--branch", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--repo", required=True)
    args = parser.parse_args()

    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    context = json.loads(args.context.read_text(encoding="utf-8"))["metadata"]
    vulnerability = json.loads(args.vulnerability.read_text(encoding="utf-8"))
    if config["vcs"]["provider"] != "github":
        raise ValueError("GitHub PR creation requires vcs.provider: github")
    if not re.fullmatch(r"[0-9a-fA-F]{40,64}", args.commit):
        raise ValueError("The scanned commit must be a full Git SHA")
    if context["feature_branch"] != args.branch or context["commit_sha"].lower() != args.commit.lower():
        raise ValueError("Context does not match the triggering branch and commit")
    prefix = config["vcs"].get("remediation_branch_prefix", "ai-remediation/")
    if not prefix or args.branch in {"main", "master", config["project"]["base_branch"]} or args.branch.startswith(prefix):
        raise ValueError("PR target must be a feature branch")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repo):
        raise ValueError("Repository must be in owner/name format")
    command("git", "check-ref-format", "--branch", args.branch)

    required = vulnerability["remediation_required"]
    if not isinstance(required, bool) or not isinstance(vulnerability["findings"], list):
        raise ValueError("Vulnerability report must contain findings and a Boolean remediation_required")
    if not required:
        print("No remediation PR needed")
        return
    if not vulnerability["findings"]:
        raise ValueError("Remediation is required but the findings list is empty")

    remediation = json.loads(args.remediation.read_text(encoding="utf-8"))
    head = remediation["remediation_branch"]
    if not isinstance(head, str) or not head.startswith(prefix) or head == args.branch:
        raise ValueError("Remediation branch must use the configured isolated-branch prefix")
    expected_head = f"{prefix}{args.branch}-"
    short_commit = head[len(expected_head):] if head.startswith(expected_head) else ""
    if len(short_commit) < 7 or not args.commit.lower().startswith(short_commit.lower()):
        raise ValueError("Remediation branch must match the triggering feature branch and commit")
    if remediation.get("feature_branch", remediation.get("target_feature_branch")) != args.branch:
        raise ValueError("Remediation report does not target the triggering feature branch")
    if remediation.get("status") not in {"AWAITING_APPROVAL", "TESTS_FAILED"}:
        raise ValueError("Remediation report does not indicate fixes awaiting approval")
    command("git", "check-ref-format", "--branch", head)
    command("git", "ls-remote", "--exit-code", "--heads", "origin", f"refs/heads/{head}")
    command("git", "fetch", "--no-tags", "origin", f"refs/heads/{head}")
    command("git", "merge-base", "--is-ancestor", args.commit, "FETCH_HEAD")

    tests_passed = (
        (remediation.get("test_result") == "PASSED" or remediation.get("tests_passed") is True)
        and remediation.get("tests_passed") is not False
        and remediation.get("status") != "TESTS_FAILED"
        and remediation.get("test_result") != "FAILED"
    )
    query = ("gh", "pr", "list", "--repo", args.repo, "--head", head, "--base", args.branch, "--state", "open", "--json", "number,url,isDraft")
    pulls = json.loads(command(*query))
    if not pulls:
        title = f"AI Code Secure: remediate findings on {args.branch}"
        body = "Automated security fixes for human review. Do not merge without approval."
        create = ["gh", "pr", "create", "--repo", args.repo, "--head", head, "--base", args.branch, "--title", title, "--body", body]
        if not tests_passed:
            create.append("--draft")
        command(*create)
        pulls = json.loads(command(*query))
    if len(pulls) != 1 or not pulls[0].get("number") or not pulls[0].get("url"):
        raise ValueError("Expected exactly one open remediation PR with a number and URL")
    if not tests_passed and not pulls[0].get("isDraft"):
        raise ValueError("Remediation PR must be a draft when tests fail or are unverified")
    remediation["status"] = "AWAITING_APPROVAL"
    remediation["merge_request"] = {"iid": pulls[0]["number"], "url": pulls[0]["url"]}
    args.remediation.write_text(json.dumps(remediation, indent=2) + "\n", encoding="utf-8")
    print(f"Remediation PR awaiting human approval: {pulls[0]['url']}")


if __name__ == "__main__":
    main()