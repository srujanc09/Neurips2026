"""Generate deterministic Markdown and LaTeX tables for the paper."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

from ceas.schemas.audit_record import AuditRecord
from ceas.schemas.ceas_record import BeforeAfterClaimRecord
from ceas.schemas.enums import AlignmentRating, TernaryCode
from ceas.utils.io import read_yaml, write_text

CEAS_TEMPLATE_ROWS: tuple[tuple[str, str], ...] = (
    (
        "Claim",
        "The central capability, safety, robustness, autonomy, fairness, or deployment claim.",
    ),
    (
        "Evidence",
        "The evaluation result, benchmark, human study, ablation, or analysis "
        "supporting the claim.",
    ),
    ("Scope", "The setting in which the evidence supports the claim."),
    ("Non-claims", "Stronger interpretations not established by the evidence."),
)

RUBRIC_ROWS: tuple[tuple[str, str], ...] = (
    ("Strong", "Claim is specific; evidence directly tests it; scope and non-claims are stated."),
    (
        "Partial",
        "Evidence supports a narrower version; some scope is stated; limitations are indirect.",
    ),
    ("Weak", "Claim is broad; evidence supports a narrow proxy; scope or non-claims are missing."),
    (
        "Unclear",
        "Claim or evidence mapping is ambiguous enough that the coder cannot rate confidently.",
    ),
)

ALTERNATIVE_VIEW_ROWS: tuple[tuple[str, str, str], ...] = (
    (
        "This is obvious.",
        "Scientific claims should already be evidence-aligned.",
        "If it is obvious, the audit should show it is already standard; if not, the norm helps.",
    ),
    (
        "This is just a limitations section.",
        "Limitations sections exist.",
        "CEAS binds limitations to each central claim, especially title and abstract claims.",
    ),
    (
        "This belongs in E&D.",
        "The topic concerns evaluation.",
        "The contribution is a reporting and reviewing norm, not a benchmark or evaluation suite.",
    ),
    (
        "This adds bureaucracy.",
        "Any checklist adds burden.",
        "The minimal CEAS is four fields and can replace vague limitations prose.",
    ),
)


def _markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    header = "| " + " | ".join(headers) + " |"
    separator = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(cell.replace("\n", " ") for cell in row) + " |" for row in rows]
    return "\n".join([header, separator, *body]) + "\n"


def _latex_escape(value: str) -> str:
    replacements = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
    }
    result = value
    for old, new in replacements.items():
        result = result.replace(old, new)
    return result


def _latex_table(headers: list[str], rows: list[list[str]]) -> str:
    columns = "p{0.24\\linewidth}" + "p{0.68\\linewidth}" * (len(headers) - 1)
    lines = [rf"\begin{{tabular}}{{{columns}}}", r"\toprule"]
    lines.append(" & ".join(_latex_escape(header) for header in headers) + r" \\")
    lines.append(r"\midrule")
    for row in rows:
        lines.append(" & ".join(_latex_escape(cell) for cell in row) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    return "\n".join(lines)


def render_ceas_template_table_markdown() -> str:
    """Render the minimal CEAS template as Markdown."""

    return _markdown_table(["Field", "Required content"], [list(row) for row in CEAS_TEMPLATE_ROWS])


def render_ceas_template_table_latex() -> str:
    """Render the minimal CEAS template as LaTeX."""

    return _latex_table(["Field", "Required content"], [list(row) for row in CEAS_TEMPLATE_ROWS])


def render_rubric_table_markdown() -> str:
    """Render the alignment coding rubric as Markdown."""

    return _markdown_table(["Rating", "Coding rule"], [list(row) for row in RUBRIC_ROWS])


def render_rubric_table_latex() -> str:
    """Render the alignment coding rubric as LaTeX."""

    return _latex_table(["Rating", "Coding rule"], [list(row) for row in RUBRIC_ROWS])


def render_mini_audit_summary_markdown(records: list[AuditRecord]) -> str:
    """Render claim-type summary table from validated audit records."""

    rows = _mini_audit_rows(records)
    return _markdown_table(
        [
            "Claim type",
            "Records",
            "Strong",
            "Partial",
            "Weak",
            "Scope missing/partial",
            "Non-claims missing/partial",
        ],
        rows,
    )


def render_mini_audit_summary_latex(records: list[AuditRecord]) -> str:
    """Render claim-type summary table as LaTeX."""

    return _latex_table(
        [
            "Claim type",
            "Records",
            "Strong",
            "Partial",
            "Weak",
            "Scope missing/partial",
            "Non-claims missing/partial",
        ],
        _mini_audit_rows(records),
    )


def _mini_audit_rows(records: list[AuditRecord]) -> list[list[str]]:
    grouped: dict[str, list[AuditRecord]] = defaultdict(list)
    for record in records:
        grouped[record.claim_type.value].append(record)

    if not grouped:
        return [["No records", "0", "0", "0", "0", "0", "0"]]

    rows: list[list[str]] = []
    for claim_type in sorted(grouped):
        claim_records = grouped[claim_type]
        ratings = Counter(record.alignment_rating for record in claim_records)
        scope_missing = sum(
            record.scope_stated in {TernaryCode.NO, TernaryCode.PARTIAL, TernaryCode.UNCLEAR}
            for record in claim_records
        )
        non_claims_missing = sum(
            record.non_claims_stated in {TernaryCode.NO, TernaryCode.PARTIAL, TernaryCode.UNCLEAR}
            for record in claim_records
        )
        rows.append(
            [
                claim_type,
                str(len(claim_records)),
                str(ratings[AlignmentRating.STRONG]),
                str(ratings[AlignmentRating.PARTIAL]),
                str(ratings[AlignmentRating.WEAK]),
                str(scope_missing),
                str(non_claims_missing),
            ]
        )
    return rows


def load_before_after_claims(path: Path) -> list[BeforeAfterClaimRecord]:
    """Load before/after claim examples from YAML."""

    payload = read_yaml(path)
    raw_examples = payload.get("examples", payload) if isinstance(payload, dict) else payload
    if not isinstance(raw_examples, list):
        raise ValueError("Before/after YAML must contain a list or an 'examples' list.")
    return [BeforeAfterClaimRecord.model_validate(item) for item in raw_examples]


def render_before_after_table_markdown(examples: list[BeforeAfterClaimRecord]) -> str:
    """Render before/after examples as Markdown."""

    return _markdown_table(
        ["Original claim", "Aligned claim", "Evidence", "Scope", "Non-claims"],
        [
            [
                example.original_claim,
                example.aligned_claim,
                example.evidence,
                example.scope,
                example.non_claims,
            ]
            for example in examples
        ],
    )


def render_before_after_table_latex(examples: list[BeforeAfterClaimRecord]) -> str:
    """Render before/after examples as LaTeX."""

    return _latex_table(
        ["Original claim", "Aligned claim", "Evidence", "Scope", "Non-claims"],
        [
            [
                example.original_claim,
                example.aligned_claim,
                example.evidence,
                example.scope,
                example.non_claims,
            ]
            for example in examples
        ],
    )


def render_alternative_views_markdown() -> str:
    """Render the alternative views table as Markdown."""

    return _markdown_table(
        ["Objection", "Fair concession", "Response"],
        [list(row) for row in ALTERNATIVE_VIEW_ROWS],
    )


def render_alternative_views_latex() -> str:
    """Render the alternative views table as LaTeX."""

    return _latex_table(
        ["Objection", "Fair concession", "Response"],
        [list(row) for row in ALTERNATIVE_VIEW_ROWS],
    )


def write_all_tables(
    records: list[AuditRecord], before_after_path: Path, output_dir: Path
) -> list[Path]:
    """Write all paper tables in Markdown and LaTeX formats."""

    output_dir.mkdir(parents=True, exist_ok=True)
    examples = load_before_after_claims(before_after_path)
    outputs = {
        "ceas_template.md": render_ceas_template_table_markdown(),
        "ceas_template.tex": render_ceas_template_table_latex(),
        "coding_rubric.md": render_rubric_table_markdown(),
        "coding_rubric.tex": render_rubric_table_latex(),
        "mini_audit_summary.md": render_mini_audit_summary_markdown(records),
        "mini_audit_summary.tex": render_mini_audit_summary_latex(records),
        "before_after_claims.md": render_before_after_table_markdown(examples),
        "before_after_claims.tex": render_before_after_table_latex(examples),
        "alternative_views.md": render_alternative_views_markdown(),
        "alternative_views.tex": render_alternative_views_latex(),
    }
    written: list[Path] = []
    for filename, content in sorted(outputs.items()):
        path = output_dir / filename
        write_text(path, content)
        written.append(path)
    return written
