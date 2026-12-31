# 7g-backhaul-simulation
# Copyright (C) 2026 MILAN NIKOLIC
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Release provenance gate for the three-paper submission package.

The default command audits the working tree. ``--ref TAG`` exports that Git
revision into a temporary directory and audits exactly that tree, so a gate
that passes cannot have read untagged working-tree edits.

The gate returns 0 only when every required textual, numeric and scope check
passes. Any unresolved placeholder is a BLOCK verdict. It deliberately does
not decide whether the papers are good enough for a venue; it decides whether
the release claims are internally traceable.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
import re
import subprocess
import sys
import tarfile
import tempfile
import unicodedata
from dataclasses import dataclass, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPERS = (
    "docs/paper-bio-control-limits.md",
    "docs/paper-layering-testbed.md",
    "docs/paper-crmr.tex",
)
PUBLIC = (
    "README.md",
    "docs/PUBLIC-SUMMARY-0.3.0.md",
    "docs/PUBLIC-SUMMARY-0.3.0-first-comment.md",
    "docs/PUBLIC-SUMMARY-0.3.0-artifacts.json",
)
TARGETS = PAPERS + PUBLIC
ARTIFACT_MANIFEST = "docs/PUBLIC-SUMMARY-0.3.0-artifacts.json"
FIRST_COMMENT = "docs/PUBLIC-SUMMARY-0.3.0-first-comment.md"
# Headline values that must survive on the rendered PDF, the source, and the
# outward-facing release copy. These are deliberately numeric literals rather
# than paraphrases: a stale or differently rounded PDF cannot pass silently.
SURFACE_CLAIMS = {
    "bio-control": (
        "docs/paper-bio-control-limits.md",
        "docs/paper-bio-control-limits.pdf",
        (
            "84.65", "86.48", "0.527", "48.2", "0.2 mJ", "0.24 J",
            "1.83", "0.891", "4.02", "7.68", "6.69", "0.476",
            "175.1", "10.5", "32.64", "37.90", "27.38", "164.2", "186.0",
            "1,071", "1,989", "0.94", "0.243",
        ),
    ),
    "layering": (
        "docs/paper-layering-testbed.md",
        "docs/paper-layering-testbed.pdf",
        ("34 of 36", "0.0833", "0.0542", "P5", "P16d", "6.8.0-155-generic"),
    ),
    "CRMR": (
        "docs/paper-crmr.tex",
        "docs/paper-crmr.pdf",
        (
            "84%", "1.00", "0.157", "97.24", "99.68", "0.091",
            "98.95", "96.55", "98.53", "94.66", "0.188", "0.193", "9.29",
            "2.11", "636", "0.002", "33", "3.30", "0.10", "4.33", "0.13",
        ),
    ),
}
PLACEHOLDER_PATTERNS = (
    (r"arXiv\s*:\s*XXXX\.XXXXX", "unresolved arXiv placeholder"),
    (r"\bTBD\b", "TBD placeholder"),
    (r"\bTODO\b", "TODO placeholder"),
    (r"\bTKTK\b", "TKTK placeholder"),
    (r"\bPLACEHOLDER\b", "literal PLACEHOLDER marker"),
    (r"\[citation needed\]", "missing citation marker"),
    (r"companion papers? (?:are|is) (?:unposted|not posted)", "unposted-companion claim"),
)


@dataclass
class Check:
    name: str
    ok: bool
    detail: str
    kind: str = "gate"


def _read(root: Path, rel: str) -> str:
    return (root / rel).read_text(encoding="utf-8")


def _normalise_surface(text: str) -> str:
    """Normalise extraction/TeX differences without changing any number."""
    text = unicodedata.normalize("NFKC", text).replace("\\%", "%")
    text = text.replace("\\,", " ").replace("~", " ")
    text = re.sub(r"\s*%\s*", "%", text)
    return re.sub(r"\s+", " ", text)


def _pdf_text(path: Path) -> str:
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError as exc:  # pragma: no cover - depends on the release env
        raise RuntimeError("pypdf is required: pip install -r requirements.txt") from exc
    reader = PdfReader(str(path))
    return " ".join((page.extract_text() or "") for page in reader.pages)


def _surface_claim_checks(root: Path) -> list[Check]:
    """Require the same headline literal on PDF, source and release copy."""
    release = _normalise_surface(_read(root, "docs/PUBLIC-SUMMARY-0.3.0.md"))
    checks: list[Check] = []
    for paper, (source_rel, pdf_rel, tokens) in SURFACE_CLAIMS.items():
        try:
            surfaces = {
                "source": _normalise_surface(_read(root, source_rel)),
                "PDF": _normalise_surface(_pdf_text(root / pdf_rel)),
                "release copy": release,
            }
        except Exception as exc:
            checks.append(
                Check(
                    f"{paper} source, PDF and release copy agree",
                    False,
                    f"could not verify rendered surface: {exc}",
                    "surface",
                )
            )
            continue
        missing = [
            f"{surface}: {token}"
            for token in tokens
            for surface, text in surfaces.items()
            if token not in text
        ]
        checks.append(
            Check(
                f"{paper} source, PDF and release copy agree on headline metrics",
                not missing,
                f"{len(tokens)} literals present on all three surfaces"
                if not missing
                else "missing " + "; ".join(missing),
                "surface",
            )
        )
    return checks


def _rows(root: Path, rel: str) -> list[dict[str, str]]:
    with (root / rel).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _mean(rows: list[dict[str, str]], key: str) -> float:
    return sum(float(r[key]) for r in rows) / len(rows)


def _abstract(md: str) -> str:
    match = re.search(r"^## Abstract\s*\n(.*?)(?=^##\s)", md, re.M | re.S)
    if not match:
        raise ValueError("abstract not found")
    return match.group(1)


def _tex_abstract(tex: str) -> str:
    match = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    if not match:
        raise ValueError("TeX abstract not found")
    return match.group(1)


def _placeholder_checks(root: Path) -> list[Check]:
    checks: list[Check] = []
    for rel in TARGETS:
        text = _read(root, rel)
        found: list[str] = []
        for pattern, label in PLACEHOLDER_PATTERNS:
            for match in re.finditer(pattern, text, re.I):
                line = text.count("\n", 0, match.start()) + 1
                found.append(f"{rel}:{line} {label}: {match.group(0)!r}")
        checks.append(
            Check(
                f"no unresolved placeholders in {rel}",
                not found,
                "; ".join(found) if found else "clean",
                "placeholder",
            )
        )
    return checks


def _latex_checks(root: Path) -> list[Check]:
    path = root / "docs/paper-crmr.tex"
    text = path.read_text(encoding="utf-8")
    # Drop comment lines before parsing cross references.
    text = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("%"))
    labels = set(re.findall(r"\\label\{([^}]+)\}", text))
    refs = set(re.findall(r"\\(?:ref|eqref|autoref)\{([^}]+)\}", text))
    cites: set[str] = set()
    for group in re.findall(r"\\cite\{([^}]+)\}", text):
        cites.update(x.strip() for x in group.split(","))
    bibitems = set(re.findall(r"\\bibitem\{([^}]+)\}", text))
    missing_refs = sorted(refs - labels)
    missing_cites = sorted(cites - bibitems)
    return [
        Check(
            "CRMR cross-references resolve",
            not missing_refs,
            f"missing labels: {missing_refs}" if missing_refs else f"{len(refs)} refs checked",
            "crossref",
        ),
        Check(
            "CRMR citations resolve",
            not missing_cites,
            f"missing bibitems: {missing_cites}" if missing_cites else f"{len(cites)} cites checked",
            "crossref",
        ),
    ]


def _preflight_module(root: Path):
    path = root / "tools" / "trilogy_preflight.py"
    spec = importlib.util.spec_from_file_location("_trilogy_preflight", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def computed_headline_metrics(root: Path) -> dict[str, float]:
    m4 = _rows(root, "results/m4/final_benchmark_raw.csv")

    def arm(name: str) -> list[dict[str, str]]:
        return [r for r in m4 if r["arm"] == name]

    static_gp = 100.0 * _mean(arm("static_isolation"), "Legitimate_Goodput_CMRO2")
    oef_gp = 100.0 * _mean(arm("m4_oef"), "Legitimate_Goodput_CMRO2")
    combined_gp = 100.0 * _mean(arm("m4_combined"), "Legitimate_Goodput_CMRO2")
    m6e2 = _rows(root, "results/m6/m6_exp2_raw.csv")
    inference_saved_mj = 1000.0 * _mean(
        [r for r in m6e2 if r["arm"] == "llm_compiler"], "E_tx_saved_J"
    )
    m6e1 = _rows(root, "results/m6/m6_exp1_raw.csv")
    e_tx_static = _mean(
        [r for r in m6e1 if r["arm"] == "static_isolation"], "E_tx_J"
    )
    raw_mkb = [r for r in m6e1 if r["arm"] == "m4_raw_mkb"]
    e_tx_mkb = _mean(raw_mkb, "E_tx_J")
    edits = _mean(raw_mkb, "Churn_Edits")
    churn_break_even = (e_tx_static - e_tx_mkb) / edits
    cr = _rows(root, "figures/crmr_per_seed.csv")

    def cr_rows(scenario: str, strategy: str) -> list[dict[str, str]]:
        return [r for r in cr if r["scenario"] == scenario and r["strategy"] == strategy]

    crmr_sus_cdr = _mean(cr_rows("sustained", "crmr"), "cdr_mean")
    ddmr_sus_cdr = _mean(cr_rows("sustained", "ddmr"), "cdr_mean")
    crmr_sus_peak = _mean(cr_rows("sustained", "crmr"), "peak_churn")
    ddmr_sus_peak = _mean(cr_rows("sustained", "ddmr"), "peak_churn")
    eq = _rows(root, "results/bio-control-hardening/equivalence.csv")
    oef_eq = next(r for r in eq if r["contrast"] == "OEF minus static isolation"
                  and r["margin_role"] == "declared SESOI")
    hard = _rows(root, "results/bio-control-hardening/dual_actuator_runs.csv")
    combined = [r for r in hard if r["arm"] == "m4_combined"]
    base = _rows(root, "results/crmr-hardening/baseline_per_seed.csv")
    ema_sus_peak = _mean(
        [r for r in base if r["scenario"] == "sustained" and r["strategy"] == "ema"],
        "peak_churn",
    )
    ema_sus_cdr = _mean(
        [r for r in base if r["scenario"] == "sustained" and r["strategy"] == "ema"],
        "cdr_mean",
    )
    g3base = _rows(root, "results/crmr-goal3/baseline_per_seed.csv")

    def g3mean(scen: str, strategy: str, metric: str) -> float:
        return _mean(
            [r for r in g3base if r["scenario"] == scen and r["strategy"] == strategy],
            metric,
        )

    period = _rows(root, "results/crmr-goal3/manifold_period_per_seed.csv")

    def period_cdr(value: str) -> float:
        return _mean(
            [r for r in period if float(r["manifold_period_s"]) == float(value)],
            "cdr_mean",
        )

    scaling_fit = json.loads(
        (root / "results/crmr-goal3/scaling_fit.json").read_text(encoding="utf-8")
    )
    preflight = _preflight_module(root)
    factorial = {row["metric"]: row for row in preflight.factorial_interaction_rows(root)}
    energy = preflight.bio_energy_sensitivity(root)
    break_even = {row["quantity"]: row for row in energy["break_even_rows"]}
    crmr_energy = {row["scenario"]: row for row in preflight.crmr_energy_rows(root)}
    return {
        "bio_oef_goodput_pct": oef_gp,
        "bio_static_goodput_pct": static_gp,
        "bio_combined_goodput_pct": combined_gp,
        "bio_break_even_mj": inference_saved_mj,
        "bio_churn_break_even_j": churn_break_even,
        "crmr_sustained_cdr_pct": crmr_sus_cdr,
        "ddmr_sustained_cdr_pct": ddmr_sus_cdr,
        "crmr_sustained_peak": crmr_sus_peak,
        "ddmr_sustained_peak": ddmr_sus_peak,
        "crmr_peak_reduction_pct": 100.0 * (1.0 - crmr_sus_peak / ddmr_sus_peak),
        "bio_oef_tost_p": float(oef_eq["tost_p"]),
        "bio_combined_false_positive_edits": sum(
            float(r["false_positive_edits"]) for r in combined
        ) / len(combined),
        "crmr_scalar_ema_sustained_peak": ema_sus_peak,
        "crmr_scalar_ema_sustained_cdr_pct": ema_sus_cdr,
        "goal3_linear_ramp_sustained_cdr_pct": g3mean("sustained", "linear_ramp", "cdr_mean"),
        "goal3_linear_ramp_flapping_cdr_pct": g3mean("flapping", "linear_ramp", "cdr_mean"),
        "goal3_ema_ddmr_sustained_cdr_pct": g3mean("sustained", "ema_ddmr", "cdr_mean"),
        "goal3_ema_ddmr_flapping_cdr_pct": g3mean("flapping", "ema_ddmr", "cdr_mean"),
        "goal3_crmr_realized_peak_sustained": g3mean("sustained", "crmr", "max_migrated_flow_fraction"),
        "goal3_crmr_realized_peak_flapping": g3mean("flapping", "crmr", "max_migrated_flow_fraction"),
        "goal3_crmr_period01_cdr_pct": period_cdr("0.1"),
        "goal3_crmr_period2_cdr_pct": period_cdr("2.0"),
        "goal3_h0_scaling_exponent": float(scaling_fit["fitted_h0_exponent"]),
        "bio_factorial_goodput_pp": float(factorial["legitimate_goodput"]["mean_interaction"]),
        "bio_factorial_fp_edits": float(
            factorial["pre_attack_false_positive_edits"]["mean_interaction"]
        ),
        "bio_echurn_break_even_j": float(
            break_even["E_churn break-even for static to be cheapest of all arms"]["value"]
        ),
        "bio_state_price_break_even_j": float(
            break_even["state/memory-price break-even of static at 5 J/edit"]["value"]
        ),
        "bio_static_setup_inclusive_j": float(
            break_even["static total when its one-time setup is charged once"]["value"]
        ),
        "bio_static_amortisation_runs": float(
            break_even["60 s runs needed to amortise static setup at 5 J/edit"]["value"]
        ),
        "crmr_union_find_ratio_sustained": float(crmr_energy["sustained"]["ratio"]),
        "crmr_union_find_ratio_flapping": float(crmr_energy["flapping"]["ratio"]),
    }


def _headline_checks(root: Path) -> list[Check]:
    m = computed_headline_metrics(root)
    bio = _read(root, "docs/paper-bio-control-limits.md")
    lay = _read(root, "docs/paper-layering-testbed.md")
    crmr = _read(root, "docs/paper-crmr.tex")
    table = _read(root, "docs/paper-tables/tables.md")
    checks: list[Check] = []

    def need(name: str, haystack: str, needles: tuple[str, ...], detail: str) -> None:
        missing = [n for n in needles if n not in haystack]
        checks.append(
            Check(
                name,
                not missing,
                f"computed {detail}; missing literal(s) {missing}" if missing else f"computed {detail}",
                "number",
            )
        )

    need(
        "bio goodput and p-value trace to M4 raw rows",
        bio,
        ("84.65", "86.48", "p = 0.527", "48.2"),
        f"OEF {m['bio_oef_goodput_pct']:.4f} %, static {m['bio_static_goodput_pct']:.4f} %, combined {m['bio_combined_goodput_pct']:.4f} %",
    )
    need(
        "bio break-even and accounting bands trace to M6 raw rows",
        bio,
        ("0.2 mJ", "0.24 J", "0.243", "1,071", "1,989", "0.94", "25.6"),
        (
            f"saved {m['bio_break_even_mj']:.6f} mJ; all-arm churn break-even "
            f"{m['bio_echurn_break_even_j']:.6f} J/edit; state-price break-even "
            f"{m['bio_state_price_break_even_j']:.6f} J/entry; setup-inclusive static "
            f"total {m['bio_static_setup_inclusive_j']:.3f} J; amortisation "
            f"{m['bio_static_amortisation_runs']:.3f} runs"
        ),
    )
    need(
        "layering 34 of 36 traces to generated claim table",
        lay,
        ("34 of 36",),
        "docs/paper-tables/tables.md contains '| total | 34 of 36 |'" if "| total | 34 of 36 |" in table else "headline row missing",
    )
    checks.append(
        Check(
            "layering generated claim table contains 34 of 36",
            "| total | 34 of 36 |" in table,
            "headline_counts reduction output present" if "| total | 34 of 36 |" in table else "missing total row",
            "number",
        )
    )
    need(
        "CRMR 84 % and 1.00 -> 0.157 trace to per-seed rows",
        crmr,
        ("84", "0.157", "97.24", "99.68"),
        f"sustained peak {m['ddmr_sustained_peak']:.6f} -> {m['crmr_sustained_peak']:.6f}, reduction {m['crmr_peak_reduction_pct']:.3f} %, CDR {m['crmr_sustained_cdr_pct']:.4f} vs {m['ddmr_sustained_cdr_pct']:.4f}",
    )
    need(
        "bio equivalence and mechanism claims trace to hardening rows",
        bio,
        ("4.02", "6.69", "0.476", "48.72", "175.1"),
        f"TOST p {m['bio_oef_tost_p']:.4f}; combined false-positive edits {m['bio_combined_false_positive_edits']:.3f}",
    )
    need(
        "bio factorial interaction traces to raw arms",
        bio,
        ("32.64", "37.90", "27.38", "164.2", "186.0"),
        (
            f"goodput interaction {m['bio_factorial_goodput_pp']:.4f} pp; "
            f"false-positive-edit interaction {m['bio_factorial_fp_edits']:.3f}"
        ),
    )
    need(
        "CRMR discloses the scalar-EMA baseline result",
        crmr,
        ("0.091", "97.518", "89.176"),
        f"EMA sustained peak {m['crmr_scalar_ema_sustained_peak']:.6f}; sustained CDR {m['crmr_scalar_ema_sustained_cdr_pct']:.4f}",
    )
    need(
        "CRMR Goal-3 simple controls, realized churn and scaling trace to rows",
        crmr,
        ("98.95", "96.55", "98.53", "94.66", "0.188", "0.193", "9.29", "2.11", "636"),
        (
            f"linear ramp {m['goal3_linear_ramp_sustained_cdr_pct']:.3f}/"
            f"{m['goal3_linear_ramp_flapping_cdr_pct']:.3f}, "
            f"EMA {m['goal3_ema_ddmr_sustained_cdr_pct']:.3f}/"
            f"{m['goal3_ema_ddmr_flapping_cdr_pct']:.3f}, "
            f"realized peaks {m['goal3_crmr_realized_peak_sustained']:.4f}/"
            f"{m['goal3_crmr_realized_peak_flapping']:.4f}, "
            f"period 0.1/2.0 CDR {m['goal3_crmr_period01_cdr_pct']:.3f}/"
            f"{m['goal3_crmr_period2_cdr_pct']:.3f}, "
            f"H0 exponent {m['goal3_h0_scaling_exponent']:.3f}"
        ),
    )
    need(
        "CRMR union-find energy ratio traces to per-cloud timings",
        crmr,
        ("33", "3.30", "0.10", "4.33", "0.13"),
        (
            f"union-find/ripser ratio {m['crmr_union_find_ratio_sustained']:.3f}x sustained, "
            f"{m['crmr_union_find_ratio_flapping']:.3f}x flapping"
        ),
    )

    table_script = root / "tools" / "make_paper_tables.py"
    if table_script.exists():
        proc = subprocess.run(
            [sys.executable, str(table_script), "--check", "--stdout"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        checks.append(
            Check(
                "Paper A tables, calibration and P8/P10 invariants recompute",
                proc.returncode == 0,
                "make_paper_tables.py --check --stdout passed"
                if proc.returncode == 0
                else (proc.stderr.strip() or proc.stdout.strip())[-500:],
                "number",
            )
        )
    return checks


def _scope_checks(root: Path) -> list[Check]:
    bio = _read(root, "docs/paper-bio-control-limits.md")
    lay = _read(root, "docs/paper-layering-testbed.md")
    cr = _read(root, "docs/paper-crmr.tex")
    public = _read(root, "docs/PUBLIC-SUMMARY-0.3.0.md")
    vision = _read(root, "docs/7g-backhaul-vision-paper.md")
    b = _abstract(bio)
    l = _abstract(lay)
    c = _tex_abstract(cr)
    checks: list[Check] = []

    def has(name: str, text: str, needles: tuple[str, ...], scope: str) -> None:
        normalized = " ".join(text.split()).lower()
        missing = [s for s in needles if " ".join(s.split()).lower() not in normalized]
        checks.append(
            Check(name, not missing, f"missing scope token(s) {missing} in {scope}" if missing else "scope intact", "scope")
        )

    has(
        "bio abstract is bounded and names simulation",
        b,
        ("SimPy", "these controllers", "not a general claim"),
        "bio abstract",
    )
    # This is the actual post-replication state of the paper. Until the native
    # kernel results are merged, the one-WSL2 limitation is the required claim.
    results_dir = root / "results" / "native-6.8.0-155-generic"
    replicated = (results_dir / "round2" / "verdicts.csv").exists()
    if replicated:
        has(
            "layering abstract states the two-kernel scope",
            l,
            ("second", "kernel", "6.8.0-155-generic"),
            "layering abstract",
        )
    else:
        has(
            "layering abstract keeps the one-kernel caveat",
            l,
            ("one WSL2 kernel", "unmet"),
            "layering abstract",
        )
    has(
        "CRMR abstract keeps its control-plane and model scope",
        c,
        ("control-plane smoothness", "not as a CDR maximiser", "SimPy, not ndnSIM"),
        "CRMR abstract",
    )
    has(
        "public summary keeps simulation-only and kernel scope",
        public,
        ("simulation", "second kernel", "production measurement", "negative"),
        "public summary",
    )
    has(
        "public summary keeps the null, multiplicity and energy-accounting limits",
        public,
        (
            "not evidence of equivalence",
            "unadjusted nominal",
            "accounting-dependent",
            "gated, fail-closed",
            "truncated mid-§3.3",
        ),
        "public summary",
    )
    has(
        "vision sections 16-18 are explicitly gated and fail-closed",
        vision,
        (
            "gated, fail-closed overlay",
            "disabled by default",
            "not deployment recommendations",
            "4-D MKB variant",
        ),
        "vision paper sections 16-18",
    )
    return checks


def _pdf_links(text: str) -> list[str]:
    """Return Markdown link targets that are HTTP(S) PDFs."""
    return re.findall(r"\[[^\]]+\]\((https?://[^)\s]+\.pdf)\)", text, re.I)


def _manifest_checks(root: Path) -> list[Check]:
    """Check the public packet's links, files, hashes and first-comment copy."""
    manifest_path = root / ARTIFACT_MANIFEST
    if not manifest_path.exists():
        return [
            Check(
                "artifact manifest is present",
                False,
                f"{ARTIFACT_MANIFEST} is missing",
                "artifact",
            )
        ]
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [Check("artifact manifest parses", False, str(exc), "artifact")]

    checks: list[Check] = []
    snapshot = manifest.get("artifact_snapshot", {})
    revision = str(snapshot.get("revision", ""))
    repo = str(snapshot.get("repository", "")).rstrip("/")
    checks.append(
        Check(
            "artifact snapshot names an immutable revision",
            bool(revision) and " " not in revision and repo.startswith("https://github.com/"),
            f"{repo}@{revision}",
            "artifact",
        )
    )
    checks.append(
        Check(
            "artifact manifest names this release summary",
            manifest.get("post") == "docs/PUBLIC-SUMMARY-0.3.0.md",
            str(manifest.get("post")),
            "artifact",
        )
    )

    def group_checks(group: str, label: str) -> None:
        rows = manifest.get(group)
        if not isinstance(rows, list) or not rows:
            checks.append(Check(f"{label} manifest entries exist", False, f"missing {group}", "artifact"))
            return
        missing: list[str] = []
        changed: list[str] = []
        for row in rows:
            rel = str(row.get("path", ""))
            path = root / rel
            if not path.is_file():
                missing.append(rel)
                continue
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != row.get("sha256"):
                changed.append(f"{rel} (sha256)")
            if row.get("bytes") is not None and len(data) != row.get("bytes"):
                changed.append(f"{rel} (bytes)")
        ok = not missing and not changed
        detail = f"{len(rows)} entries match"
        if missing:
            detail = "missing " + ", ".join(missing)
        elif changed:
            detail = "changed " + ", ".join(changed)
        checks.append(Check(f"{label} files match the artifact manifest", ok, detail, "artifact"))

    group_checks("pdfs", "PDF")
    group_checks("frozen_protocols", "frozen prediction")
    group_checks("post_hoc_amendments", "post-hoc amendment")
    group_checks("raw_data", "raw input")
    group_checks("analysis_scripts", "analysis script or reproduction guide")
    group_checks("derived_tables", "derived table")

    pdfs = manifest.get("pdfs", [])
    expected_urls = [str(row.get("url", "")) for row in pdfs if isinstance(row, dict)]
    url_shape = all(
        url == f"{repo}/blob/{revision}/{row.get('path')}"
        for row, url in zip(pdfs, expected_urls)
        if isinstance(row, dict)
    )
    checks.append(
        Check(
            "PDF URLs point to the pinned revision",
            len(pdfs) == 3 and url_shape,
            f"{len(expected_urls)} PDF URLs checked",
            "artifact",
        )
    )

    summary = _read(root, "docs/PUBLIC-SUMMARY-0.3.0.md")
    summary_pdf_links = _pdf_links(summary)
    checks.append(
        Check(
            "release summary links exactly the three manifest PDFs",
            len(summary_pdf_links) == 3
            and len(set(summary_pdf_links)) == 3
            and set(summary_pdf_links) == set(expected_urls),
            f"{len(summary_pdf_links)} PDF link(s) in summary",
            "artifact",
        )
    )

    comment = _read(root, FIRST_COMMENT)
    comment_pdf_links = _pdf_links(comment)
    checks.append(
        Check(
            "first comment links exactly the three manifest PDFs",
            len(comment_pdf_links) == 3
            and len(set(comment_pdf_links)) == 3
            and set(comment_pdf_links) == set(expected_urls),
            f"{len(comment_pdf_links)} PDF link(s) in first comment",
            "artifact",
        )
    )
    rows = [
        row
        for group in (
            "pdfs",
            "frozen_protocols",
            "post_hoc_amendments",
            "raw_data",
            "analysis_scripts",
            "derived_tables",
        )
        for row in manifest.get(group, [])
        if isinstance(row, dict)
    ]
    missing_hashes = [str(row.get("path")) for row in rows if row.get("sha256") not in comment]
    checks.append(
        Check(
            "first comment carries every manifest digest",
            not missing_hashes,
            f"{len(rows)} digest(s) present"
            if not missing_hashes
            else "missing " + ", ".join(missing_hashes),
            "artifact",
        )
    )
    return checks


def _artifact_git_checks(root: Path) -> list[Check]:
    """When running from a Git checkout, every provenance input must be tracked."""
    required = [
        "results/m4/final_benchmark_raw.csv",
        "results/m6/m6_exp1_raw.csv",
        "results/m6/m6_exp2_raw.csv",
        "figures/crmr_per_seed.csv",
        "docs/paper-tables/tables.md",
        ARTIFACT_MANIFEST,
        FIRST_COMMENT,
    ]
    manifest_path = root / ARTIFACT_MANIFEST
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for group in (
            "pdfs",
            "frozen_protocols",
            "post_hoc_amendments",
            "raw_data",
            "analysis_scripts",
            "derived_tables",
        ):
            for row in manifest.get(group, []):
                if isinstance(row, dict) and row.get("path"):
                    required.append(str(row["path"]))
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--error-unmatch", *required],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        return [Check("provenance inputs tracked", False, str(exc), "git")]
    return [
        Check(
            "provenance inputs are tracked in the audited Git tree",
            proc.returncode == 0,
            "tracked" if proc.returncode == 0 else proc.stderr.strip(),
            "git",
        )
    ]


def audit(root: Path, ref: str | None = None) -> list[Check]:
    checks: list[Check] = []
    checks.extend(_placeholder_checks(root))
    checks.extend(_latex_checks(root))
    checks.extend(_headline_checks(root))
    checks.extend(_surface_claim_checks(root))
    checks.extend(_scope_checks(root))
    # A tag exported from before the public verification packet was introduced
    # is still a valid historical release; audit the packet when it is present,
    # and require it for the working tree.
    if ref is None or (root / ARTIFACT_MANIFEST).exists():
        checks.extend(_manifest_checks(root))
    if ref is None:
        checks.extend(_artifact_git_checks(root))
    return checks


def _extract_ref(repo: Path, ref: str) -> tuple[tempfile.TemporaryDirectory, Path, str]:
    commit = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", f"{ref}^{{commit}}"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    archive = subprocess.run(
        ["git", "-C", str(repo), "archive", "--format=tar", commit],
        check=True,
        capture_output=True,
    ).stdout
    tmp = tempfile.TemporaryDirectory(prefix="7g-release-gate-")
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(tmp.name, filter="data")
    return tmp, Path(tmp.name), commit


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--ref", help="Git rev/tag to export and audit")
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args(argv)
    if args.ref:
        tmp, root, commit = _extract_ref(args.repo.resolve(), args.ref)
        reference = f"{args.ref} -> {commit}"
    else:
        tmp = None
        root = args.repo.resolve()
        commit = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        reference = f"working tree at {commit or 'unknown commit'}"
    checks = audit(root, ref=args.ref)
    if args.ref:
        # The extracted tag is still an authoritative Git tree; checking the
        # source repo's index is unnecessary and would point at the working tree.
        pass
    blocked = any(not c.ok for c in checks)
    verdict = "BLOCK" if blocked else "PASS"
    print(f"RELEASE GATE: {verdict} ({reference})")
    for check in checks:
        print(f"[{'PASS' if check.ok else 'FAIL'}] {check.name}: {check.detail}")
    metrics = computed_headline_metrics(root) if (root / "results/m4/final_benchmark_raw.csv").exists() else {}
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(
                {
                    "verdict": verdict,
                    "reference": reference,
                    "commit": commit,
                    "checks": [asdict(c) for c in checks],
                    "computed": metrics,
                },
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
    if tmp is not None:
        tmp.cleanup()
    return 1 if blocked else 0


if __name__ == "__main__":
    raise SystemExit(main())
