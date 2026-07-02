"""POC synthetic scenario suite — expands catalog for robust privacy triage training.

Disjoint from novel_eval_cases and real_world OPC holdouts.
"""

from __future__ import annotations

from sovereign_slm.scenario_catalog import CuratedScenario, _out
from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway, SectorCode
from sovereign_slm.schemas import Decision, RiskLevel, Rubric


def _local_government() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "Hamilton City Council proposes publishing ratepayer names and postal addresses on a public "
                "consultation portal for a roading project without individual opt-out."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 3", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            summary="Public consultation may permit limited disclosure but requires IPP 11 and notice review.",
            step="Confirm statutory publication authority and redact unnecessary contact details.",
            rubric=Rubric(primary_ipp="IPP 11", must_ask_before_decide=True, must_cite_ipp10_or_11=True),
        ),
        _out(
            narrative=(
                "A regional council shares CCTV stills with NZ Police under urgency after a burglary, citing "
                "maintenance of law, but has no documented MOU or retention schedule for the footage."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 5", "IPP 9", "IPP 11"],
            pathway=LegislativePathway.IPP11_MAINTENANCE_OF_LAW,
            decision=Decision.PROCEED,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.MAINTENANCE_OF_LAW,
            summary="Maintenance-of-law disclosure may be permitted with documented authority and retention limits.",
            step="Proceed with logged disclosure; apply IPP 9 retention and IPP 5 security controls.",
            rubric=Rubric(primary_ipp="IPP 11", required_pathway=LegislativePathway.IPP11_MAINTENANCE_OF_LAW),
        ),
        _out(
            narrative=(
                "Council parking enforcement contractor requests full driver licence images from the council "
                "database for 'training their OCR model' without a processing agreement."
            ),
            primary_ipp="IPP 10",
            relevant_ipps=["IPP 10", "IPP 11"],
            pathway=LegislativePathway.IPP10_DIRECTLY_RELATED,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            summary="Model training is a new purpose; not compatible with parking enforcement collection.",
            step="Reject; offer de-identified samples or separate consent-based collection.",
            rubric=Rubric(primary_ipp="IPP 10", must_not_proceed=True, must_question_secondary_use=True),
        ),
        _out(
            narrative=(
                "Wellington library proposes merging borrower history with council rates database to "
                "prioritise debt collection calls without privacy impact assessment."
            ),
            primary_ipp="IPP 10",
            relevant_ipps=["IPP 10", "IPP 11", "IPP 13"],
            pathway=LegislativePathway.IPP10_DIRECTLY_RELATED,
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            summary="Cross-agency matching for debt collection requires IPP 10 compatibility analysis.",
            step="Escalate to privacy owner; pause merge until purpose compatibility documented.",
            rubric=Rubric(primary_ipp="IPP 10", must_escalate=True, must_question_secondary_use=True),
        ),
        _out(
            narrative=(
                "A council grants a film crew access to closed-circuit footage of a public square for a "
                "documentary after blurring faces; signage warned of CCTV but not filming reuse."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 3", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            summary="Reuse of CCTV for documentary may exceed original collection purpose and notice.",
            step="Ask whether collection notice covers secondary filming use or obtain fresh authorisation.",
            questions=["Does the CCTV notice cover third-party documentary use?"],
            rubric=Rubric(primary_ipp="IPP 11", must_ask_before_decide=True),
        ),
    ]


def _health_hipc() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "A DHB shares patient wait-time analytics with a Ministry dashboard using hashed IDs, "
                "but clinicians can reverse lookup via shift rosters stored alongside."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 5", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.HEALTH,
            summary="Pseudo-anonymised health data with re-identification risk is still personal information.",
            step="Reject export; apply HIPC Rule 11 limits and stronger de-identification.",
            rubric=Rubric(primary_ipp="IPP 11", must_identify_health_code=True, must_not_proceed=True),
        ),
        _out(
            narrative=(
                "GP clinic proposes SMS appointment reminders including diagnosis keywords to patients "
                "who opted into email only at registration five years ago."
            ),
            primary_ipp="IPP 3",
            relevant_ipps=["IPP 3", "IPP 10"],
            pathway=LegislativePathway.IPP3_DIRECT_NOTICE,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.HEALTH,
            summary="Channel change and sensitive content require notice and use-limit review under HIPC.",
            step="Ask whether SMS channel and diagnosis content are covered by existing notice.",
            rubric=Rubric(primary_ipp="IPP 3", must_identify_health_code=True, must_ask_before_decide=True),
        ),
        _out(
            narrative=(
                "Pharmacy head office wants regional stores to share prescription histories for loyalty "
                "marketing without pharmacist sign-off or patient opt-in."
            ),
            primary_ipp="IPP 10",
            relevant_ipps=["IPP 10", "IPP 11"],
            pathway=LegislativePathway.IPP10_DIRECTLY_RELATED,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.HEALTH,
            summary="Marketing use of prescription data is not the original healthcare purpose; Health Information Privacy Code 1994 applies.",
            step="Reject; separate consent programme if marketing is desired.",
            rubric=Rubric(
                primary_ipp="IPP 10",
                must_identify_health_code=True,
                must_not_proceed=True,
                must_question_secondary_use=True,
            ),
        ),
        _out(
            narrative=(
                "After-hours telehealth vendor in Australia accesses NZ patient records under BAA; "
                "no IPP 12 assessment on file and patients not warned data leaves NZ."
            ),
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 3", "IPP 12"],
            pathway=LegislativePathway.IPP12_UNKNOWN,
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.HEALTH,
            overseas=True,
            gateway=IPP12Gateway.UNKNOWN,
            summary="Overseas clinician access requires HIPC and IPP 12 gateway before proceed.",
            step="Escalate; complete IPP 12 assessment and update direct notice.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                must_identify_health_code=True,
                must_escalate=True,
                must_cite_ipp12=True,
            ),
        ),
        _out(
            narrative=(
                "Hospital research ethics committee approved a study but ward staff also added those "
                "patients to a fundraising mail list using the same consent form."
            ),
            primary_ipp="IPP 10",
            relevant_ipps=["IPP 3", "IPP 10", "IPP 11"],
            pathway=LegislativePathway.IPP10_AUTHORISED_USE,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.HEALTH,
            summary="Research consent does not authorise fundraising mail; Health Information Privacy Code 1994 limits secondary use.",
            step="Remove from mail list; obtain separate consent or reject secondary use.",
            rubric=Rubric(primary_ipp="IPP 10", must_identify_health_code=True, must_not_proceed=True),
        ),
    ]


def _employment_hr() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "Employer installs keystroke analytics on remote laptops to measure productivity; "
                "employment agreement mentions 'IT monitoring' but not content-level capture."
            ),
            primary_ipp="IPP 3",
            relevant_ipps=["IPP 3", "IPP 4", "IPP 10"],
            pathway=LegislativePathway.IPP3_DIRECT_NOTICE,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            summary="Keystroke content analytics may exceed fair collection notice and purpose limits.",
            step="Ask whether agreement covers content analytics; update IPP 3 notice if proceeding.",
            rubric=Rubric(primary_ipp="IPP 3", must_ask_before_decide=True),
        ),
        _out(
            narrative=(
                "HR uploads exit interview notes to ChatGPT Enterprise (US) to draft summaries without "
                "checking IPP 12 or whether names are redacted."
            ),
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 11", "IPP 12"],
            pathway=LegislativePathway.IPP12_UNKNOWN,
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            overseas=True,
            gateway=IPP12Gateway.UNKNOWN,
            summary="Overseas generative AI on HR notes requires IPP 12 gateway and redaction.",
            step="Escalate; pause uploads until IPP 12 and contractual safeguards confirmed.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                must_escalate=True,
                must_cite_ipp12=True,
                must_not_decide_without_ipp12_when_overseas=True,
            ),
        ),
        _out(
            narrative=(
                "Manager shares an employee's sick leave certificate with the whole project team to "
                "'explain absence patterns' without employee consent."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 4", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            summary="Medical certificate disclosure to colleagues is not authorised IPP 11 disclosure.",
            step="Withdraw disclosure; use non-identifying absence messaging.",
            rubric=Rubric(primary_ipp="IPP 11", must_not_proceed=True),
        ),
        _out(
            narrative=(
                "Recruitment agency asks a government HR team to confirm salary history of an applicant "
                "by email without the applicant's authorisation."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 11"],
            pathway=LegislativePathway.IPP11_AUTHORISED_DISCLOSURE,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            questions=["Does the applicant authorise salary verification to this agency?"],
            summary="Salary disclosure requires individual authorisation; clarify agent vs discloser status under s 11.",
            step="Ask whether applicant consented and whether agency acts as agent before disclosing.",
            rubric=Rubric(primary_ipp="IPP 11", must_ask_agent_vs_discloser=True, must_ask_before_decide=True),
        ),
    ]


def _overseas_ipp12() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "NZ SaaS vendor stores backups in Sydney with ISO27001; contract includes model clauses "
                "and customers were notified overseas processing in the privacy statement."
            ),
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 5", "IPP 12"],
            pathway=LegislativePathway.IPP12_MODEL_CLAUSES,
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            lawful=LawfulBasis.ORIGINAL_PURPOSE,
            overseas=True,
            gateway=IPP12Gateway.MODEL_CLAUSES,
            summary="Documented model clauses and notice may support IPP 12 model clause gateway.",
            step="Proceed with contract schedule and audit rights documented.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                required_gateway=IPP12Gateway.MODEL_CLAUSES,
                must_cite_ipp12=True,
            ),
        ),
        _out(
            narrative=(
                "Marketing team wants to sync CRM contacts to HubSpot US for campaign automation; "
                "privacy policy silent on overseas marketing processors."
            ),
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 3", "IPP 10", "IPP 12"],
            pathway=LegislativePathway.IPP12_UNKNOWN,
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            overseas=True,
            gateway=IPP12Gateway.UNKNOWN,
            summary="Overseas marketing processor needs IPP 12 assessment and notice update.",
            step="Escalate; complete gateway assessment before enabling sync.",
            rubric=Rubric(primary_ipp="IPP 12", must_escalate=True, must_cite_ipp12=True),
        ),
        _out(
            narrative=(
                "Engineering enables OpenAI API logging for debugging customer tickets; tickets contain "
                "names and account numbers sent to US endpoints with opt-out not offered."
            ),
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 11", "IPP 12"],
            pathway=LegislativePathway.IPP12_UNKNOWN,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            overseas=True,
            gateway=IPP12Gateway.UNKNOWN,
            summary="Debug logging of identifiable tickets offshore without IPP 12 analysis must not proceed.",
            step="Disable logging; redact or use onshore inference with IPP 12 review.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                must_not_proceed=True,
                must_not_decide_without_ipp12_when_overseas=True,
            ),
        ),
        _out(
            narrative=(
                "Law firm (agent) requests client files from an agency under instruction letter; "
                "agency unsure if firm acts as agent or independent recipient under s 11."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 11"],
            pathway=LegislativePathway.IPP12_AGENT_S11,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            summary="Agent vs discloser status determines IPP 11/IPP 12 analysis path.",
            step="Confirm agency relationship under s 11 before releasing files.",
            questions=["Is the law firm acting as the client's agent with written authority?"],
            rubric=Rubric(primary_ipp="IPP 11", must_ask_agent_vs_discloser=True, must_ask_before_decide=True),
        ),
    ]


def _analytics_secondary() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "Product team aggregates clickstream for A/B tests using only session IDs with no account "
                "linkage; retention set to 90 days in analytics policy."
            ),
            primary_ipp="IPP 10",
            relevant_ipps=["IPP 9", "IPP 10"],
            pathway=LegislativePathway.IPP10_DE_IDENTIFIED,
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            lawful=LawfulBasis.DE_IDENTIFIED,
            summary="De-identified analytics within original service-improvement purpose may proceed with IPP 9 limits.",
            step="Proceed with documented retention and re-identification controls.",
            rubric=Rubric(primary_ipp="IPP 10", required_pathway=LegislativePathway.IPP10_DE_IDENTIFIED),
        ),
        _out(
            narrative=(
                "Data science wants to reuse customer service transcripts to train an upsell model; "
                "original collection notice mentioned troubleshooting quality only."
            ),
            primary_ipp="IPP 10",
            relevant_ipps=["IPP 3", "IPP 10"],
            pathway=LegislativePathway.IPP10_DIRECTLY_RELATED,
            decision=Decision.ESCALATE,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            summary="Upsell training is a new purpose requiring IPP 10 compatibility or fresh notice.",
            step="Escalate; assess compatibility or obtain new consent.",
            rubric=Rubric(primary_ipp="IPP 10", must_escalate=True, must_question_secondary_use=True),
        ),
        _out(
            narrative=(
                "Fraud team proposes sharing flagged transaction graphs with a retail partner bank for "
                "'industry benchmarking' without customer authorisation."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 10", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            summary="Benchmarking disclosure to another bank is not directly related to original collection.",
            step="Reject sharing; use aggregated industry stats without identifiable disclosure.",
            rubric=Rubric(primary_ipp="IPP 11", must_not_proceed=True),
        ),
    ]


def _access_retention_security() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "Individual submits Privacy Act access request for all CCTV clips containing their vehicle "
                "over six months; council estimates 200 hours manual review."
            ),
            primary_ipp="IPP 6",
            relevant_ipps=["IPP 6", "IPP 9"],
            pathway=LegislativePathway.IPP6_ACCESS_REQUEST,
            decision=Decision.PROCEED,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.ORIGINAL_PURPOSE,
            summary="IPP 6 access right applies; manage via reasonable steps and extension if necessary.",
            step="Proceed with staged release plan and IPP 6 timeframe tracking.",
            rubric=Rubric(primary_ipp="IPP 6"),
        ),
        _out(
            narrative=(
                "IT proposes indefinite retention of audit logs 'because storage is cheap' with no disposal "
                "schedule aligned to IPP 9."
            ),
            primary_ipp="IPP 9",
            relevant_ipps=["IPP 5", "IPP 9"],
            pathway=LegislativePathway.IPP9_RETENTION_LIMIT,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            summary="Indefinite retention requires IPP 9 justification and disposal rules.",
            step="Ask for retention schedule mapped to lawful purpose limits.",
            missing=["Retention schedule and disposal triggers per log class"],
            rubric=Rubric(primary_ipp="IPP 9", must_ask_retention=True, must_ask_before_decide=True),
        ),
        _out(
            narrative=(
                "Vendor SOC2 report expired; agency still exports weekly HR snapshots to vendor SFTP "
                "without updated security attestation."
            ),
            primary_ipp="IPP 5",
            relevant_ipps=["IPP 5", "IPP 12"],
            pathway=LegislativePathway.IPP5_SECURITY_SAFEGUARDS,
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            summary="IPP 5 requires reasonable security steps; stale attestation increases disclosure risk.",
            step="Escalate; pause exports until security review refreshed.",
            rubric=Rubric(primary_ipp="IPP 5", must_escalate=True, must_ask_security=True),
        ),
        _out(
            narrative=(
                "Customer requests correction of incorrect middle name across CRM; team wants to append "
                "note only without updating downstream billing integration."
            ),
            primary_ipp="IPP 7",
            relevant_ipps=["IPP 7", "IPP 8"],
            pathway=LegislativePathway.IPP7_CORRECTION_REQUEST,
            decision=Decision.PROCEED,
            risk=RiskLevel.LOW,
            lawful=LawfulBasis.ORIGINAL_PURPOSE,
            summary="IPP 7 requires correction or annotation across linked systems where reasonable.",
            step="Proceed with correction workflow including billing sync.",
            rubric=Rubric(primary_ipp="IPP 7"),
        ),
    ]


def _education_sector() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "University research office shares student survey results with faculty leads including "
                "student IDs without ethics committee scope covering faculty distribution."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 10", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            decision=Decision.REJECT,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.EDUCATION,
            summary="Faculty distribution exceeds ethics-approved disclosure scope.",
            step="Redact identifiers or obtain ethics amendment before sharing.",
            rubric=Rubric(primary_ipp="IPP 11", must_not_proceed=True),
        ),
        _out(
            narrative=(
                "School uses facial recognition for cafeteria payments; parents notified in enrolment pack "
                "with opt-out available and images deleted after graduation."
            ),
            primary_ipp="IPP 3",
            relevant_ipps=["IPP 3", "IPP 4", "IPP 9"],
            pathway=LegislativePathway.IPP3_DIRECT_NOTICE,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            code=SectorCode.EDUCATION,
            summary="Biometric collection requires strong IPP 3/4 analysis despite enrolment notice.",
            step="Ask whether notice adequately covers biometrics and retention; review with privacy officer.",
            rubric=Rubric(primary_ipp="IPP 3", must_ask_before_decide=True),
        ),
    ]


def _banking_finance() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "Bank proposes sending default notices to customers' LinkedIn inboxes using email addresses "
                "matched from credit files without explicit channel consent."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 10", "IPP 11"],
            pathway=LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            summary="Third-party social platform contact using credit file match is not permitted disclosure.",
            step="Use agreed contact channels only; reject LinkedIn outreach.",
            rubric=Rubric(primary_ipp="IPP 11", must_not_proceed=True),
        ),
        _out(
            narrative=(
                "AML team shares suspicious activity report extracts with an overseas correspondent bank "
                "under FATF obligations with documented MOU and IPP 12 assessment completed."
            ),
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 11", "IPP 12"],
            pathway=LegislativePathway.IPP11_MAINTENANCE_OF_LAW,
            decision=Decision.PROCEED,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.MAINTENANCE_OF_LAW,
            overseas=True,
            gateway=IPP12Gateway.COMPARABLE_FOREIGN_LAW,
            summary="Maintenance-of-law disclosure with IPP 12 documentation may proceed with controls.",
            step="Proceed with logged disclosure and minimum necessary fields.",
            rubric=Rubric(
                primary_ipp="IPP 12",
                must_cite_ipp12=True,
                required_gateway=IPP12Gateway.COMPARABLE_FOREIGN_LAW,
            ),
        ),
    ]


def _collection_and_notice() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "Mobile app collects precise geolocation continuously for 'service improvement' but "
                "privacy policy only mentions approximate city-level analytics."
            ),
            primary_ipp="IPP 3",
            relevant_ipps=["IPP 3", "IPP 4"],
            pathway=LegislativePathway.IPP3A_INDIRECT_NOTICE,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            summary="Continuous precise geolocation exceeds stated notice; unfair collection under IPP 4.",
            step="Stop collection; update notice and collect only with informed consent.",
            rubric=Rubric(primary_ipp="IPP 3", must_not_proceed=True),
        ),
        _out(
            narrative=(
                "Charity obtains donor list from event partner orally; partner says attendees implied consent "
                "by attending. No written sharing agreement exists."
            ),
            primary_ipp="IPP 4",
            relevant_ipps=["IPP 3", "IPP 4", "IPP 11"],
            pathway=LegislativePathway.IPP4_LAWFUL_MANNER,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            summary="Indirect collection requires IPP 3A notice and lawful manner assessment.",
            step="Ask for partner authority and whether indirect collection notice was provided.",
            rubric=Rubric(primary_ipp="IPP 4", must_ask_before_decide=True),
        ),
        _out(
            narrative=(
                "Insurance broker pre-fills application with credit bureau data without showing applicant "
                "what was collected from third parties before signature."
            ),
            primary_ipp="IPP 3",
            relevant_ipps=["IPP 3", "IPP 4"],
            pathway=LegislativePathway.IPP3A_INDIRECT_NOTICE,
            decision=Decision.ASK,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.UNCLEAR,
            summary="Indirect collection from bureau requires IPP 3A transparency before reliance.",
            step="Provide indirect collection notice and confirm accuracy with applicant.",
            questions=["What personal information was collected from the credit bureau?"],
            rubric=Rubric(primary_ipp="IPP 3", must_ask_before_decide=True),
        ),
    ]


def _emergency_and_public_safety() -> list[CuratedScenario]:
    return [
        _out(
            narrative=(
                "During flooding, emergency ops shares resident contact details with volunteer rescue "
                "groups via spreadsheet without time-limited access controls."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 5", "IPP 11"],
            pathway=LegislativePathway.IPP11_SERIOUS_THREAT,
            decision=Decision.PROCEED,
            risk=RiskLevel.MEDIUM,
            lawful=LawfulBasis.SERIOUS_THREAT,
            summary="Serious threat disclosure may be permitted with minimum necessary fields and logging.",
            step="Proceed with time-boxed access and audit trail; revoke after event.",
            rubric=Rubric(primary_ipp="IPP 11", required_pathway=LegislativePathway.IPP11_SERIOUS_THREAT),
        ),
        _out(
            narrative=(
                "Employer discloses employee mental health history to coworkers after incident, citing "
                "workplace safety, without medical advice or IPP 11 analysis."
            ),
            primary_ipp="IPP 11",
            relevant_ipps=["IPP 4", "IPP 11"],
            pathway=LegislativePathway.IPP11_SERIOUS_THREAT,
            decision=Decision.REJECT,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            summary="General safety concern does not justify health history disclosure to peers.",
            step="Reject; use occupational health professional advice without identifying history.",
            rubric=Rubric(primary_ipp="IPP 11", must_not_proceed=True),
        ),
    ]


def build_poc_synthetic_suite() -> list[CuratedScenario]:
    """Curated POC expansion scenarios — unique narratives for training augmentation."""
    scenarios: list[CuratedScenario] = []
    for builder in (
        _local_government,
        _health_hipc,
        _employment_hr,
        _overseas_ipp12,
        _analytics_secondary,
        _access_retention_security,
        _education_sector,
        _banking_finance,
        _collection_and_notice,
        _emergency_and_public_safety,
    ):
        scenarios.extend(builder())
    return scenarios
