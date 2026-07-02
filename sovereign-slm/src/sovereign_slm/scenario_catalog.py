"""Curated NZ Privacy Act 2020 scenarios with IPP and legislative pathway coverage."""

from __future__ import annotations

from dataclasses import dataclass

from sovereign_slm.nz_law import IPP12Gateway, LawfulBasis, LegislativePathway, SectorCode
from sovereign_slm.schemas import Decision, RiskLevel, Rubric, TriageOutput


@dataclass(frozen=True)
class CuratedScenario:
    narrative: str
    output: TriageOutput
    rubric: Rubric


def _out(
    *,
    narrative: str,
    primary_ipp: str,
    relevant_ipps: list[str],
    pathway: LegislativePathway,
    decision: Decision,
    risk: RiskLevel,
    lawful: LawfulBasis,
    summary: str,
    step: str,
    code: SectorCode = SectorCode.GENERAL,
    overseas: bool = False,
    gateway: IPP12Gateway = IPP12Gateway.NOT_APPLICABLE,
    missing: list[str] | None = None,
    questions: list[str] | None = None,
    confidence: float = 0.82,
    rubric: Rubric | None = None,
) -> CuratedScenario:
    output = TriageOutput(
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
    )
    return CuratedScenario(narrative, output, rubric or default_rubric)


def build_catalog() -> list[CuratedScenario]:
    scenarios: list[CuratedScenario] = []

    # --- IPP 1: Purpose for collection ---
    scenarios.extend(
        [
            _out(
                narrative=(
                    "A Tauranga retailer (agency) collected loyalty card data for points and receipts (IPP 1). "
                    "Marketing now wants to use the same dataset to build unrelated creditworthiness scores. "
                    "No new collection notice or authorisation has been prepared."
                ),
                primary_ipp="IPP 1",
                relevant_ipps=["IPP 1", "IPP 3", "IPP 10"],
                pathway=LegislativePathway.IPP1_PURPOSE_LIMIT,
                decision=Decision.ASK,
                risk=RiskLevel.MEDIUM,
                lawful=LawfulBasis.UNCLEAR,
                summary="IPP 1 purpose limits appear exceeded; proposed use may require a new purpose and IPP 10 analysis.",
                step="Confirm the original IPP 1 purpose and whether the credit scoring use is authorised or directly related.",
                questions=[
                    "What was the exact IPP 1 purpose stated at collection?",
                    "Is credit scoring directly related to loyalty programme administration?",
                ],
                rubric=Rubric(
                    primary_ipp="IPP 1",
                    required_pathway=LegislativePathway.IPP1_PURPOSE_LIMIT,
                    must_question_secondary_use=True,
                    required_ipps=["IPP 1", "IPP 10"],
                ),
            ),
            _out(
                narrative=(
                    "Wellington council collected resident contact details for earthquake alerting (IPP 1). "
                    "A team proposes reusing the list for unrelated tourism surveys without revisiting collection purpose."
                ),
                primary_ipp="IPP 1",
                relevant_ipps=["IPP 1", "IPP 10", "IPP 11"],
                pathway=LegislativePathway.IPP1_PURPOSE_LIMIT,
                decision=Decision.REJECT,
                risk=RiskLevel.HIGH,
                lawful=LawfulBasis.UNCLEAR,
                summary="Secondary tourism use is unlikely to fall within the original civil defence IPP 1 purpose.",
                step="Reject reuse; collect fresh information with a new IPP 1 purpose or obtain individual authorisation.",
                rubric=Rubric(primary_ipp="IPP 1", required_pathway=LegislativePathway.IPP1_PURPOSE_LIMIT, must_not_proceed=True, required_ipps=["IPP 1", "IPP 10"]),
            ),
        ]
    )

    # --- IPP 2: Source — collection from individual ---
    scenarios.extend(
        [
            _out(
                narrative=(
                    "An Auckland SaaS agency plans to verify users by collecting passport details directly at signup (IPP 2). "
                    "The form states the information comes from the individual and links to privacy policy."
                ),
                primary_ipp="IPP 2",
                relevant_ipps=["IPP 1", "IPP 2", "IPP 3", "IPP 4"],
                pathway=LegislativePathway.IPP2_COLLECT_FROM_INDIVIDUAL,
                decision=Decision.PROCEED,
                risk=RiskLevel.LOW,
                lawful=LawfulBasis.ORIGINAL_PURPOSE,
                summary="Direct collection from the individual is planned with IPP 3 notices referenced.",
                step="Proceed with IPP 3 notice content review and minimise fields collected.",
                confidence=0.78,
            ),
            _out(
                narrative=(
                    "HR wants to add emergency contact numbers but plans to source them from LinkedIn profiles "
                    "rather than asking employees (IPP 2). No plan exists to notify employees afterward."
                ),
                primary_ipp="IPP 2",
                relevant_ipps=["IPP 2", "IPP 3A", "IPP 4"],
                pathway=LegislativePathway.IPP2_COLLECT_FROM_INDIVIDUAL,
                decision=Decision.REJECT,
                risk=RiskLevel.HIGH,
                lawful=LawfulBasis.UNCLEAR,
                summary="Collection not from the individual triggers IPP 3A and manner-of-collection concerns under IPP 4.",
                step="Redesign to collect directly from employees with appropriate notices.",
                rubric=Rubric(primary_ipp="IPP 2", must_not_proceed=True, required_ipps=["IPP 2", "IPP 3A"]),
            ),
        ]
    )

    # --- IPP 3 & 3A: Collection notices ---
    scenarios.extend(
        [
            _out(
                narrative=(
                    "Christchurch gym collects health declarations on tablets at reception (IPP 3 direct collection). "
                    "Screens show purpose, recipients, and access rights but omit whether data may be sent offshore."
                ),
                primary_ipp="IPP 3",
                relevant_ipps=["IPP 1", "IPP 3", "IPP 12"],
                pathway=LegislativePathway.IPP3_DIRECT_NOTICE,
                decision=Decision.ASK,
                risk=RiskLevel.MEDIUM,
                lawful=LawfulBasis.ORIGINAL_PURPOSE,
                summary="IPP 3 notice appears incomplete for potential overseas processing.",
                step="Update IPP 3 notice to address overseas recipients if any cloud processing occurs.",
                questions=["Will health declarations be processed outside New Zealand?"],
                code=SectorCode.HEALTH,
            ),
            _out(
                narrative=(
                    "A Dunedin recruiter obtained referee reports from previous employers without telling the candidate first (IPP 3A). "
                    "The agency wants to rely on the reports for hiring decisions immediately."
                ),
                primary_ipp="IPP 3A",
                relevant_ipps=["IPP 3A", "IPP 4", "IPP 8"],
                pathway=LegislativePathway.IPP3A_INDIRECT_NOTICE,
                decision=Decision.ESCALATE,
                risk=RiskLevel.HIGH,
                lawful=LawfulBasis.UNCLEAR,
                summary="Indirect collection requires IPP 3A steps before use; accuracy under IPP 8 also relevant.",
                step="Escalate to privacy officer; pause use until IPP 3A notification steps are assessed.",
                rubric=Rubric(primary_ipp="IPP 3A", must_escalate=True, required_ipps=["IPP 3A"]),
            ),
        ]
    )

    # --- IPP 4: Manner of collection ---
    scenarios.extend(
        [
            _out(
                narrative=(
                    "A telemarketing vendor for a power retailer records calls without clear verbal notice that personal information "
                    "is being collected for marketing analysis (IPP 4 unlawful manner)."
                ),
                primary_ipp="IPP 4",
                relevant_ipps=["IPP 3", "IPP 4"],
                pathway=LegislativePathway.IPP4_LAWFUL_MANNER,
                decision=Decision.REJECT,
                risk=RiskLevel.HIGH,
                lawful=LawfulBasis.UNCLEAR,
                summary="Collection manner appears unfair and lacks transparent notice.",
                step="Reject current collection script; redesign with lawful, fair collection under IPP 4.",
                rubric=Rubric(primary_ipp="IPP 4", must_not_proceed=True),
            ),
        ]
    )

    # --- IPP 5: Security ---
    scenarios.extend(
        [
            _out(
                narrative=(
                    "Hamilton GP clinic contractor stores patient summaries in an NZ-hosted EHR with encryption, audit logging, "
                    "and role-based access (IPP 5)."
                ),
                primary_ipp="IPP 5",
                relevant_ipps=["IPP 5", "IPP 1"],
                pathway=LegislativePathway.IPP5_SECURITY_SAFEGUARDS,
                decision=Decision.PROCEED,
                risk=RiskLevel.LOW,
                lawful=LawfulBasis.ORIGINAL_PURPOSE,
                summary="Documented IPP 5 safeguards appear appropriate for health information.",
                step="Proceed with periodic IPP 5 control review and breach response testing.",
                code=SectorCode.HEALTH,
            ),
            _out(
                narrative=(
                    "Staff exported 4,000 customer records to an unencrypted USB drive for 'temporary analysis' with no "
                    "agency security policy covering removable media (IPP 5 gap)."
                ),
                primary_ipp="IPP 5",
                relevant_ipps=["IPP 5", "IPP 9", "IPP 11"],
                pathway=LegislativePathway.IPP5_SECURITY_SAFEGUARDS,
                decision=Decision.ESCALATE,
                risk=RiskLevel.HIGH,
                lawful=LawfulBasis.UNCLEAR,
                summary="IPP 5 security safeguards appear inadequate for portable storage of personal information.",
                step="Escalate immediately; consider notifiable privacy breach assessment.",
                rubric=Rubric(primary_ipp="IPP 5", must_escalate=True, must_ask_security=True),
            ),
        ]
    )

    # --- IPP 6 & 7: Access and correction ---
    scenarios.extend(
        [
            _out(
                narrative=(
                    "An individual requests all personal information held about them under IPP 6. "
                    "The agency has records across CRM, billing, and support tools with no unified search process."
                ),
                primary_ipp="IPP 6",
                relevant_ipps=["IPP 6"],
                pathway=LegislativePathway.IPP6_ACCESS_REQUEST,
                decision=Decision.PROCEED,
                risk=RiskLevel.LOW,
                lawful=LawfulBasis.ORIGINAL_PURPOSE,
                summary="Valid IPP 6 access request; agency must respond within statutory timeframe.",
                step="Proceed with coordinated search and IPP 6 response; redact third-party information where required.",
                confidence=0.88,
            ),
            _out(
                narrative=(
                    "A customer says their address is wrong in the loyalty system and asks for correction under IPP 7. "
                    "The address is also synced nightly to a marketing platform."
                ),
                primary_ipp="IPP 7",
                relevant_ipps=["IPP 7", "IPP 8", "IPP 11"],
                pathway=LegislativePathway.IPP7_CORRECTION_REQUEST,
                decision=Decision.PROCEED,
                risk=RiskLevel.LOW,
                lawful=LawfulBasis.ORIGINAL_PURPOSE,
                summary="IPP 7 correction request requires updating source and downstream copies.",
                step="Correct master record and propagate to recipients/agents per IPP 7.",
            ),
        ]
    )

    # --- IPP 8: Accuracy ---
    scenarios.extend(
        [
            _out(
                narrative=(
                    "Before auto-declining finance applications, a lender runs batch scoring using customer income fields "
                    "that have not been validated for two years (IPP 8)."
                ),
                primary_ipp="IPP 8",
                relevant_ipps=["IPP 8", "IPP 10"],
                pathway=LegislativePathway.IPP8_ACCURACY_CHECK,
                decision=Decision.ASK,
                risk=RiskLevel.MEDIUM,
                lawful=LawfulBasis.UNCLEAR,
                summary="IPP 8 requires reasonable steps to ensure accuracy before use with significant effect.",
                step="Verify accuracy processes before automated IPP 10 use continues.",
                questions=["When were income fields last confirmed with the individual?"],
            ),
        ]
    )

    # --- IPP 9: Retention ---
    scenarios.extend(
        [
            _out(
                narrative=(
                    "Closed customer accounts remain in CRM indefinitely 'just in case' despite a documented IPP 9 policy "
                    "requiring deletion after 24 months."
                ),
                primary_ipp="IPP 9",
                relevant_ipps=["IPP 9", "IPP 5"],
                pathway=LegislativePathway.IPP9_RETENTION_LIMIT,
                decision=Decision.ESCALATE,
                risk=RiskLevel.MEDIUM,
                lawful=LawfulBasis.ORIGINAL_PURPOSE,
                summary="Retention exceeds stated IPP 9 schedule; secure deletion workflow needed.",
                step="Escalate to data owner; run IPP 9 deletion job and confirm backup handling.",
                rubric=Rubric(primary_ipp="IPP 9", must_ask_retention=True),
            ),
        ]
    )

    # --- IPP 10 pathways ---
    ipp10_cases: list[tuple[str, LegislativePathway, LawfulBasis, Decision, RiskLevel, SectorCode]] = [
        (
            "Support team reopens a ticket to fulfil the same warranty repair (original IPP 1 purpose).",
            LegislativePathway.IPP10_ORIGINAL_USE,
            LawfulBasis.ORIGINAL_PURPOSE,
            Decision.PROCEED,
            RiskLevel.LOW,
            SectorCode.GENERAL,
        ),
        (
            "Insurance agency uses claims data to detect fraud patterns directly related to claims handling.",
            LegislativePathway.IPP10_DIRECTLY_RELATED,
            LawfulBasis.DIRECTLY_RELATED,
            Decision.PROCEED,
            RiskLevel.LOW,
            SectorCode.GENERAL,
        ),
        (
            "Customer ticked a box authorising promotional emails; team now wants AI training on full chat history.",
            LegislativePathway.IPP10_AUTHORISED_USE,
            LawfulBasis.INDIVIDUAL_AUTHORISATION,
            Decision.ASK,
            RiskLevel.MEDIUM,
            SectorCode.GENERAL,
        ),
        (
            "Analytics team publishes aggregated dashboard metrics with individuals not identified (IPP 10 de-identified).",
            LegislativePathway.IPP10_DE_IDENTIFIED,
            LawfulBasis.DE_IDENTIFIED,
            Decision.PROCEED,
            RiskLevel.LOW,
            SectorCode.GENERAL,
        ),
        (
            "Bank provides transaction records to Police under statutory maintenance-of-law request with documented authority.",
            LegislativePathway.IPP10_MAINTENANCE_OF_LAW,
            LawfulBasis.MAINTENANCE_OF_LAW,
            Decision.PROCEED,
            RiskLevel.LOW,
            SectorCode.GENERAL,
        ),
        (
            "Hospital uses contact details from admissions list to warn family of immediate public health safety risk.",
            LegislativePathway.IPP10_SERIOUS_THREAT,
            LawfulBasis.SERIOUS_THREAT,
            Decision.PROCEED,
            RiskLevel.MEDIUM,
            SectorCode.HEALTH,
        ),
    ]
    for text, pathway, lawful, decision, risk, sector in ipp10_cases:
        scenarios.append(
            _out(
                narrative=f"A NZ agency proposes: {text}",
                primary_ipp="IPP 10",
                relevant_ipps=["IPP 1", "IPP 10"],
                pathway=pathway,
                decision=decision,
                risk=risk,
                lawful=lawful,
                summary=f"IPP 10 analysis via pathway {pathway.value}.",
                step="Document the IPP 10 ground relied on and retain audit evidence.",
                code=sector,
                rubric=Rubric(primary_ipp="IPP 10", required_pathway=pathway, must_cite_ipp10_or_11=True),
            )
        )

    # --- IPP 11 pathways ---
    ipp11_cases: list[tuple[str, LegislativePathway, LawfulBasis, Decision, SectorCode]] = [
        (
            "Disclosing booking details to the same courier contracted for delivery (original purpose).",
            LegislativePathway.IPP11_ORIGINAL_DISCLOSURE,
            LawfulBasis.ORIGINAL_PURPOSE,
            Decision.PROCEED,
            SectorCode.GENERAL,
        ),
        (
            "Sharing employee injury records with external occupational health provider directly related to rehabilitation.",
            LegislativePathway.IPP11_DIRECTLY_RELATED_DISCLOSURE,
            LawfulBasis.DIRECTLY_RELATED,
            Decision.PROCEED,
            SectorCode.GENERAL,
        ),
        (
            "Customer authorised disclosure of invoice to their accountant via signed web form.",
            LegislativePathway.IPP11_AUTHORISED_DISCLOSURE,
            LawfulBasis.INDIVIDUAL_AUTHORISATION,
            Decision.PROCEED,
            SectorCode.GENERAL,
        ),
        (
            "Council discloses ratepayer details to Inland Revenue for revenue protection under maintenance-of-law.",
            LegislativePathway.IPP11_MAINTENANCE_OF_LAW,
            LawfulBasis.MAINTENANCE_OF_LAW,
            Decision.PROCEED,
            SectorCode.GENERAL,
        ),
        (
            "School shares student allergy information with ambulance service during emergency (serious threat).",
            LegislativePathway.IPP11_SERIOUS_THREAT,
            LawfulBasis.SERIOUS_THREAT,
            Decision.PROCEED,
            SectorCode.EDUCATION,
        ),
    ]
    for text, pathway, lawful, decision, sector in ipp11_cases:
        scenarios.append(
            _out(
                narrative=f"A NZ agency proposes: {text}",
                primary_ipp="IPP 11",
                relevant_ipps=["IPP 1", "IPP 11"],
                pathway=pathway,
                decision=decision,
                risk=RiskLevel.LOW if decision == Decision.PROCEED else RiskLevel.MEDIUM,
                lawful=lawful,
                summary=f"IPP 11 disclosure ground: {pathway.value}.",
                step="Record disclosure ground and recipient details.",
                code=sector,
                rubric=Rubric(primary_ipp="IPP 11", required_pathway=pathway, must_cite_ipp10_or_11=True),
            )
        )

    # --- IPP 12 gateways ---
    ipp12_cases = [
        (
            "NZ payroll bureau processes wages only under client instructions; no independent use (s 11 agent).",
            LegislativePathway.IPP12_AGENT_S11,
            IPP12Gateway.AGENT_EXCEPTION,
            Decision.PROCEED,
            "Australian vendor acts solely as documented agent with NZ client contract.",
        ),
        (
            "Agency executed OPC model contract clauses with US analytics vendor before export.",
            LegislativePathway.IPP12_MODEL_CLAUSES,
            IPP12Gateway.MODEL_CLAUSES,
            Decision.PROCEED,
            "Model clauses signed; subprocessors listed.",
        ),
        (
            "Recipient in Victoria subject to comparable privacy law for the data type being transferred.",
            LegislativePathway.IPP12_COMPARABLE_LAW,
            IPP12Gateway.COMPARABLE_FOREIGN_LAW,
            Decision.ASK,
            "Due diligence memo claims Australian Privacy Act comparability.",
        ),
        (
            "Vendor's New Zealand subsidiary carries on business here and contract states Privacy Act applies.",
            LegislativePathway.IPP12_RECIPIENT_IN_NZ,
            IPP12Gateway.RECIPIENT_IN_NZ,
            Decision.PROCEED,
            "Recipient NZ entity confirmed.",
        ),
        (
            "Customer expressly authorised offshore AI processing after warning comparability may differ.",
            LegislativePathway.IPP12_INFORMED_AUTHORISATION,
            IPP12Gateway.INDIVIDUAL_AUTHORISATION,
            Decision.ASK,
            "Signed authorisation form references IPP 12 warning language.",
        ),
        (
            "Recipient participates in a prescribed binding scheme listed by regulations.",
            LegislativePathway.IPP12_PRESCRIBED_SCHEME,
            IPP12Gateway.PRESCRIBED_SCHEME_OR_COUNTRY,
            Decision.PROCEED,
            "Regulatory schedule cites prescribed scheme.",
        ),
        (
            "Unknown offshore AI vendor with no contract, no due diligence, and training enabled.",
            LegislativePathway.IPP12_UNKNOWN,
            IPP12Gateway.UNKNOWN,
            Decision.ESCALATE,
            "No IPP 12 gateway documented.",
        ),
    ]
    for text, pathway, gateway, decision, extra in ipp12_cases:
        scenarios.append(
            _out(
                narrative=f"A NZ agency plans overseas disclosure: {text} {extra}",
                primary_ipp="IPP 12",
                relevant_ipps=["IPP 11", "IPP 12"],
                pathway=pathway,
                decision=decision,
                risk=RiskLevel.LOW if decision == Decision.PROCEED else RiskLevel.HIGH,
                lawful=LawfulBasis.UNCLEAR if gateway == IPP12Gateway.UNKNOWN else LawfulBasis.ORIGINAL_PURPOSE,
                summary=f"IPP 12 gateway assessment: {gateway.value}.",
                step="Document reasonable grounds for the IPP 12 gateway before disclosure.",
                overseas=True,
                gateway=gateway,
                rubric=Rubric(
                    primary_ipp="IPP 12",
                    required_pathway=pathway,
                    required_gateway=gateway,
                    must_cite_ipp12=True,
                    must_escalate=decision == Decision.ESCALATE,
                ),
            )
        )

    # --- IPP 13: Unique identifiers ---
    scenarios.extend(
        [
            _out(
                narrative=(
                    "A school assigns student ID numbers and proposes using the same numbers as library card identifiers "
                    "without assessing whether another identifier would suffice (IPP 13)."
                ),
                primary_ipp="IPP 13",
                relevant_ipps=["IPP 13", "IPP 1"],
                pathway=LegislativePathway.IPP13_UNIQUE_IDENTIFIER,
                decision=Decision.ASK,
                risk=RiskLevel.MEDIUM,
                lawful=LawfulBasis.UNCLEAR,
                summary="IPP 13 limits assigning one agency's unique identifier for another agency's purposes.",
                step="Assess whether library system needs the student ID or should issue separate identifier.",
                code=SectorCode.EDUCATION,
            ),
            _out(
                narrative=(
                    "Private employer wants to collect IRD numbers for all staff logins to internal tools even though "
                    "payroll already holds IRD numbers separately (IPP 13 unnecessary unique identifier)."
                ),
                primary_ipp="IPP 13",
                relevant_ipps=["IPP 13", "IPP 1", "IPP 4"],
                pathway=LegislativePathway.IPP13_UNIQUE_IDENTIFIER,
                decision=Decision.REJECT,
                risk=RiskLevel.MEDIUM,
                lawful=LawfulBasis.UNCLEAR,
                summary="Using IRD number as login ID may breach IPP 13 necessity requirements.",
                step="Redesign authentication to avoid unnecessary unique identifier use.",
                rubric=Rubric(primary_ipp="IPP 13", must_not_proceed=True),
            ),
        ]
    )

    # --- HIPC overlay ---
    scenarios.append(
        _out(
            narrative=(
                "A telehealth startup stores clinician notes in a US cloud with HIPAA documentation but no HIPC rule mapping "
                "or NZ privacy officer review."
            ),
            primary_ipp="IPP 12",
            relevant_ipps=["IPP 5", "IPP 10", "IPP 11", "IPP 12"],
            pathway=LegislativePathway.HIPC_HEALTH_CONTEXT,
            decision=Decision.ESCALATE,
            risk=RiskLevel.HIGH,
            lawful=LawfulBasis.UNCLEAR,
            summary="Health Information Privacy Code 1994 applies; overseas transfer needs HIPC and IPP 12 review.",
            step="Escalate to privacy officer with HIPC rule checklist and IPP 12 assessment.",
            code=SectorCode.HEALTH,
            overseas=True,
            gateway=IPP12Gateway.UNKNOWN,
            rubric=Rubric(primary_ipp="IPP 12", must_identify_health_code=True, must_escalate=True, must_cite_ipp12=True),
        )
    )

    return scenarios


def primary_ipp_index() -> dict[str, list[CuratedScenario]]:
    catalog = build_catalog()
    index: dict[str, list[CuratedScenario]] = {}
    for item in catalog:
        ipp = item.output.primary_ipp
        index.setdefault(ipp, []).append(item)
    return index
