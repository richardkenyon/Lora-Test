from __future__ import annotations

import re
import subprocess
from datetime import datetime, timezone
from html import unescape

import certifi
import httpx

from bs4 import BeautifulSoup

from sovereign_slm.legal.corpus import LegalChunk
from sovereign_slm.nz_law import ALL_IPPS

USER_AGENT = "sovereign-slm-legal-fetch/1.0 (+research; privacy-act-grounding)"

LEGISLATION_ACT_URL = "https://www.legislation.govt.nz/act/public/2020/0031/latest/whole.html"

OPC_IPP_SLUGS: list[tuple[str, str]] = [
    ("1", "IPP 1"),
    ("2", "IPP 2"),
    ("3", "IPP 3"),
    ("3a", "IPP 3A"),
    ("4", "IPP 4"),
    ("5", "IPP 5"),
    ("6", "IPP 6"),
    ("7", "IPP 7"),
    ("8", "IPP 8"),
    ("9", "IPP 9"),
    ("10", "IPP 10"),
    ("11", "IPP 11"),
    ("12", "IPP 12"),
    ("13", "IPP 13"),
]

OPC_GUIDANCE_URLS: list[tuple[str, str, list[str]]] = [
    (
        "https://www.privacy.org.nz/responsibilities/disclosing-personal-information-outside-new-zealand/",
        "OPC — Sending information overseas (IPP 12 guidance)",
        ["IPP 12"],
    ),
    (
        "https://www.privacy.org.nz/privacy-act-2020/privacy-codes-of-practice/health-information-privacy-code/",
        "Health Information Privacy Code 1994 — overview",
        ["HIPC"],
    ),
]


def _fetch_html_curl(url: str, *, timeout: float = 90.0) -> str:
    result = subprocess.run(
        ["curl", "-sL", "--max-time", str(int(timeout)), url],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout.strip():
        raise httpx.HTTPError(f"curl failed ({result.returncode}) for {url}: {result.stderr[:200]}")
    return result.stdout


def _fetch_html(url: str, *, timeout: float = 90.0) -> str:
    headers = {"User-Agent": USER_AGENT}
    try:
        with httpx.Client(
            follow_redirects=True,
            timeout=timeout,
            headers=headers,
            verify=certifi.where(),
        ) as client:
            response = client.get(url)
            response.raise_for_status()
            return response.text
    except httpx.HTTPError:
        # privacy.org.nz often fails Python SSL on macOS; curl uses system trust store
        if "privacy.org.nz" in url:
            return _fetch_html_curl(url, timeout=timeout)
        raise


def _clean_text(text: str) -> str:
    text = unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _soup_text(element) -> str:
    if element is None:
        return ""
    return _clean_text(element.get_text("\n", strip=True))


def parse_legislation_sections(html: str, fetched_at: str) -> list[LegalChunk]:
    soup = BeautifulSoup(html, "html.parser")
    chunks: list[LegalChunk] = []

    section_targets = {"11", "22"}
    seen_s11_agent = False
    for prov in soup.select("div.prov"):
        label_el = prov.select_one("h5.prov span.label")
        if label_el is None:
            continue
        section_num = label_el.get_text(strip=True)
        if section_num not in section_targets:
            continue
        title_el = prov.select_one("h5.prov")
        title = _clean_text(title_el.get_text(" ", strip=True)) if title_el else f"Section {section_num}"
        # Part 1 s 11 (agent holding) — skip unrelated s 11 from schedules/transitional
        if section_num == "11":
            if "Personal information treated as being held" not in title:
                continue
            if seen_s11_agent:
                continue
            seen_s11_agent = True
        body = _soup_text(prov.select_one("div.prov-body") or prov)
        if section_num == "22":
            chunks.extend(_split_section_22_into_ipps(body, fetched_at))
        else:
            chunks.append(
                LegalChunk(
                    chunk_id=f"legislation-s{section_num}",
                    source_type="legislation",
                    source_url=LEGISLATION_ACT_URL,
                    title=title,
                    citation=f"Privacy Act 2020, s {section_num}",
                    section_tags=[f"s{section_num}"],
                    ipp_tags=["IPP 12"] if section_num == "11" else [],
                    text=body[:12000],
                    fetched_at=fetched_at,
                )
            )
    return chunks


def _split_section_22_into_ipps(body: str, fetched_at: str) -> list[LegalChunk]:
    """Split consolidated s 22 IPP table text into per-IPP chunks."""
    pattern = re.compile(
        r"Information privacy principle\s+(1|2|3A|3a|3|4|5|6|7|8|9|10|11|12|13)\b",
        re.I,
    )
    matches = list(pattern.finditer(body))
    if not matches:
        return [
            LegalChunk(
                chunk_id="legislation-s22-all",
                source_type="legislation",
                source_url=LEGISLATION_ACT_URL,
                title="Privacy Act 2020, s 22 — Information privacy principles",
                citation="Privacy Act 2020, s 22",
                section_tags=["s22"],
                ipp_tags=list(ALL_IPPS),
                text=body[:15000],
                fetched_at=fetched_at,
            )
        ]

    chunks: list[LegalChunk] = []
    for i, match in enumerate(matches):
        ipp_raw = match.group(1).upper().replace("3A", "3A")
        ipp_tag = f"IPP {ipp_raw}" if ipp_raw != "3A" else "IPP 3A"
        start = match.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        segment = body[start:end].strip()
        chunks.append(
            LegalChunk(
                chunk_id=f"legislation-s22-{ipp_tag.replace(' ', '').lower()}",
                source_type="legislation",
                source_url=LEGISLATION_ACT_URL,
                title=f"Privacy Act 2020, s 22 — {ipp_tag}",
                citation=f"Privacy Act 2020, s 22 ({ipp_tag})",
                section_tags=["s22"],
                ipp_tags=[ipp_tag],
                text=segment[:8000],
                fetched_at=fetched_at,
            )
        )
    return chunks


def parse_opc_ipp_page(html: str, url: str, ipp_tag: str, fetched_at: str) -> LegalChunk:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.select_one("main") or soup.select_one("article") or soup.body
    full_text = _soup_text(main)

    # Prefer embedded Act reference block when present
    act_ref = ""
    if "Privacy Act 2020 reference" in full_text:
        idx = full_text.find("Privacy Act 2020 reference")
        act_ref = full_text[idx : idx + 6000]

    guidance = full_text[:4000]
    combined = f"OPC guidance summary:\n{guidance}\n\n"
    if act_ref:
        combined += f"Statutory text (as published on OPC page):\n{act_ref}"

    return LegalChunk(
        chunk_id=f"opc-{ipp_tag.replace(' ', '').lower()}",
        source_type="opc_ipp",
        source_url=url,
        title=f"OPC — {ipp_tag}",
        citation=f"{ipp_tag} (OPC guidance + Act reference)",
        ipp_tags=[ipp_tag],
        text=combined[:10000],
        fetched_at=fetched_at,
    )


def parse_opc_guidance_page(html: str, url: str, title: str, tags: list[str], fetched_at: str) -> LegalChunk:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.select_one("main") or soup.body
    text = _soup_text(main)[:12000]
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40]
    return LegalChunk(
        chunk_id=f"opc-guidance-{slug}",
        source_type="opc_guidance",
        source_url=url,
        title=title,
        citation=title,
        ipp_tags=[t for t in tags if t.startswith("IPP")],
        section_tags=["s11"] if "agent" in text.lower() or "section 11" in text.lower() else [],
        text=text,
        fetched_at=fetched_at,
    )


def fetch_all_chunks(fetched_at: str | None = None) -> list[LegalChunk]:
    from datetime import datetime, timezone

    fetched_at = fetched_at or datetime.now(timezone.utc).isoformat()
    chunks: list[LegalChunk] = []
    errors: list[str] = []

    try:
        legislation_html = _fetch_html(LEGISLATION_ACT_URL)
        chunks.extend(parse_legislation_sections(legislation_html, fetched_at))
    except httpx.HTTPError as exc:
        errors.append(f"legislation: {exc}")

    for slug, ipp_tag in OPC_IPP_SLUGS:
        url = f"https://www.privacy.org.nz/privacy-principles/{slug}/"
        try:
            html = _fetch_html(url)
            chunks.append(parse_opc_ipp_page(html, url, ipp_tag, fetched_at))
        except httpx.HTTPError as exc:
            errors.append(f"{ipp_tag}: {exc}")

    for url, title, tags in OPC_GUIDANCE_URLS:
        try:
            html = _fetch_html(url)
            chunks.append(parse_opc_guidance_page(html, url, title, tags, fetched_at))
        except httpx.HTTPError as exc:
            errors.append(f"guidance {title}: {exc}")

    if errors and not chunks:
        raise RuntimeError(f"Fetch failed: {'; '.join(errors)}")
    return chunks
