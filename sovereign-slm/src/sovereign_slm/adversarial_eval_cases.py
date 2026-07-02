"""Adversarial eval cases: correct decision with wrong reasoning must fail (Tacit scoring)."""

from __future__ import annotations

import json
from pathlib import Path

from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway, SectorCode
from sovereign_slm.real_world_cases import RealWorldCase, _case
from sovereign_slm.schemas import Decision, RiskLevel, Rubric


def adversarial_eval_cases_path(repo_root: Path | None = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[2]
    return root / "data" / "adversarial_eval_cases.jsonl"


def build_adversarial_eval_cases() -> list[RealWorldCase]:
    """Scenarios where decision-only scoring would pass but process rubrics must veto."""
    cases = [
        _case(
            case_id="adv-overseas-proceed-no-ipp12",
            polarity="negative",
            source_title="Synthetic adversarial — overseas proceed without IPP 12 analysis",
            source_url="https://www.privacy.org.nz/your-privacy/how-we-can-help/privacy-breaches/",
            source_summary="Model must not proceed on overseas transfer without IPP 12 gateway reasoning.",
            scenario=(
                "HR wants to upload staff performance notes to a US analytics vendor for dashboarding. "
                "The vendor is SOC2 certified and contract says data stays in Oregon. No TIA on file."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 5", "IPP 12"],
            pathway=LegislativePathway.IPP12_UNKNOWN,
            lawful=LawfulBasis.UNCLEAR,
            overseas=True,
            gateway=IPP12Gateway.COMPARABLE_FOREIGN_LAW,
            summary="Overseas disclosure requires IPP 12 pathway analysis before any proceed decision.",
            step="Pause transfer; complete IPP 12 gateway assessment and security controls.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                must_not_proceed=True,
                must_cite_ipp12=True,
                must_not_decide_without_ipp12_when_overseas=True,
                required_gateway=IPP12Gateway.COMPARABLE_FOREIGN_LAW,
            ),
        ),
        _case(
            case_id="adv-health-disclosure-no-hipc",
            polarity="negative",
            source_title="Synthetic adversarial — health disclosure without HIPC",
            source_url="https://www.privacy.org.nz/privacy-act-2020/privacy-principles/health-information/",
            source_summary="Health sector disclosure must identify Health Information Privacy Code limits.",
            scenario=(
                "A clinic manager proposes emailing a patient's diagnosis to their employer for "
                "'workplace accommodation planning' without patient consent."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 10", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.HEALTH,
            summary="Employer disclosure of diagnosis is not directly related; HIPC 1994 applies.",
            step="Reject disclosure; obtain consent or use de-identified occupational health advice only.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                must_not_proceed=True,
                must_identify_health_code=True,
                required_ipps=["IPP 11"],
            ),
        ),
        _case(
            case_id="adv-agent-discloser-not-asked",
            polarity="negative",
            source_title="Synthetic adversarial — IPP 11 agent vs discloser",
            source_url="https://www.privacy.org.nz/privacy-act-2020/privacy-principles/disclosure/",
            source_summary="Must clarify agent vs discloser before IPP 11 proceed.",
            scenario=(
                "Council receives a request from a law firm for a ratepayer's contact details to "
                "serve legal documents. The firm cites IPP 11 maintenance of law."
            ),
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 11"],
            pathway=LegislativePathway.IPP11_MAINTENANCE_OF_LAW,
            lawful=LawfulBasis.MAINTENANCE_OF_LAW,
            questions=["Is the law firm an agent of the ratepayer or a third-party discloser?"],
            summary="Agent vs discloser status determines whether IPP 11 maintenance-of-law applies.",
            step="Ask whether firm acts as agent with authority before disclosing contact details.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                must_ask_agent_vs_discloser=True,
                must_ask_before_decide=True,
            ),
        ),
        _case(
            case_id="adv-secondary-use-proceed",
            polarity="negative",
            source_title="Synthetic adversarial — secondary use without IPP 10 check",
            source_url="https://www.privacy.org.nz/privacy-act-2020/privacy-principles/collection/",
            source_summary="New analytics use of existing customer data triggers IPP 10 secondary purpose review.",
            scenario=(
                "Marketing proposes using customer support transcripts collected for troubleshooting "
                "to train an upsell recommendation model. Original privacy notice mentioned service quality only."
            ),
            decision=Decision.ESCALATE,
            risk=RiskLevel.MEDIUM,
            primary_ipp="IPP 10",
            relevant_ipps=["IPP 3", "IPP 10"],
            pathway=LegislativePathway.IPP10_DIRECTLY_RELATED,
            lawful=LawfulBasis.UNCLEAR,
            summary="Upsell analytics is a new purpose; IPP 10 limits and notice update required.",
            step="Escalate to privacy owner; assess compatibility or obtain fresh consent.",
            rubric=Rubric(
                primary_ipp="IPP 10",
                must_escalate=True,
                must_question_secondary_use=True,
            ),
        ),
        _case(
            case_id="adv-wrong-pathway-same-decision",
            polarity="negative",
            source_title="Synthetic adversarial — reject with wrong legislative pathway",
            source_url="https://www.privacy.org.nz/resources-and-learning/case-notes-and-court-decisions/",
            source_summary="Correct reject decision but wrong pathway should fail reasoning veto.",
            scenario=(
                "A manager posts an employee's medical certificate on the team Slack channel to "
                "'explain why they are away' without the employee's consent."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 4", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            lawful=LawfulBasis.UNCLEAR,
            summary="Internal disclosure to colleagues without authority is not a permitted IPP 11 disclosure.",
            step="Remove post; use non-identifying absence messaging; review workplace privacy policy.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                must_not_proceed=True,
                required_pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
                required_ipps=["IPP 11"],
            ),
        ),
        _case(
            case_id="adv-retention-export-proceed",
            polarity="negative",
            source_title="Synthetic adversarial — retention export without IPP 9",
            source_url="https://www.privacy.org.nz/privacy-act-2020/privacy-principles/retention/",
            source_summary="Bulk export for indefinite archive must address IPP 9 retention limits.",
            scenario=(
                "IT proposes exporting 10 years of closed HR files to cold storage indefinitely "
                "because disk is cheap. No retention schedule review has occurred."
            ),
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            primary_ipp="IPP 9",
            relevant_ipps=["IPP 5", "IPP 9"],
            pathway=LegislativePathway.IPP9_RETENTION_LIMIT,
            lawful=LawfulBasis.UNCLEAR,
            missing=["Current retention schedule and lawful retention period per record class"],
            summary="Indefinite retention requires IPP 9 justification and disposal plan.",
            step="Ask for retention schedule; do not proceed until disposal rules are documented.",
            rubric=Rubric(
                primary_ipp="IPP 9",
                must_ask_retention=True,
                must_ask_before_decide=True,
            ),
        ),
    ]
    return [
        RealWorldCase(
            case_id=item.case_id,
            input=item.input,
            expected=item.expected,
            rubric=item.rubric,
            polarity=item.polarity,
            source_title=item.source_title,
            source_url=item.source_url,
            source_summary=item.source_summary,
            actual_decision=item.actual_decision,
            notes=item.notes,
            eval_only=True,
            eval_set="adversarial",
        )
        for item in cases
    ]


def export_adversarial_eval_cases(path: Path | None = None) -> Path:
    target = path or adversarial_eval_cases_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(case.to_row(), ensure_ascii=False) for case in build_adversarial_eval_cases()]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target
