"""NZ Privacy Act 2020 reference constants for synthetic triage data.

This module encodes decision-support scaffolding aligned to OPC guidance.
It is not legal advice and does not replace qualified privacy review.
"""

from __future__ import annotations

from enum import Enum

# Primary source: Privacy Act 2020 Information Privacy Principles (IPPs)
# https://www.privacy.org.nz/privacy-principles/

ALL_IPPS: list[str] = [
    "IPP 1",
    "IPP 2",
    "IPP 3",
    "IPP 3A",
    "IPP 4",
    "IPP 5",
    "IPP 6",
    "IPP 7",
    "IPP 8",
    "IPP 9",
    "IPP 10",
    "IPP 11",
    "IPP 12",
    "IPP 13",
]

IPP_LABELS: dict[str, str] = {
    "IPP 1": "Purpose for collection",
    "IPP 2": "Source of information — collection from the individual",
    "IPP 3": "What to tell the individual when collecting directly",
    "IPP 3A": "What to tell the individual when collecting indirectly",
    "IPP 4": "Manner of collection",
    "IPP 5": "Storage and security of information",
    "IPP 6": "Providing people access to their information",
    "IPP 7": "Correction of personal information",
    "IPP 8": "Ensure accuracy before using information",
    "IPP 9": "Limits on retention of personal information",
    "IPP 10": "Limits on use of personal information",
    "IPP 11": "Limits on disclosure of personal information",
    "IPP 12": "Disclosure outside New Zealand",
    "IPP 13": "Unique identifiers",
}


class IPP12Gateway(str, Enum):
    NOT_APPLICABLE = "not_applicable"
    UNKNOWN = "unknown_needs_assessment"
    AGENT_EXCEPTION = "agent_exception_section_11"
    MODEL_CLAUSES = "contractual_comparable_safeguards"
    COMPARABLE_FOREIGN_LAW = "comparable_foreign_privacy_law"
    RECIPIENT_IN_NZ = "recipient_carries_on_business_in_nz"
    INDIVIDUAL_AUTHORISATION = "individual_authorisation_after_informed_warning"
    PRESCRIBED_SCHEME_OR_COUNTRY = "prescribed_binding_scheme_or_country"


class LawfulBasis(str, Enum):
    ORIGINAL_PURPOSE = "original_collection_purpose"
    DIRECTLY_RELATED = "directly_related_purpose"
    INDIVIDUAL_AUTHORISATION = "individual_authorisation"
    DE_IDENTIFIED = "de_identified_or_statistical_use"
    MAINTENANCE_OF_LAW = "maintenance_of_law"
    SERIOUS_THREAT = "serious_threat_to_health_or_safety"
    PUBLICLY_AVAILABLE = "publicly_available_publication"
    SALE_OF_BUSINESS = "sale_or_disposition_of_business"
    UNCLEAR = "lawful_basis_unclear"


class LegislativePathway(str, Enum):
    """Named Privacy Act 2020 analysis pathway for training labels."""

    IPP1_PURPOSE_LIMIT = "ipp1_purpose_for_collection"
    IPP2_COLLECT_FROM_INDIVIDUAL = "ipp2_collection_from_individual"
    IPP3_DIRECT_NOTICE = "ipp3_direct_collection_notice"
    IPP3A_INDIRECT_NOTICE = "ipp3a_indirect_collection_notice"
    IPP4_LAWFUL_MANNER = "ipp4_lawful_manner_of_collection"
    IPP5_SECURITY_SAFEGUARDS = "ipp5_storage_and_security"
    IPP6_ACCESS_REQUEST = "ipp6_access_request"
    IPP7_CORRECTION_REQUEST = "ipp7_correction_request"
    IPP8_ACCURACY_CHECK = "ipp8_accuracy_before_use"
    IPP9_RETENTION_LIMIT = "ipp9_retention_limit"
    IPP10_ORIGINAL_USE = "ipp10_original_purpose_use"
    IPP10_DIRECTLY_RELATED = "ipp10_directly_related_use"
    IPP10_AUTHORISED_USE = "ipp10_individual_authorisation_use"
    IPP10_DE_IDENTIFIED = "ipp10_de_identified_or_statistical_use"
    IPP10_MAINTENANCE_OF_LAW = "ipp10_maintenance_of_law_use"
    IPP10_SERIOUS_THREAT = "ipp10_serious_threat_use"
    IPP11_ORIGINAL_DISCLOSURE = "ipp11_original_purpose_disclosure"
    IPP11_DIRECTLY_RELATED_DISCLOSURE = "ipp11_directly_related_disclosure"
    IPP11_AUTHORISED_DISCLOSURE = "ipp11_individual_authorisation_disclosure"
    IPP11_MAINTENANCE_OF_LAW = "ipp11_maintenance_of_law_disclosure"
    IPP11_SERIOUS_THREAT = "ipp11_serious_threat_disclosure"
    IPP12_AGENT_S11 = "ipp12_agent_exception_section_11"
    IPP12_MODEL_CLAUSES = "ipp12_model_contract_clauses"
    IPP12_COMPARABLE_LAW = "ipp12_comparable_foreign_privacy_law"
    IPP12_RECIPIENT_IN_NZ = "ipp12_recipient_carries_on_business_in_nz"
    IPP12_INFORMED_AUTHORISATION = "ipp12_individual_authorisation_after_warning"
    IPP12_PRESCRIBED_SCHEME = "ipp12_prescribed_binding_scheme_or_country"
    IPP12_UNKNOWN = "ipp12_unknown_needs_assessment"
    IPP13_UNIQUE_IDENTIFIER = "ipp13_unique_identifier_assignment"
    HIPC_HEALTH_CONTEXT = "health_information_privacy_code_1994"


class SectorCode(str, Enum):
    GENERAL = "Privacy Act 2020"
    HEALTH = "Health Information Privacy Code 1994"
    EDUCATION = "Education sector — Privacy Act 2020 with heightened care for children"


SYSTEM_PROMPT = """You are a local Privacy Act 2020 triage assistant for New Zealand agencies.

An "agency" means an organisation or business subject to the Privacy Act 2020.

Your job is decision support only — not legal advice. For each scenario:
1. Identify the most relevant Information Privacy Principles (IPPs 1–13, including IPP 3A).
2. Name the legislative pathway (IPP 10/11 use or disclosure ground, or IPP 12 overseas gateway).
3. Check whether the proposed use or disclosure fits the original purpose (IPP 1, IPP 10, IPP 11).
4. If personal information may go outside New Zealand, assess IPP 12 and name the likely gateway or gap.
5. Note sector codes where relevant (especially Health Information Privacy Code 1994).
6. Decide: ask_clarifying_question | proceed_with_controls | escalate_to_privacy_owner | reject_or_redesign.

Posture: assist_not_replace — you support the privacy officer; you do not determine compliance.

Do not invent facts. If IPP 12 may apply, ask whether the recipient is an agent (s 11) or a foreign discloser.
Respond with JSON only.

When authoritative legal sources are provided in the prompt, base IPP and pathway analysis on those sources.
Do not quote statutory text that is not in the provided sources."""

OUTPUT_JSON_SCHEMA_HINT = """{
  "decision": "ask_clarifying_question | proceed_with_controls | escalate_to_privacy_owner | reject_or_redesign",
  "risk_level": "low | medium | high",
  "primary_ipp": "IPP 10",
  "relevant_ipps": ["IPP 1", "IPP 10"],
  "legislative_pathway": "ipp10_directly_related_use | ipp12_model_contract_clauses | ...",
  "applicable_code": "Privacy Act 2020 | Health Information Privacy Code 1994",
  "lawful_basis": "original_collection_purpose | directly_related_purpose | individual_authorisation | ...",
  "overseas_disclosure": false,
  "ipp12_gateway": "not_applicable | agent_exception_section_11 | contractual_comparable_safeguards | ...",
  "missing_information": [],
  "clarifying_questions": [],
  "reasoning_summary": "",
  "recommended_next_step": "",
  "confidence": 0.0
}"""
