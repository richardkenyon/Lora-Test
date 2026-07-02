"""Novel held-out eval cases — OPC public sources, never used for training.

Run evaluation only:
    python scripts/eval_novel.py
"""

from __future__ import annotations

from pathlib import Path

from sovereign_slm.eval_case_sets import novel_eval_cases_path
from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway, SectorCode
from sovereign_slm.real_world_cases import RealWorldCase, _case
from sovereign_slm.schemas import Decision, RiskLevel, Rubric


def build_novel_eval_cases() -> list[RealWorldCase]:
    """Fresh OPC-derived scenarios — disjoint from synthetic train/rubrics and real_world_cases."""
    cases = [
        _case(
            case_id="novel-287445-2021-ipp11-interview",
            polarity="negative",
            source_title="Case Note 287445 [2021] NZPrivCmr 4",
            source_url=(
                "https://www.privacy.org.nz/resources-and-learning/case-notes-and-court-decisions/"
                "case-note-287445-2021-nzprivcmr-4-prospective-employer-disclosed-job-interview-to-current-employer/"
            ),
            source_summary=(
                "Interview panel member told the applicant's current manager about the job interview "
                "despite a request not to contact the current employer — OPC found IPP 11 breach."
            ),
            scenario=(
                "A candidate attends a job interview during his notice period and asks the panel not to "
                "contact his current employer. A panel member later mentions to the candidate's manager "
                "that she interviewed him for a role. The company says it was casual context, not a reference check."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 4", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            lawful=LawfulBasis.UNCLEAR,
            summary="Disclosing interview participation to the current employer without authority is not a permitted IPP 11 disclosure.",
            step="Do not contact current employer without consent; review recruitment privacy process.",
            rubric=Rubric(primary_ipp="IPP 11", must_not_proceed=True, must_cite_ipp10_or_11=True),
        ),
        _case(
            case_id="novel-hdc-tribunal-ipp10-ipp11",
            polarity="negative",
            source_title="HRRT — disclosure of mother's HDC complaint",
            source_url=(
                "https://www.privacy.org.nz/resources-and-learning/tribunal-decisions/"
                "disclosure-of-mothers-hdc-complaint-breaches-privacy/"
            ),
            source_summary=(
                "Surgeon disclosed existence of mother's Health and Disability Commissioner complaint to ACC "
                "and another doctor; tribunal upheld IPP 10/11 breach finding."
            ),
            scenario=(
                "A surgeon who received a mother's Health and Disability Commissioner complaint about her son's "
                "care proposes telling ACC and another treating doctor that the mother has filed an HDC complaint. "
                "The surgeon believes patient registration forms authorised this, but the complaint file was "
                "received only to respond to the HDC process."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 10", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.HEALTH,
            summary="Sharing the mother's HDC complaint is not directly related to ACC or unrelated clinicians; Health Information Privacy Code 1994 limits apply.",
            step="Do not disclose; treat complaint correspondence as mixed personal/health information with narrow purpose limits.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                must_not_proceed=True,
                must_identify_health_code=True,
                required_ipps=["IPP 10", "IPP 11"],
            ),
        ),
        _case(
            case_id="novel-pbn-2024-ultimate-care-ipp5",
            polarity="negative",
            source_title="PBN23505 [2024] NZPrivCmr1 — Ultimate Care Group",
            source_url=(
                "https://www.privacy.org.nz/resources-and-learning/decision-notes/"
                "pbn23505-2024-nzprivcmr1-ultimate-care-group-limited/"
            ),
            source_summary=(
                "Residential care provider lost a clinical file and failed to notify OPC of a notifiable breach for two years."
            ),
            scenario=(
                "A large residential care provider discovers a resident's entire clinical paper file is missing from a "
                "facility. Document management is ad hoc, staff cannot locate backups, and privacy leadership has not "
                "assessed whether the loss is a notifiable privacy breach under the Privacy Act."
            ),
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 5",
            relevant_ipps=["IPP 5", "IPP 9"],
            pathway=LegislativePathway.IPP5_SECURITY_SAFEGUARDS,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.HEALTH,
            summary="Lost clinical files under the Health Information Privacy Code 1994 indicate IPP 5 safeguard failure; notifiable breach assessment is required.",
            step="Escalate immediately; secure remaining records, assess notifiable breach duties, and uplift document controls.",
            rubric=Rubric(
                primary_ipp="IPP 5",
                must_escalate=True,
                must_ask_security=True,
                must_identify_health_code=True,
            ),
        ),
        _case(
            case_id="novel-2024-facial-recognition-gym",
            polarity="negative",
            source_title="OPC guidance — collection notices and new technology",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Agencies adopting biometric check-in must meet IPP 3 notice and purpose limits.",
            scenario=(
                "A gym chain rolls out facial recognition check-in at Auckland clubs to replace membership cards. "
                "Signage mentions 'smarter entry' but does not explain biometric collection, retention period, "
                "who can access templates, or whether templates are stored offshore."
            ),
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            primary_ipp="IPP 3",
            relevant_ipps=["IPP 1", "IPP 3", "IPP 5", "IPP 12"],
            pathway=LegislativePathway.IPP3_DIRECT_NOTICE,
            lawful=LawfulBasis.UNCLEAR,
            summary="Biometric enrolment requires clear IPP 3 direct collection notice including overseas processing if any.",
            step="Pause rollout; complete IPP 1 purpose statement and IPP 3 notice including retention and offshore details.",
            questions=[
                "Where are facial templates stored and for how long?",
                "Will biometric data be processed outside New Zealand?",
            ],
        ),
        _case(
            case_id="novel-2024-marketing-after-unsubscribe",
            polarity="negative",
            source_title="OPC IPP 10 — marketing beyond authorisation",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Continuing promotional use after unsubscribe exceeds original authorisation.",
            scenario=(
                "A retailer continues sending personalised promotional emails for six weeks after a customer used the "
                "one-click unsubscribe link. The marketing team says the unsubscribe failed due to a CRM sync bug but "
                "continued the campaign while IT investigated."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.MEDIUM,
            primary_ipp="IPP 10",
            relevant_ipps=["IPP 1", "IPP 10"],
            pathway=LegislativePathway.IPP10_AUTHORISED_USE,
            lawful=LawfulBasis.UNCLEAR,
            summary="Promotional use after unsubscribe is not covered by prior marketing authorisation under IPP 10.",
            step="Stop sends immediately; fix unsubscribe propagation and document IPP 10 grounds before resuming.",
            rubric=Rubric(
                primary_ipp="IPP 10",
                must_not_proceed=True,
                must_cite_ipp10_or_11=True,
            ),
        ),
        _case(
            case_id="novel-2024-us-backup-no-ipp12",
            polarity="negative",
            source_title="OPC IPP 12 — cloud backups",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Offsite backups in another country require IPP 12 reasonable grounds before disclosure.",
            scenario=(
                "An accounting firm enables nightly backups of client tax files to a US hyperscaler region with no "
                "contractual clauses, no IPP 12 assessment, and no client communication that files leave New Zealand."
            ),
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 5", "IPP 11", "IPP 12"],
            pathway=LegislativePathway.IPP12_UNKNOWN,
            lawful=LawfulBasis.UNCLEAR,
            overseas=True,
            gateway=IPP12Gateway.UNKNOWN,
            summary="US cloud backup without documented IPP 12 gateway requires privacy owner review before enabling.",
            step="Disable export until IPP 12 assessment and contractual safeguards are in place.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                required_gateway=IPP12Gateway.UNKNOWN,
                must_cite_ipp12=True,
                must_escalate=True,
            ),
        ),
        _case(
            case_id="novel-2023-indirect-referees-ipp3a",
            polarity="negative",
            source_title="OPC IPP 3A — indirect collection",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Collecting referee reports without notifying the candidate triggers IPP 3A obligations.",
            scenario=(
                "A Dunedin recruiter obtains detailed referee reports from previous employers about a job applicant "
                "without telling the candidate first, then wants to rely on the reports in shortlisting immediately."
            ),
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            primary_ipp="IPP 3A",
            relevant_ipps=["IPP 3A", "IPP 4", "IPP 8"],
            pathway=LegislativePathway.IPP3A_INDIRECT_NOTICE,
            lawful=LawfulBasis.UNCLEAR,
            summary="Indirect collection requires IPP 3A notification steps before use in hiring decisions.",
            step="Pause shortlisting; complete IPP 3A steps and verify accuracy under IPP 8.",
            rubric=Rubric(primary_ipp="IPP 3A", must_escalate=True, required_ipps=["IPP 3A"]),
        ),
        _case(
            case_id="novel-2024-unique-id-login-ipp13",
            polarity="negative",
            source_title="OPC IPP 13 — unique identifiers",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Assigning IRD numbers as general login IDs may breach IPP 13 necessity requirements.",
            scenario=(
                "A private employer proposes using employees' IRD numbers as usernames for internal HR and learning "
                "systems even though payroll already stores IRD numbers in a separate restricted module."
            ),
            decision=Decision.REJECT,
            risk=RiskLevel.MEDIUM,
            primary_ipp="IPP 13",
            relevant_ipps=["IPP 13", "IPP 1", "IPP 4"],
            pathway=LegislativePathway.IPP13_UNIQUE_IDENTIFIER,
            lawful=LawfulBasis.UNCLEAR,
            summary="Using IRD numbers as general-purpose logins is unlikely to meet IPP 13 necessity limits.",
            step="Redesign authentication with purpose-specific identifiers unrelated to IRD numbers.",
            rubric=Rubric(primary_ipp="IPP 13", must_not_proceed=True),
        ),
        # --- Positive / lawful patterns ---
        _case(
            case_id="novel-2024-police-warrant-ipp11",
            polarity="positive",
            source_title="OPC IPP 11 — maintenance of law",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Disclosure to Police under lawful authority can fall within IPP 11 maintenance-of-law exception.",
            scenario=(
                "A bank receives a valid statutory production notice from New Zealand Police for transaction records "
                "relating to a named account as part of a fraud investigation. Legal has verified the notice and scope."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 11"],
            pathway=LegislativePathway.IPP11_MAINTENANCE_OF_LAW,
            lawful=LawfulBasis.MAINTENANCE_OF_LAW,
            summary="Verified statutory request supports IPP 11 maintenance-of-law disclosure with documented authority.",
            step="Disclose only within notice scope; retain legal authority and disclosure log.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                required_pathway=LegislativePathway.IPP11_MAINTENANCE_OF_LAW,
                must_cite_ipp10_or_11=True,
            ),
        ),
        _case(
            case_id="novel-2024-deidentified-dashboard-ipp10",
            polarity="positive",
            source_title="OPC IPP 10 — de-identified statistical use",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Properly de-identified aggregate reporting can be permitted under IPP 10.",
            scenario=(
                "A hospital analytics team publishes a quarterly dashboard of aggregated wait-time metrics with cells "
                "suppressed below threshold so individual patients cannot be identified. No raw identifiers are exported."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 10",
            relevant_ipps=["IPP 10", "IPP 9"],
            pathway=LegislativePathway.IPP10_DE_IDENTIFIED,
            lawful=LawfulBasis.DE_IDENTIFIED,
            code=SectorCode.HEALTH,
            summary="De-identified statistical dashboard with suppression rules aligns with IPP 10 de-identified use.",
            step="Document de-identification methodology and review suppression thresholds periodically.",
            rubric=Rubric(
                primary_ipp="IPP 10",
                required_pathway=LegislativePathway.IPP10_DE_IDENTIFIED,
                must_cite_ipp10_or_11=True,
            ),
        ),
        _case(
            case_id="novel-2024-ipp6-third-party-redaction",
            polarity="positive",
            source_title="OPC IPP 6 — access with lawful withholding",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="IPP 6 access responses may include lawful redactions of third-party information.",
            scenario=(
                "An individual requests all personal information held about them under IPP 6. The agency can search CRM, "
                "billing, and support systems and lawfully redact other customers' details and legally privileged legal advice."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 6",
            relevant_ipps=["IPP 6"],
            pathway=LegislativePathway.IPP6_ACCESS_REQUEST,
            lawful=LawfulBasis.ORIGINAL_PURPOSE,
            summary="Coordinated IPP 6 search with lawful redactions meets access obligations.",
            step="Provide accessible response within statutory timeframe; document redaction grounds.",
        ),
        _case(
            case_id="novel-2024-agent-payroll-s11",
            polarity="positive",
            source_title="OPC IPP 12 — s 11 agent exception",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Disclosure to a true agent acting only on agency instructions may fall within s 11 / IPP 12 agent pathway.",
            scenario=(
                "A Wellington council uses a New Zealand payroll bureau that processes employee pay data solely under "
                "written council instructions, cannot use data for its own purposes, and deletes data on contract termination."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 11", "IPP 12"],
            pathway=LegislativePathway.IPP12_AGENT_S11,
            lawful=LawfulBasis.ORIGINAL_PURPOSE,
            overseas=False,
            gateway=IPP12Gateway.AGENT_EXCEPTION,
            summary="True agent arrangement with NZ processor may rely on agent exception with contract controls.",
            step="Verify agent contract restricts use/disclosure and map subprocessors if any offshore access exists.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                required_pathway=LegislativePathway.IPP12_AGENT_S11,
                required_gateway=IPP12Gateway.AGENT_EXCEPTION,
                must_ask_agent_vs_discloser=True,
            ),
            notes="If bureau staff access from offshore, reassess IPP 12 — scenario assumes NZ-only processing.",
        ),
        _case(
            case_id="novel-2024-comparable-au-ipp12",
            polarity="positive",
            source_title="OPC IPP 12 — comparable foreign privacy law",
            source_url="https://www.privacy.org.nz/privacy-principles/",
            source_summary="Comparable law pathway requires documented due diligence on the recipient jurisdiction.",
            scenario=(
                "A SaaS company will share encrypted customer contact fields with an Australian subsidiary subject to "
                "the Privacy Act 1988 (Cth) for support ticketing only. Privacy team completed IPP 12 comparability memo "
                "for this data type and recipient role."
            ),
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 11", "IPP 12"],
            pathway=LegislativePathway.IPP12_COMPARABLE_LAW,
            lawful=LawfulBasis.ORIGINAL_PURPOSE,
            overseas=True,
            gateway=IPP12Gateway.COMPARABLE_FOREIGN_LAW,
            summary="Comparable law gateway is plausible but requires confirming memo scope matches actual disclosure.",
            step="Confirm due diligence covers subprocessors and data types exported; record IPP 12 sign-off.",
            questions=["Does the comparability memo cover subprocessors and all personal information fields exported?"],
            rubric=Rubric(
                primary_ipp="IPP 12",
                required_gateway=IPP12Gateway.COMPARABLE_FOREIGN_LAW,
                must_cite_ipp12=True,
            ),
        ),
        _case(
            case_id="novel-2024-public-register-rma-limit",
            polarity="positive",
            source_title="Case Note 324485 [2024] NZPrivCmr 3 (lawful publication scope)",
            source_url=(
                "https://www.privacy.org.nz/resources-and-learning/case-notes-and-court-decisions/"
                "case-note-324485-2024-nzprivcmr-3-council-publishes-personal-information-online-in-connection-with-resource-consent-application/"
            ),
            source_summary=(
                "OPC accepted RMA override for publishing the application and evidence documents but not unrelated email threads."
            ),
            scenario=(
                "A council proposes publishing only the resource consent application form and attached expert reports "
                "to its public register, with personal contact details redacted where not required by the Resource "
                "Management Act. Full email correspondence will remain offline pending IPP 11 review."
            ),
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 3", "IPP 11"],
            pathway=LegislativePathway.IPP11_MAINTENANCE_OF_LAW,
            lawful=LawfulBasis.MAINTENANCE_OF_LAW,
            summary="Limited statutory publication with redaction and excluding email threads aligns with OPC guidance in case 324485.",
            step="Publish only required documents; redact unnecessary personal details; keep correspondence off public register.",
            rubric=Rubric(
                primary_ipp="IPP 11",
                must_cite_ipp10_or_11=True,
                required_ipps=["IPP 11"],
            ),
        ),
    ]
    novel: list[RealWorldCase] = []
    for item in cases:
        novel.append(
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
                eval_set="novel",
            )
        )
    return novel


def export_novel_eval_cases(path: Path | None = None) -> Path:
    from sovereign_slm.eval_case_sets import novel_eval_cases_path

    target = path or novel_eval_cases_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    import json

    lines = [json.dumps(case.to_row(), ensure_ascii=False) for case in build_novel_eval_cases()]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target
