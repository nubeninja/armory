#!/usr/bin/env python3
"""
validate_artifacts.py - Static quality and security checks for generated implementation artifacts.

Maturity: PRODUCTION-READY static linter. It is a fast first gate, not a replacement for
terraform validate, tflint, checkov/trivy, kubeconform, hadolint, actionlint or zizmor, which
should run in the user's CI (see references/devsecops.md).

Usage:
    python validate_artifacts.py <file-or-directory> [...] [--format text|json] [--strict]

Covers: Terraform/OpenTofu (.tf), Kubernetes manifests (.yaml/.yml with apiVersion+kind),
Dockerfiles, GitHub Actions workflows, GitLab CI, Bicep (basic), shell scripts (basic),
plus a secret scan and a maturity-label check on every file.
Exit code: 1 if any ERROR (or any WARN with --strict), else 0.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None


@dataclass
class Finding:
    severity: str  # ERROR | WARN | INFO
    file: str
    line: int
    rule: str
    message: str


FINDINGS: list[Finding] = []


def add(sev, path, line, rule, msg):
    FINDINGS.append(Finding(sev, str(path), line, rule, msg))


def line_of(text: str, idx: int) -> int:
    return text.count("\n", 0, idx) + 1


# ------------------------------------------------------------------ generic
SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key id"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"ghp_[A-Za-z0-9]{36}"), "GitHub token"),
    (re.compile(r"glpat-[A-Za-z0-9_\-]{20}"), "GitLab token"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "Slack token"),
    (re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*[\"'](?!\s*\$\{|<|CHANGE|REPLACE|xxx|\*\*)[^\"'\s]{6,}[\"']"),
     "hard-coded credential"),
]
MATURITY = re.compile(r"\b(EXAMPLE|PROTOTYPE|PRODUCTION-READY)\b")


def check_generic(path: Path, text: str):
    for rx, what in SECRET_PATTERNS:
        for m in rx.finditer(text):
            add("ERROR", path, line_of(text, m.start()), "secret", f"possible {what} committed in plain text")
    if not MATURITY.search(text[:2000]):
        add("WARN", path, 1, "maturity-label",
            "no maturity label (EXAMPLE / PROTOTYPE / PRODUCTION-READY) in the file header")


# ------------------------------------------------------------------ Terraform
def check_terraform_dir(d: Path, files: list[Path]):
    texts = {f: f.read_text(encoding="utf-8", errors="replace") for f in files}
    alltext = "\n".join(texts.values())
    is_root = bool(re.search(r"^\s*(provider|backend)\s", alltext, re.M)) or "backend \"" in alltext
    if "required_version" not in alltext:
        add("WARN", d, 0, "tf-required-version", "no terraform { required_version } constraint in this module")
    if re.search(r'^\s*(resource|data)\s+"(aws|azurerm|google|kubernetes|helm)_', alltext, re.M) and \
            "required_providers" not in alltext:
        add("WARN", d, 0, "tf-required-providers", "providers used without a required_providers block (pin versions)")
    for f, t in texts.items():
        for m in re.finditer(r"required_providers\s*\{(.*?)\n\s*\}", t, re.S):
            block = m.group(1)
            for pm in re.finditer(r"(\w+)\s*=\s*\{([^}]*)\}", block):
                if "version" not in pm.group(2):
                    add("WARN", f, line_of(t, m.start()), "tf-provider-pin", f"provider '{pm.group(1)}' has no version constraint")
        for m in re.finditer(r'source\s*=\s*"(git::[^"]+|github\.com/[^"]+)"', t):
            if "ref=" not in m.group(1):
                add("ERROR", f, line_of(t, m.start()), "tf-module-pin", "git module source without ?ref= pin")
        for m in re.finditer(r'module\s+"[^"]+"\s*\{([^}]*)\}', t, re.S):
            body = m.group(1)
            src = re.search(r'source\s*=\s*"([^"]+)"', body)
            if src and not src.group(1).startswith((".", "/", "git::", "github.com")) and "version" not in body:
                add("WARN", f, line_of(t, m.start()), "tf-module-pin", f"registry module '{src.group(1)}' without version")
        for m in re.finditer(r'cidr_blocks\s*=\s*\[\s*"0\.0\.0\.0/0"\s*\]', t):
            window = t[max(0, m.start() - 400): m.end() + 50]
            if re.search(r"from_port\s*=\s*(22|3389)\b", window) or re.search(r"\bingress\b", window) and \
                    re.search(r"(22|3389)", window):
                add("ERROR", f, line_of(t, m.start()), "tf-open-admin", "SSH/RDP open to 0.0.0.0/0")
        for m in re.finditer(r'"Action"\s*:\s*"\*"|actions\s*=\s*\[\s*"\*"\s*\]', t):
            add("ERROR", f, line_of(t, m.start()), "tf-iam-wildcard", "IAM policy allows all actions ('*')")
        for m in re.finditer(r"\b(encrypted|storage_encrypted|enable_key_rotation)\s*=\s*false", t):
            add("ERROR", f, line_of(t, m.start()), "tf-encryption", f"{m.group(1)} = false")
        for m in re.finditer(r"\bpublicly_accessible\s*=\s*true", t):
            add("ERROR", f, line_of(t, m.start()), "tf-public-db", "database publicly_accessible = true")
        for m in re.finditer(r'acl\s*=\s*"public-read(-write)?"', t):
            add("ERROR", f, line_of(t, m.start()), "tf-public-bucket", "public bucket ACL")
        for m in re.finditer(r'variable\s+"([^"]+)"\s*\{(.*?)\n\}', t, re.S):
            body = m.group(2)
            if "description" not in body:
                add("INFO", f, line_of(t, m.start()), "tf-var-doc", f"variable '{m.group(1)}' has no description")
            if "type" not in body:
                add("WARN", f, line_of(t, m.start()), "tf-var-type", f"variable '{m.group(1)}' has no type")
            if re.search(r"(password|secret|token)", m.group(1), re.I) and "sensitive" not in body:
                add("WARN", f, line_of(t, m.start()), "tf-sensitive", f"variable '{m.group(1)}' should be sensitive = true")
    if is_root and not re.search(r'backend\s+"\w+"', alltext) and "cloud {" not in alltext:
        add("WARN", d, 0, "tf-remote-state", "root module without a remote backend (state locking/encryption)")
    if re.search(r'provider\s+"aws"', alltext) and "default_tags" not in alltext and \
            not re.search(r"\btags\s*=", alltext):
        add("WARN", d, 0, "tf-tags", "AWS provider without default_tags and no resource tags")


# ------------------------------------------------------------------ Kubernetes
WORKLOADS = {"Deployment", "StatefulSet", "DaemonSet", "Job", "CronJob", "Pod", "ReplicaSet"}


def pod_spec(doc):
    kind = doc.get("kind")
    spec = doc.get("spec") or {}
    if kind == "Pod":
        return spec
    if kind == "CronJob":
        return (((spec.get("jobTemplate") or {}).get("spec") or {}).get("template") or {}).get("spec") or {}
    return ((spec.get("template") or {}).get("spec")) or {}


def check_k8s(path: Path, docs: list, text: str):
    kinds = {d.get("kind") for d in docs if isinstance(d, dict)}
    for d in docs:
        if not isinstance(d, dict) or d.get("kind") not in WORKLOADS:
            continue
        name = f"{d.get('kind')}/{(d.get('metadata') or {}).get('name', '?')}"
        ps = pod_spec(d)
        labels = ((d.get("metadata") or {}).get("labels")) or {}
        if not any(k.startswith("app.kubernetes.io/") for k in labels):
            add("INFO", path, 0, "k8s-labels", f"{name}: no app.kubernetes.io/* recommended labels")
        if ps.get("hostNetwork") or ps.get("hostPID") or ps.get("hostIPC"):
            add("ERROR", path, 0, "k8s-host-ns", f"{name}: uses host namespaces")
        psc = ps.get("securityContext") or {}
        if d.get("kind") in ("Deployment", "StatefulSet") and ((d.get("spec") or {}).get("replicas", 1) or 1) < 2:
            add("WARN", path, 0, "k8s-replicas", f"{name}: fewer than 2 replicas (no HA)")
        for c in (ps.get("containers") or []) + (ps.get("initContainers") or []):
            cn = f"{name} container '{c.get('name')}'"
            img = str(c.get("image", ""))
            if not img:
                add("ERROR", path, 0, "k8s-image", f"{cn}: no image")
            elif "@sha256:" not in img and (img.endswith(":latest") or ":" not in img.split("/")[-1]):
                add("ERROR", path, 0, "k8s-image-tag", f"{cn}: image '{img}' not pinned (no tag or :latest)")
            res = c.get("resources") or {}
            if not (res.get("requests") or {}):
                add("WARN", path, 0, "k8s-requests", f"{cn}: no resource requests")
            if not ((res.get("limits") or {}).get("memory")):
                add("WARN", path, 0, "k8s-mem-limit", f"{cn}: no memory limit")
            if d.get("kind") in ("Deployment", "StatefulSet", "DaemonSet") and c in (ps.get("containers") or []):
                if not c.get("readinessProbe"):
                    add("WARN", path, 0, "k8s-readiness", f"{cn}: no readinessProbe")
                if not c.get("livenessProbe"):
                    add("INFO", path, 0, "k8s-liveness", f"{cn}: no livenessProbe")
            sc = c.get("securityContext") or {}
            if sc.get("privileged"):
                add("ERROR", path, 0, "k8s-privileged", f"{cn}: privileged container")
            if sc.get("allowPrivilegeEscalation") is not False:
                add("WARN", path, 0, "k8s-priv-esc", f"{cn}: allowPrivilegeEscalation not set to false")
            if not (sc.get("runAsNonRoot") or psc.get("runAsNonRoot")):
                add("WARN", path, 0, "k8s-nonroot", f"{cn}: runAsNonRoot not set")
            if not sc.get("readOnlyRootFilesystem"):
                add("INFO", path, 0, "k8s-rofs", f"{cn}: readOnlyRootFilesystem not set")
            caps = ((sc.get("capabilities") or {}).get("drop")) or []
            if "ALL" not in [str(x).upper() for x in caps]:
                add("WARN", path, 0, "k8s-caps", f"{cn}: capabilities not dropped (drop: [ALL])")
            for env in c.get("env") or []:
                if re.search(r"(PASSWORD|SECRET|TOKEN|KEY)", str(env.get("name", "")), re.I) and "value" in env:
                    add("ERROR", path, 0, "k8s-secret-env", f"{cn}: secret-like env '{env.get('name')}' set as plain value")
        if not (ps.get("securityContext") or {}).get("seccompProfile") and \
                not any((c.get("securityContext") or {}).get("seccompProfile") for c in ps.get("containers") or []):
            add("INFO", path, 0, "k8s-seccomp", f"{name}: no seccompProfile (RuntimeDefault recommended)")
    if kinds & {"Deployment", "StatefulSet"} and "PodDisruptionBudget" not in kinds:
        add("INFO", path, 0, "k8s-pdb", "no PodDisruptionBudget in this file (add for replicated workloads)")
    if kinds & {"Deployment", "StatefulSet", "DaemonSet"} and "NetworkPolicy" not in kinds:
        add("INFO", path, 0, "k8s-netpol", "no NetworkPolicy in this file (ensure default-deny exists for the namespace)")


# ------------------------------------------------------------------ Dockerfile
def check_dockerfile(path: Path, text: str):
    froms = list(re.finditer(r"^\s*FROM\s+(\S+)", text, re.M | re.I))
    stages = {m.group(1).lower() for m in re.finditer(r"^\s*FROM\s+\S+\s+AS\s+(\S+)", text, re.M | re.I)}
    for m in froms:
        img = m.group(1)
        if img.lower() in stages or img.lower() == "scratch" or img.startswith("${"):
            continue
        if "@sha256:" not in img and (":" not in img.split("/")[-1] or img.endswith(":latest")):
            add("ERROR", path, line_of(text, m.start()), "docker-pin", f"base image '{img}' not pinned")
    if not re.search(r"^\s*USER\s+(?!root\b|0\b)\S+", text, re.M | re.I):
        add("WARN", path, 0, "docker-user", "no non-root USER instruction")
    for m in re.finditer(r"^\s*ADD\s+https?://", text, re.M | re.I):
        add("WARN", path, line_of(text, m.start()), "docker-add-url", "ADD from URL; use curl with checksum verification")
    for m in re.finditer(r"^\s*(ENV|ARG)\s+\w*(PASSWORD|SECRET|TOKEN)\w*", text, re.M | re.I):
        add("ERROR", path, line_of(text, m.start()), "docker-secret", "secret passed via ENV/ARG (use build secrets)")
    if re.search(r"apt-get install(?!.*--no-install-recommends)", text):
        add("INFO", path, 0, "docker-apt", "apt-get install without --no-install-recommends")


# ------------------------------------------------------------------ CI pipelines
SHA = re.compile(r"@[0-9a-f]{40}\b")


def check_github_actions(path: Path, text: str, doc: dict):
    if "permissions" not in doc:
        add("WARN", path, 0, "gha-permissions", "no top-level permissions block (default token may be over-privileged)")
    for m in re.finditer(r"^\s*-?\s*uses:\s*([^\s#]+)", text, re.M):
        ref = m.group(1)
        if ref.startswith("./") or ref.startswith("docker://"):
            continue
        if not SHA.search(ref):
            sev = "ERROR" if re.search(r"@(main|master|HEAD)$", ref) or "@" not in ref else "WARN"
            add(sev, path, line_of(text, m.start()), "gha-pin", f"action '{ref}' not pinned to a full commit SHA")
    on = doc.get("on", doc.get(True, {}))
    if (isinstance(on, dict) and "pull_request_target" in on) or on == "pull_request_target":
        if re.search(r"ref:\s*\$\{\{\s*github\.event\.pull_request\.head", text):
            add("ERROR", path, 0, "gha-prt", "pull_request_target checks out untrusted PR code")
    for m in re.finditer(r"AWS_SECRET_ACCESS_KEY|ARM_CLIENT_SECRET|GOOGLE_CREDENTIALS", text):
        add("WARN", path, line_of(text, m.start()), "gha-static-creds", "static cloud credentials; prefer OIDC federation")
    for m in re.finditer(r"\$\{\{\s*github\.event\.(issue|pull_request|comment|head_commit)[^}]*\}\}", text):
        ctx = text[max(0, m.start() - 200): m.start()]
        if "run:" in ctx.split("\n- ")[-1]:
            add("WARN", path, line_of(text, m.start()), "gha-injection", "untrusted event data interpolated in run: (template injection)")


def check_gitlab(path: Path, text: str):
    for m in re.finditer(r"^\s*image:\s*(?:name:\s*)?[\"']?([^\s\"']+)", text, re.M):
        img = m.group(1)
        if "$" in img:
            continue
        if "@sha256:" not in img and (":" not in img.split("/")[-1] or img.endswith(":latest")):
            add("WARN", path, line_of(text, m.start()), "gitlab-image-pin", f"image '{img}' not pinned")
    for m in re.finditer(r"^\s*-\s*project:\s*\S+", text, re.M):
        window = text[m.start(): m.start() + 200]
        if "ref:" not in window:
            add("WARN", path, line_of(text, m.start()), "gitlab-include-pin", "include project without ref")
    if "id_tokens" not in text and re.search(r"(aws|azure|gcloud|terraform)", text, re.I):
        add("INFO", path, 0, "gitlab-oidc", "cloud access without id_tokens (consider OIDC federation)")


def check_bicep(path: Path, text: str):
    for m in re.finditer(r"param\s+(\w*(?:password|secret|key)\w*)\s+string", text, re.I):
        window = text[max(0, m.start() - 80): m.start()]
        if "@secure()" not in window:
            add("ERROR", path, line_of(text, m.start()), "bicep-secure", f"param '{m.group(1)}' should use @secure()")
    for m in re.finditer(r"publicNetworkAccess:\s*'Enabled'", text):
        add("WARN", path, line_of(text, m.start()), "bicep-public", "publicNetworkAccess Enabled")
    for m in re.finditer(r"minimumTlsVersion:\s*'TLS1_[01]'", text):
        add("ERROR", path, line_of(text, m.start()), "bicep-tls", "minimum TLS below 1.2")


def check_shell(path: Path, text: str):
    if not re.search(r"set\s+-[a-z]*e[a-z]*u|set -euo pipefail|set -o errexit", text):
        add("WARN", path, 1, "sh-strict", "no 'set -euo pipefail'")
    for m in re.finditer(r"curl[^\n|]*\|\s*(sudo\s+)?(ba)?sh", text):
        add("WARN", path, line_of(text, m.start()), "sh-curl-pipe", "curl piped to shell")


# ------------------------------------------------------------------ dispatcher
SKIP_DIRS = {".git", ".terraform", "node_modules", "__pycache__", ".venv"}


def scan(paths: list[str]):
    tf_dirs: dict[Path, list[Path]] = {}
    files: list[Path] = []
    for p in map(Path, paths):
        if p.is_file():
            files.append(p)
        else:
            files.extend(f for f in p.rglob("*") if f.is_file() and not (set(f.parts) & SKIP_DIRS))
    for f in sorted(files):
        name, suf = f.name, f.suffix.lower()
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        handled = True
        if suf == ".tf":
            tf_dirs.setdefault(f.parent, []).append(f)
        elif name == "Dockerfile" or name.endswith(".Dockerfile") or name.startswith("Dockerfile."):
            check_dockerfile(f, text)
        elif name in (".gitlab-ci.yml",) or name.endswith(".gitlab-ci.yml"):
            check_gitlab(f, text)
        elif suf == ".bicep":
            check_bicep(f, text)
        elif suf == ".sh":
            check_shell(f, text)
        elif suf in (".yaml", ".yml"):
            if yaml is None:
                add("INFO", f, 0, "yaml", "PyYAML not installed; YAML checks skipped")
                continue
            if "{{" in text and ("templates" in f.parts):
                handled = False  # Helm templates are not plain YAML; lint with helm lint
            else:
                try:
                    docs = [d for d in yaml.safe_load_all(text) if d is not None]
                except yaml.YAMLError as exc:
                    add("ERROR", f, 0, "yaml-parse", f"invalid YAML: {str(exc).splitlines()[0]}")
                    continue
                first = docs[0] if docs and isinstance(docs[0], dict) else {}
                if ".github" in f.parts and "workflows" in f.parts or ("jobs" in first and ("on" in first or True in first)):
                    check_github_actions(f, text, first)
                elif any(isinstance(d, dict) and "apiVersion" in d and "kind" in d for d in docs):
                    check_k8s(f, docs, text)
                else:
                    handled = False
        else:
            handled = False
        if handled or suf == ".tf":
            check_generic(f, text)
    for d, fs in tf_dirs.items():
        check_terraform_dir(d, fs)
    return len(files)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--min-severity", choices=("INFO", "WARN", "ERROR"), default="INFO")
    a = ap.parse_args(argv)
    n = scan(a.paths)
    order = {"INFO": 0, "WARN": 1, "ERROR": 2}
    shown = [f for f in FINDINGS if order[f.severity] >= order[a.min_severity]]
    shown.sort(key=lambda f: (-order[f.severity], f.file, f.line))
    if a.format == "json":
        print(json.dumps([asdict(f) for f in shown], indent=2))
    else:
        for f in shown:
            loc = f"{f.file}:{f.line}" if f.line else f.file
            print(f"{f.severity:5} {loc}  [{f.rule}] {f.message}")
        counts = {s: sum(1 for f in FINDINGS if f.severity == s) for s in order}
        print(f"Scanned {n} file(s): {counts['ERROR']} error(s), {counts['WARN']} warning(s), {counts['INFO']} info")
    errors = any(f.severity == "ERROR" for f in FINDINGS)
    warns = any(f.severity == "WARN" for f in FINDINGS)
    return 1 if errors or (a.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
