#!/usr/bin/env python3
"""
Deterministic Security Scanner Gate for Agent Skills before GitHub publishing.
Detects leaked secrets/tokens, TLS verification bypasses, and destructive commands.
Exits with 1 if any high-risk pattern is found.
"""
import argparse
import os
import re
import sys

SECRET_PATTERNS = [
    ("GitHub Token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{20,}\b")),
    ("OpenAI / Anthropic Key", re.compile(r"\b(sk-[A-Za-z0-9\-_]{20,})\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z\-_]{30,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key Block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Hardcoded Password/Secret", re.compile(r"(?i)(api_key|secret_key|password|access_token)\s*=\s*['\"][A-Za-z0-9_\-]{12,}['\"]")),
]

DANGEROUS_PATTERNS = [
    ("TLS Bypass (sslVerify=false)", re.compile(r"(?i)sslVerify\s*=\s*false")),
    ("TLS Bypass (verify=False)", re.compile(r"verify\s*=\s*False")),
    ("TLS Bypass (NODE_TLS_REJECT_UNAUTHORIZED=0)", re.compile(r"NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0")),
    ("Destructive Root Delete", re.compile(r"rm\s+-rf\s+[/~]")),
]

TEXT_EXTS = {".md", ".py", ".ps1", ".sh", ".json", ".yaml", ".yml", ".txt", ".js", ".ts", ".env"}


def scan_directory(target_dir: str) -> list[str]:
    findings: list[str] = []
    if not os.path.isdir(target_dir):
        return [f"Target directory not found: {target_dir}"]

    for root, dirs, files in os.walk(target_dir):
        if ".git" in dirs:
            dirs.remove(".git")
        if "node_modules" in dirs:
            dirs.remove("node_modules")

        for fn in files:
            fpath = os.path.join(root, fn)
            rel = os.path.relpath(fpath, target_dir)
            if fn == ".env" or fn.endswith(".pem") or fn.endswith(".key"):
                findings.append(f"[HIGH] Sensitive file type should not be committed: {rel}")
                continue

            _, ext = os.path.splitext(fn)
            if ext.lower() not in TEXT_EXTS:
                continue

            # Skip self-definition of regex patterns in security_scan.py
            if os.path.basename(fpath) == "security_scan.py":
                continue

            try:
                is_doc = ext.lower() in {".md", ".txt"}
                active_patterns = SECRET_PATTERNS if is_doc else (SECRET_PATTERNS + DANGEROUS_PATTERNS)
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                    for lineno, line in enumerate(f, 1):
                        for label, pat in active_patterns:
                            if pat.search(line):
                                findings.append(f"[CRITICAL] {label} in {rel}:{lineno}")
            except OSError as exc:
                findings.append(f"[WARN] Could not read {rel}: {exc}")

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Security scan gate for Skill publishing")
    parser.add_argument("target_dir", help="Path to the skill directory to scan")
    args = parser.parse_args()

    findings = scan_directory(args.target_dir)
    if findings:
        print(f"SECURITY SCAN FAILED for {args.target_dir}:")
        for item in findings:
            print(f"  - {item}")
        return 1

    print(f"SECURITY SCAN PASSED: No secrets or dangerous patterns in {args.target_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
