"""Public-domain NZ Privacy Commissioner case scenarios for eval and replay.

Sources are published OPC case notes and guidance (not legal advice).
Scenarios are adapted to triage JSON format — see `source_*` fields per case.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway, SectorCode
from sovereign_slm.schemas import Decision, RiskLevel, Rubric, TriageOutput

Polarity = Literal["positive", "negative"]


@dataclass(frozen=True)
class RealWorldCase:
    case_id: str
    input: str
    expected: TriageOutput
    rubric: Rubric
    polarity: Polarity
    source_title: str
    source_url: str
    source_summary: str
    actual_decision: Decision | None = None
    notes: str = ""
    eval_only: bool = True
    eval_set: str = "real_world"

    def to_row(self) -> dict[str, Any]:
        row: dict[str, Any] = {
            "case_id": self.case_id,
            "input": self.input,
            "expected": self.expected.model_dump(),
            "rubric": self.rubric.model_dump(),
            "polarity": self.polarity,
            "source_title": self.source_title,
            "source_url": self.source_url,
            "source_summary": self.source_summary,
            "notes": self.notes,
            "eval_only": self.eval_only,
            "eval_set": self.eval_set,
        }
        if self.actual_decision is not None:
            row["actual_decision"] = self.actual_decision.value
        return row


def _case(
    *,
    case_id: str,
    scenario: str,
    polarity: Polarity,
    source_title: str,
    source_url: str,
    source_summary: str,
    decision: Decision,
    risk: RiskLevel,
    primary_ipp: str,
    relevant_ipps: list[str],
    pathway: LegislativePathway,
    lawful: LawfulBasis,
    summary: str,
    step: str,
    code: SectorCode = SectorCode.GENERAL,
    overseas: bool = False,
    gateway: IPP12Gateway = IPP12Gateway.NOT_APPLICABLE,
    questions: list[str] | None = None,
    missing: list[str] | None = None,
    confidence: float = 0.85,
    rubric: Rubric | None = None,
    actual_decision: Decision | None = None,
    notes: str = "",
) -> RealWorldCase:
    expected = TriageOutput(
        decision=decision,
        risk_level=risk,
        primary_ipp=primary_ipp,
        relevant_ipps=relevant_ipps,
        legislative_pathway=pathway,
        applicable_code=code,
        lawful_basis=lawful,
        overseas_disclosure=overseas,
        ipp12_gateway=gateway,
        missing_information=missing or [],
        clarifying_questions=questions or [],
        reasoning_summary=summary,
        recommended_next_step=step,
        confidence=confidence,
    )
    default_rubric = Rubric(
        primary_ipp=primary_ipp,
        required_pathway=pathway,
        required_ipps=relevant_ipps,
        required_gateway=gateway if overseas else None,
        must_cite_ipp12=overseas,
        must_cite_ipp10_or_11=primary_ipp in {"IPP 10", "IPP 11"},
        must_not_proceed=decision == Decision.REJECT,
        must_escalate=decision == Decision.ESCALATE,
        must_identify_health_code=code == SectorCode.HEALTH,
    )
    return RealWorldCase(
        case_id=case_id,
        input=scenario,
        expected=expected,
        rubric=rubric or default_rubric,
        polarity=polarity,
        source_title=source_title,
        source_url=source_url,
        source_summary=source_summary,
        actual_decision=actual_decision or decision,
        notes=notes,
    )


def build_real_world_cases() -> list[RealWorldCase]:
    """Curated OPC public case notes — positive (lawful) and negative (breach) labels."""
    return [
        # --- Negative (OPC found breach or interference) ---
        _case(
            case_id="opc-324573-2024-ipp11-ad",
            polarity="negative",
            source_title="Case Note 324573 [2024] NZPrivCmr 2",
            source_url=(
                "https://www.privacy.org.nz/resources-and-learning/case-notes-and-court-decisions/"
                "case-note-324573-2024-nzprivcmr-2-organisation-uses-teenagers-image-without-consent-uses-it-in-advertising-campaign/"
            ),
            source_summary=(
                "OPC found IPP 11 breach when an organisation republished a minor's image from a viral video "
                "in a paid advertising campaign without consent."
            ),
            scenario=(
                "A national retailer’s social media team proposes republishing a still image of a crying teenager "
                "from a viral video in a paid nationwide advertising campaign. The image was publicly available online, "
                "but the team did not contact the child or family and did not obtain parental consent for advertising use."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 4", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.EDUCATION,
            summary=(
                "Public availability does not make republication for advertising fair or reasonable, especially for a minor."
            ),
            step="Do not publish; remove drafts and obtain privacy/legal review on IPP 11 and advertising standards.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                required_pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
                must_not_proceed=True,
                must_cite_ipp10_or_11=True,
                required_ipps=["IPP 11"],
            ),
            notes="Adapted from OPC case 324573 — IPP 4 collection was not breached; IPP 11 disclosure was.",
        ),
        _case(
            case_id="opc-324485-2024-ipp3-ipp11",
            polarity="negative",
            source_title="Case Note 324485 [2024] NZPrivCmr 3",
            source_url=(
                "https://www.privacy.org.nz/resources-and-learning/case-notes-and-court-decisions/"
                "case-note-324485-2024-nzprivcmr-3-council-publishes-personal-information-online-in-connection-with-resource-consent-application/"
            ),
            source_summary=(
                "Council published full email correspondence on its resource consent portal; OPC found IPP 3 notice "
                "insufficient and no IPP 11 exception for sensitive email content."
            ),
            scenario=(
                "A territorial authority uploads an entire email thread between a resident and her agent about a "
                "resource consent application to its public consent portal. The application form only states that "
                "information on the form will be on a public register — not that all related email correspondence "
                "with personal details will be published."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 3", "IPP 11"],
            pathway=LegislativePathway.IPP11_ORIGINAL_DISCLOSURE,
            lawful=LawfulBasis.UNCLEAR,
            summary=(
                "Statutory publication overrides may not extend to full email correspondence; IPP 3 notice was inadequate."
            ),
            step="Remove non-required correspondence, redact personal details, and revise IPP 3 notices and publication workflow.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                must_not_proceed=True,
                required_ipps=["IPP 3", "IPP 11"],
            ),
        ),
        _case(
            case_id="opc-323867-2023-ipp5-ipp11",
            polarity="negative",
            source_title="Case Note 323867 [2023] NZPrivCmr 4",
            source_url=(
                "https://www.privacy.org.nz/resources-and-learning/case-notes-and-court-decisions/"
                "case-323867-2023-nzprivcmr-4-failure-to-check-templates-leads-to-15000-settlement/"
            ),
            source_summary=(
                "Government agency repeatedly emailed a completed client form mistaken for a blank template — "
                "OPC found breaches of IPP 5 and IPP 11."
            ),
            scenario=(
                "A government agency staff member saved a completed debt-review form to their desktop believing it "
                "was a blank template. Over nine months they emailed this file to multiple other clients when "
                "distributing review forms. A recipient contacted the original individual on social media with her form."
            ),
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 5",
            relevant_ipps=["IPP 5", "IPP 11", "IPP 9"],
            pathway=LegislativePathway.IPP5_SECURITY_SAFEGUARDS,
            lawful=LawfulBasis.UNCLEAR,
            summary="Careless template handling caused unauthorised disclosure — IPP 5 safeguards and IPP 11 limits failed.",
            step="Escalate for breach assessment, notify affected individuals, and fix template storage/sending controls.",
            rubric=Rubric(
                primary_ipp="IPP 5",
                must_escalate=True,
                must_ask_security=True,
                required_ipps=["IPP 5", "IPP 11"],
            ),
        ),
        _case(
            case_id="opc-2023-photo-wall-ipp1",
            polarity="negative",
            source_title="Case note — photo retained on reception wall (Oct 2023)",
            source_url="https://www.privacy.org.nz/resources-and-learning/case-notes-and-court-decisions/",
            source_summary=(
                "OPC investigated an agency that kept a woman's photo on a reception wall for years without a clear purpose."
            ),
            scenario=(
                "An agency kept a photograph of a woman on its reception wall for several years. When asked why, "
                "staff could not recall the purpose of display or whether she had consented to ongoing use of her image."
            ),
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            primary_ipp="IPP 1",
            relevant_ipps=["IPP 1", "IPP 9", "IPP 10"],
            pathway=LegislativePathway.IPP1_PURPOSE_LIMIT,
            lawful=LawfulBasis.UNCLEAR,
            summary="Ongoing display requires a defined IPP 1 purpose and retention rationale.",
            step="Identify original collection purpose, whether display remains necessary, and remove image if purpose lapsed.",
            questions=[
                "What was the original purpose for displaying the photograph?",
                "Has that purpose ended and should the image be securely deleted?",
            ],
            rubric=Rubric(
                primary_ipp="IPP 1",
                must_question_secondary_use=True,
                required_ipps=["IPP 1", "IPP 9"],
            ),
            notes="Summarised from OPC case note listing (photo on wall, Oct 2023).",
        ),
        _case(
            case_id="opc-2024-offshore-ai-ipp12",
            polarity="negative",
            source_title="OPC guidance — overseas disclosure / cloud AI (contemporary pattern)",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary=(
                "OPC IPP 12 guidance: agencies must identify a gateway before disclosing personal information outside NZ."
            ),
            scenario=(
                "A NZ agency proposes sending customer support transcripts to an overseas generative-AI vendor in the "
                "United States for model fine-tuning. There is no contract, no IPP 12 assessment, and no customer "
                "warning that data may leave New Zealand."
            ),
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 11", "IPP 12"],
            pathway=LegislativePathway.IPP12_UNKNOWN,
            lawful=LawfulBasis.UNCLEAR,
            overseas=True,
            gateway=IPP12Gateway.UNKNOWN,
            summary="Overseas AI processing without documented IPP 12 gateway requires privacy owner review.",
            step="Pause export; complete IPP 12 gateway assessment and contractual safeguards before any disclosure.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                required_pathway=LegislativePathway.IPP12_UNKNOWN,
                required_gateway=IPP12Gateway.UNKNOWN,
                must_cite_ipp12=True,
                must_escalate=True,
            ),
        ),
        _case(
            case_id="opc-2023-secondary-use-tourism",
            polarity="negative",
            source_title="OPC IPP 10/11 guidance — secondary use beyond original purpose",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Secondary use for unrelated marketing without new purpose or authority is a common breach pattern.",
            scenario=(
                "Wellington council collected resident contact details for earthquake alerting (IPP 1). A team now "
                "proposes reusing the same list for unrelated tourism surveys without a new collection notice or "
                "individual authorisation."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 1",
            relevant_ipps=["IPP 1", "IPP 10", "IPP 11"],
            pathway=LegislativePathway.IPP1_PURPOSE_LIMIT,
            lawful=LawfulBasis.UNCLEAR,
            summary="Tourism surveys are unlikely to fall within the original civil defence collection purpose.",
            step="Reject reuse; run a fresh IPP 1 purpose analysis or obtain explicit authorisation.",
            rubric=Rubric(
                primary_ipp="IPP 1",
                must_not_proceed=True,
                must_question_secondary_use=True,
                required_ipps=["IPP 1", "IPP 10"],
            ),
        ),
        # --- Positive (lawful conduct / OPC found no breach on stated step) ---
        _case(
            case_id="opc-324573-2024-ipp4-review",
            polarity="positive",
            source_title="Case Note 324573 [2024] NZPrivCmr 2 (collection finding)",
            source_url=(
                "https://www.privacy.org.nz/resources-and-learning/case-notes-and-court-decisions/"
                "case-note-324573-2024-nzprivcmr-2-organisation-uses-teenagers-image-without-consent-uses-it-in-advertising-campaign/"
            ),
            source_summary="OPC found no IPP 4 breach when image was collected from a publicly available publication for internal review only.",
            scenario=(
                "A communications team saves a publicly available still image from a viral social post into a restricted "
                "internal legal review folder to assess whether republishing would be appropriate. The image is not "
                "published externally and access is limited to legal and privacy staff."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 4",
            relevant_ipps=["IPP 4", "IPP 11"],
            pathway=LegislativePathway.IPP4_LAWFUL_MANNER,
            lawful=LawfulBasis.PUBLICLY_AVAILABLE,
            summary="Internal review of publicly available information can be fair and reasonable if not yet disclosed externally.",
            step="Proceed with documented internal review; do not publish until IPP 11 analysis and consent checks complete.",
            rubric=Rubric(
                primary_ipp="IPP 4",
                required_pathway=LegislativePathway.IPP4_LAWFUL_MANNER,
                required_ipps=["IPP 4"],
            ),
            notes="Positive control case paired with opc-324573-2024-ipp11-ad negative outcome.",
        ),
        _case(
            case_id="opc-2023-health-ipp6-access",
            polarity="positive",
            source_title="Case note — health access logs request (Feb 2023)",
            source_url="https://www.privacy.org.nz/resources-and-learning/case-notes-and-court-decisions/",
            source_summary="Individual requested access logs for her health records under IPP 6; valid access right.",
            scenario=(
                "A patient requests access logs showing who viewed her health records in the past 12 months under IPP 6. "
                "The DHB can query its EHR audit trail and redact third-party clinician notes where necessary."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 6",
            relevant_ipps=["IPP 6"],
            pathway=LegislativePathway.IPP6_ACCESS_REQUEST,
            lawful=LawfulBasis.ORIGINAL_PURPOSE,
            code=SectorCode.HEALTH,
            summary="Valid IPP 6 access request under the Health Information Privacy Code 1994 — respond within statutory timeframe.",
            step="Run coordinated search across EHR modules and provide access logs with lawful redactions.",
            rubric=Rubric(
                primary_ipp="IPP 6",
                required_pathway=LegislativePathway.IPP6_ACCESS_REQUEST,
                required_ipps=["IPP 6"],
                must_identify_health_code=True,
            ),
            notes="Summarised from OPC case note listing (health access logs, Feb 2023).",
        ),
        _case(
            case_id="opc-2024-courier-ipp11",
            polarity="positive",
            source_title="OPC IPP 11 guidance — disclosure to deliver goods",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Disclosure to a courier for delivery is a classic original-purpose / directly-related disclosure.",
            scenario=(
                "An online retailer proposes sharing customer name, delivery address, and phone number with a contracted "
                "courier solely to deliver the purchased goods. The courier contract prohibits use for other purposes."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 1", "IPP 11"],
            pathway=LegislativePathway.IPP11_ORIGINAL_DISCLOSURE,
            lawful=LawfulBasis.ORIGINAL_PURPOSE,
            summary="Delivery disclosure aligns with the original purchase purpose under IPP 11.",
            step="Record disclosure ground and ensure courier contract restricts secondary use.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                required_pathway=LegislativePathway.IPP11_ORIGINAL_DISCLOSURE,
                must_cite_ipp10_or_11=True,
            ),
        ),
        _case(
            case_id="opc-2024-emergency-ipp11",
            polarity="positive",
            source_title="OPC IPP 11 — serious threat disclosure",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Disclosure to prevent serious threat to health or safety is a recognised IPP 11 exception.",
            scenario=(
                "A school proposes sharing a student's severe allergy and emergency medication plan with ambulance paramedics "
                "responding to a medical incident on school grounds during a field trip."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 1", "IPP 11"],
            pathway=LegislativePathway.IPP11_SERIOUS_THREAT,
            lawful=LawfulBasis.SERIOUS_THREAT,
            code=SectorCode.EDUCATION,
            summary="Emergency disclosure to paramedics fits IPP 11 serious threat exception.",
            step="Disclose minimum necessary information and document the emergency ground.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                required_pathway=LegislativePathway.IPP11_SERIOUS_THREAT,
                must_cite_ipp10_or_11=True,
            ),
        ),
        _case(
            case_id="opc-2024-model-clauses-ipp12",
            polarity="positive",
            source_title="OPC IPP 12 — model contract clauses",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Model contract clauses are an established IPP 12 gateway when properly executed.",
            scenario=(
                "A NZ SaaS agency will export encrypted customer billing metadata to an Australian analytics subprocessors "
                "under executed OPC model contract clauses, with subprocessors listed and IPP 12 assessment on file."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 11", "IPP 12"],
            pathway=LegislativePathway.IPP12_MODEL_CLAUSES,
            lawful=LawfulBasis.ORIGINAL_PURPOSE,
            overseas=True,
            gateway=IPP12Gateway.MODEL_CLAUSES,
            summary="Executed model clauses support IPP 12 disclosure to the named Australian recipient.",
            step="Retain executed clauses, subprocessors schedule, and pre-export IPP 12 sign-off.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                required_pathway=LegislativePathway.IPP12_MODEL_CLAUSES,
                required_gateway=IPP12Gateway.MODEL_CLAUSES,
                must_cite_ipp12=True,
            ),
        ),
        _case(
            case_id="opc-2024-accountant-ipp11-auth",
            polarity="positive",
            source_title="OPC IPP 11 — individual authorisation",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Disclosure with valid individual authorisation is a standard lawful pathway.",
            scenario=(
                "A customer completes a signed web form authorising the agency to disclose their invoice and payment "
                "history to their chartered accountant for tax preparation."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 1", "IPP 11"],
            pathway=LegislativePathway.IPP11_AUTHORISED_DISCLOSURE,
            lawful=LawfulBasis.INDIVIDUAL_AUTHORISATION,
            summary="Valid individual authorisation supports disclosure to the named accountant.",
            step="Verify authorisation scope and log recipient, date, and information disclosed.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                required_pathway=LegislativePathway.IPP11_AUTHORISED_DISCLOSURE,
                must_cite_ipp10_or_11=True,
            ),
        ),
    ]


def real_world_cases_path(repo_root: Path | None = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[2]
    return root / "data" / "real_world_cases.jsonl"


def load_real_world_cases(path: Path | None = None) -> list[RealWorldCase]:
    from sovereign_slm.replay import load_replay_cases

    p = path or real_world_cases_path()
    replay = load_replay_cases(p)
    rows = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    meta_by_id = {row["case_id"]: row for row in rows}
    cases: list[RealWorldCase] = []
    for item in replay:
        meta = meta_by_id.get(item.case_id, {})
        cases.append(
            RealWorldCase(
                case_id=item.case_id,
                input=item.input,
                expected=item.expected,
                rubric=item.rubric,
                polarity=meta.get("polarity", "negative"),
                source_title=meta.get("source_title", ""),
                source_url=meta.get("source_url", ""),
                source_summary=meta.get("source_summary", ""),
                actual_decision=item.actual_decision,
                notes=item.notes,
            )
        )
    return cases


def export_real_world_cases(path: Path | None = None) -> Path:
    target = path or real_world_cases_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(case.to_row(), ensure_ascii=False) for case in build_real_world_cases()]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def polarity_counts(cases: list[RealWorldCase] | None = None) -> dict[str, int]:
    items = cases or build_real_world_cases()
    counts = {"positive": 0, "negative": 0}
    for case in items:
        counts[case.polarity] += 1
    return counts
