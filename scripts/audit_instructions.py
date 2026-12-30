#!/usr/bin/env python3
"""
Auditor determinístico (stdlib-only) para System Instructions e arquivos de regras de projeto
(AGENTS.md, CLAUDE.md, GEMINI.md, Antigravity, Cursor, Copilot, Windsurf/Devin, Kiro e afins).

Verifica:
  - Escopo estrito (bloqueia arquivos de exclusão/ignore fora do escopo)
  - Ausência de symlink, caracteres Unicode ocultos/bidi e possíveis segredos expostos
  - Placeholders de template não preenchidos ([papel do agente], [TBD], etc.)
  - Limites físicos e frontmatter YAML específicos por plataforma
  - Tom agressivo excessivo, excesso de ALL CAPS e excesso de regras iniciadas por negação

Códigos de saída:
  0 = PASS (0 erros)
  1 = CORRIGIR (1+ erros)
  2 = argumentos ou arquivos inválidos
"""

import argparse
import json
import re
import sys
from pathlib import Path

IGNORE_FILENAMES = {
    ".aiexclude",
    ".aiignore",
    ".noai",
    ".geminiignore",
    ".cursorignore",
    ".codeiumignore",
}

HIDDEN_UNICODE_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]")
SECRET_PATTERNS = [
    ("OpenAI/Stripe key", re.compile(r"\b(?:sk|pk)_(?:live|test|proj)_[A-Za-z0-9_-]{16,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("AWS key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]
PLACEHOLDER_RE = re.compile(
    r"\[(?:papel do agente|TBD|TODO|INSERIR[^\]]*|PREENCHER[^\]]*|SEU[^\]]*|NOME DO[^\]]*)\]",
    re.IGNORECASE,
)
AGGRESSIVE_RE = re.compile(r"\b(?:CRITICAL:\s*You\s+MUST|YOU\s+MUST\s+ALWAYS|STRICTLY\s+FORBIDDEN)\b")
ALL_CAPS_RE = re.compile(r"\b[A-ZÁÀÂÃÉÈÊÍÏÓÔÕÖÚÇÑ]{5,}\b")
CAPS_ALLOWLIST = {
    "AGENTS", "README", "HTTPS", "CLAUDE", "GEMINI", "OPENAI", "OWASP",
    "CODEOWNERS", "MEMORY", "REVIEW", "CONVENTIONS", "SKILL", "GITHUB",
}
NEGATIVE_RULE_RE = re.compile(
    r"^\s*[-*+]\s+(?:\*\*)?(?:nunca|não|nao|jamais|proibido|evite|never|do\s+not|don't|avoid)\b",
    re.IGNORECASE,
)


def detect_platform(path: Path, explicit: str) -> str:
    if explicit and explicit != "auto":
        return explicit
    posix = path.as_posix().lower()
    name = path.name.lower()
    if name in {"agents.md", "agents.override.md", "agents.local.md"}:
        return "agents"
    if name in {"claude.md", "claude.local.md"} or "/.claude/rules/" in posix:
        return "claude"
    if "/.agents/rules/" in posix or "/.gemini/config/rules/" in posix:
        return "antigravity"
    if name == "gemini.md" or posix.endswith("/.gemini/styleguide.md"):
        return "gemini"
    if "/.cursor/rules/" in posix or name.endswith(".mdc"):
        return "cursor"
    if name in {"copilot-instructions.md", "review.md"} or name.endswith(".instructions.md"):
        return "copilot"
    if "/.windsurf/rules/" in posix or name == "global_rules.md":
        return "windsurf"
    if "/.devin/rules/" in posix:
        return "devin"
    if "/.kiro/steering/" in posix:
        return "kiro"
    return "generic"


def parse_frontmatter(lines: list[str]) -> tuple[bool, bool, dict[str, str]]:
    """Retorna (tem_frontmatter, fechado_corretamente, campos_simples)."""
    if not lines or lines[0].strip() != "---":
        return False, True, {}
    fields: dict[str, str] = {}
    for idx in range(1, len(lines)):
        stripped = lines[idx].strip()
        if stripped == "---":
            return True, True, fields
        if ":" in lines[idx] and not lines[idx].startswith((" ", "\t", "-")):
            key, _, val = lines[idx].partition(":")
            fields[key.strip()] = val.strip().strip('"').strip("'")
    return True, False, fields


def audit_platform_rules(
    path: Path,
    platform: str,
    size_bytes: int,
    text: str,
    lines: list[str],
    errors: list[str],
    warnings: list[str],
) -> None:
    char_count = len(text)
    posix = path.as_posix().lower()
    name = path.name.lower()
    has_fm, fm_closed, fm = parse_frontmatter(lines)

    if has_fm and not fm_closed:
        errors.append(f"{path.name}: frontmatter YAML aberto com '---' sem fechamento '---'.")
        return

    if platform == "agents":
        if size_bytes > 32768:
            errors.append(f"{path.name}: {size_bytes} bytes excede teto de 32 KiB (Codex) e 30 KB (AI Studio).")
        elif size_bytes > 30000:
            warnings.append(f"{path.name}: {size_bytes} bytes próximo/acima de 30 KB (limite recomendado AI Studio).")
        if len(lines) > 150:
            warnings.append(f"{path.name}: {len(lines)} linhas (> 150; ideal manter em ~100 linhas).")

    elif platform == "claude":
        if size_bytes > 4 * 1024 * 1024:
            errors.append(f"{path.name}: {size_bytes} bytes excede 4 MiB (ignorado pelo Claude Code).")
        if char_count > 40000:
            warnings.append(f"{path.name}: {char_count} caracteres (>= 40.000 dispara aviso em contexto 200K).")
        if name in {"claude.md", "claude.local.md"} and len(lines) > 200:
            warnings.append(f"{path.name}: {len(lines)} linhas (> 200 recomendadas pela Anthropic).")
        if "/.claude/rules/" in posix and has_fm:
            extra_keys = [k for k in fm if k != "paths"]
            if extra_keys:
                warnings.append(f"{path.name}: Claude Code lê apenas 'paths' em .claude/rules (chaves ignoradas: {', '.join(extra_keys)}).")

    elif platform == "gemini":
        if len(lines) > 150:
            warnings.append(f"{path.name}: {len(lines)} linhas (> 150; ideal manter em ~100 linhas).")

    elif platform == "antigravity":
        if size_bytes > 24576:
            errors.append(f"{path.name}: {size_bytes} bytes excede teto de 24 KB do Antigravity CLI.")
        if not has_fm:
            errors.append(f"{path.name}: Antigravity exige frontmatter YAML com 'trigger' (sem frontmatter a regra é descartada).")
        else:
            trig = fm.get("trigger", "")
            valid_triggers = {"always_on", "model_decision", "glob", "manual"}
            if trig not in valid_triggers:
                errors.append(f"{path.name}: 'trigger' inválido ou ausente ('{trig}'); use snake_case: always_on, model_decision, glob ou manual.")
            if trig == "model_decision" and "description" not in fm:
                errors.append(f"{path.name}: trigger 'model_decision' exige campo 'description'.")
            if trig == "glob" and "globs" not in fm:
                errors.append(f"{path.name}: trigger 'glob' exige campo 'globs'.")

    elif platform == "cursor":
        if "/.cursor/rules/" in posix and name.endswith(".md"):
            warnings.append(f"{path.name}: use extensão '.mdc' em .cursor/rules/ (Agents Window ignora '.md').")
        if len(lines) > 500:
            warnings.append(f"{path.name}: {len(lines)} linhas (> 500 recomendadas pelo Cursor).")
        if has_fm:
            extra = [k for k in fm if k not in {"description", "globs", "alwaysApply"}]
            if extra:
                warnings.append(f"{path.name}: chaves fora do padrão .mdc ({', '.join(extra)}).")

    elif platform == "copilot":
        if name.endswith(".instructions.md"):
            if not has_fm or "applyTo" not in fm:
                errors.append(f"{path.name}: arquivo '.instructions.md' exige frontmatter YAML com 'applyTo'.")
            if has_fm and "excludeAgent" in fm and fm["excludeAgent"] not in {"code-review", "cloud-agent"}:
                errors.append(f"{path.name}: 'excludeAgent' inválido ('{fm['excludeAgent']}'); use 'code-review' ou 'cloud-agent'.")
        if name == "review.md" and len(lines) > 1000:
            warnings.append(f"{path.name}: {len(lines)} linhas (> 1.000 recomendadas para revisão de PR).")

    elif platform in {"windsurf", "devin"}:
        if name == "global_rules.md" and char_count > 6000:
            errors.append(f"{path.name}: {char_count} caracteres excede teto de 6.000 chars em global_rules.md.")
        elif platform == "windsurf" and char_count > 12000:
            errors.append(f"{path.name}: {char_count} caracteres excede teto de 12.000 chars por regra no Windsurf.")
        if has_fm and "trigger" in fm and fm["trigger"] not in {"always_on", "model_decision", "glob", "manual"}:
            errors.append(f"{path.name}: 'trigger' inválido ('{fm['trigger']}'); use always_on, model_decision, glob ou manual.")

    elif platform == "kiro":
        if char_count > 40000:
            warnings.append(f"{path.name}: {char_count} caracteres (>= 40.000 dispara aviso no Kiro).")
        if has_fm:
            inc = fm.get("inclusion", "")
            if inc and inc not in {"always", "fileMatch", "manual", "auto"}:
                errors.append(f"{path.name}: 'inclusion' inválido ('{inc}'); use always, fileMatch, manual ou auto.")
            if inc == "fileMatch" and "fileMatchPattern" not in fm:
                errors.append(f"{path.name}: inclusion 'fileMatch' exige 'fileMatchPattern'.")
            if inc == "auto" and ("name" not in fm or "description" not in fm):
                errors.append(f"{path.name}: inclusion 'auto' exige 'name' e 'description'.")


def audit_file(path: Path, kind: str, platform_override: str = "auto") -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    if path.name.lower() in IGNORE_FILENAMES:
        errors.append(f"{path.name}: arquivo de exclusão/ignore fora do escopo desta skill; audite apenas arquivos de instrução.")

    if path.is_symlink():
        errors.append(f"{path.name}: symlink proibido; use arquivo físico único.")

    if kind == "agents" and path.name != "AGENTS.md":
        errors.append(f"{path.name}: nome deve ser exatamente 'AGENTS.md' (ou use --file para outras plataformas).")

    raw = path.read_bytes()
    size_bytes = len(raw)
    text = raw.decode("utf-8", errors="replace")
    lines = text.splitlines()

    platform = "system" if kind == "system" else ("agents" if kind == "agents" else detect_platform(path, platform_override))
    audit_platform_rules(path, platform, size_bytes, text, lines, errors, warnings)

    hidden = HIDDEN_UNICODE_RE.findall(text)
    if hidden:
        errors.append(f"{path.name}: detectados {len(hidden)} caracteres Unicode ocultos/bidi (risco de injeção).")

    for label, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(f"{path.name}: possível segredo detectado ({label} [REDACTED]).")

    placeholders = PLACEHOLDER_RE.findall(text)
    if placeholders:
        errors.append(f"{path.name}: placeholders de template não preenchidos detectados ({', '.join(placeholders[:3])}).")

    if AGGRESSIVE_RE.search(text):
        warnings.append(f"{path.name}: tom agressivo excessivo ('CRITICAL: You MUST'); prefira regras diretas.")

    caps = [w for w in ALL_CAPS_RE.findall(text) if w not in CAPS_ALLOWLIST]
    if len(caps) >= 6:
        warnings.append(f"{path.name}: {len(caps)} palavras em ALL CAPS ({', '.join(caps[:5])}); prefira caixa mista.")

    neg_lines = [idx + 1 for idx, line in enumerate(lines) if NEGATIVE_RULE_RE.search(line)]
    if len(neg_lines) >= 3:
        warnings.append(
            f"{path.name}: {len(neg_lines)} regras iniciadas por negação (linhas {neg_lines[:5]}); reescreva em prompts positivos indicando o comportamento desejado."
        )

    return {
        "file": str(path),
        "kind": kind,
        "platform": platform,
        "bytes": size_bytes,
        "chars": len(text),
        "lines": len(lines),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audita System Instructions e arquivos de regras de projeto.")
    parser.add_argument("--system", help="Caminho para arquivo de System Instructions.")
    parser.add_argument("--agents", help="Caminho para arquivo AGENTS.md.")
    parser.add_argument(
        "--file",
        action="append",
        default=[],
        help="Caminho de qualquer arquivo de instrução (CLAUDE.md, GEMINI.md, .mdc, .instructions.md, etc.). Pode repetir.",
    )
    parser.add_argument(
        "--platform",
        default="auto",
        choices=["auto", "agents", "claude", "gemini", "antigravity", "cursor", "copilot", "windsurf", "devin", "kiro", "generic"],
        help="Força plataforma para --file (padrão: auto).",
    )
    parser.add_argument("--json", action="store_true", help="Emite saída JSON (padrão).")
    args = parser.parse_args()

    targets: list[tuple[str, str]] = []
    if args.system:
        targets.append(("system", args.system))
    if args.agents:
        targets.append(("agents", args.agents))
    for fpath in args.file:
        targets.append(("file", fpath))

    if not targets:
        parser.error("Informe --system, --agents e/ou --file.")

    results = []
    all_errors = []
    for kind, arg_val in targets:
        p = Path(arg_val)
        if not p.exists():
            print(json.dumps({"error": f"Arquivo não encontrado: {arg_val}"}, ensure_ascii=False), file=sys.stderr)
            return 2
        res = audit_file(p, kind, args.platform)
        results.append(res)
        all_errors.extend(res["errors"])

    report = {
        "status": "PASS" if not all_errors else "CORRIGIR",
        "passed": len(all_errors) == 0,
        "results": results,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if not all_errors else 1


if __name__ == "__main__":
    sys.exit(main())
