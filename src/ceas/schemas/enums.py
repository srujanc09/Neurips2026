"""Allowed coding values for the structured audit."""

from enum import StrEnum


class PaperType(StrEnum):
    CONFERENCE_PAPER = "conference_paper"
    JOURNAL_PAPER = "journal_paper"
    TECHNICAL_REPORT = "technical_report"
    BENCHMARK_PAPER = "benchmark_paper"
    POSITION_PAPER = "position_paper"
    SYSTEM_CARD = "system_card"
    MODEL_REPORT = "model_report"
    OTHER = "other"


class ClaimLocation(StrEnum):
    TITLE = "title"
    ABSTRACT = "abstract"
    INTRODUCTION = "introduction"
    CONCLUSION = "conclusion"
    PRESS_RELEASE_OR_BLOG = "press_release_or_blog"
    OTHER = "other"


class ClaimType(StrEnum):
    REASONING = "reasoning"
    PLANNING = "planning"
    AGENT_AUTONOMY = "agent_autonomy"
    TOOL_USE = "tool_use"
    SAFETY = "safety"
    ALIGNMENT = "alignment"
    ROBUSTNESS = "robustness"
    FAIRNESS = "fairness"
    DEPLOYMENT_READINESS = "deployment_readiness"
    GENERAL_CAPABILITY = "general_capability"
    LLM_JUDGE_QUALITY = "llm_judge_quality"
    MULTIMODAL_CAPABILITY = "multimodal_capability"
    SCIENTIFIC_DISCOVERY = "scientific_discovery"
    OTHER = "other"


class ClaimStrength(StrEnum):
    NARROW = "narrow"
    MODERATE = "moderate"
    BROAD = "broad"
    SWEEPING = "sweeping"
    UNCLEAR = "unclear"


class EvidenceType(StrEnum):
    BENCHMARK_SCORE = "benchmark_score"
    HUMAN_EVALUATION = "human_evaluation"
    LLM_AS_JUDGE = "llm_as_judge"
    ABLATION = "ablation"
    CASE_STUDY = "case_study"
    SIMULATION = "simulation"
    REAL_WORLD_DEPLOYMENT = "real_world_deployment"
    THEORETICAL_ARGUMENT = "theoretical_argument"
    LITERATURE_SYNTHESIS = "literature_synthesis"
    OTHER = "other"


class TernaryCode(StrEnum):
    YES = "yes"
    PARTIAL = "partial"
    NO = "no"
    UNCLEAR = "unclear"


class UncertaintyCode(StrEnum):
    YES = "yes"
    PARTIAL = "partial"
    NO = "no"
    NOT_APPLICABLE = "not_applicable"
    UNCLEAR = "unclear"


class AlignmentRating(StrEnum):
    STRONG = "strong"
    PARTIAL = "partial"
    WEAK = "weak"
    UNCLEAR = "unclear"
