"""Regulations: the FAR, DFARS, agency supplements and SBA's 13 CFR rules, the FAR Overhaul model text, agency
Overhaul deviations and GSA Federal Service Desk help articles. Verbatim and cited, never a synthesized answer, so
an agent quotes the rule instead of guessing it. Free: these tools work with no GOVCONAPI_KEY (60 requests an
hour and 15 a minute per IP); a paid key gives its plan's limits.
"""
from __future__ import annotations

import json
from typing import Optional
from urllib.parse import quote

from mcp.types import ToolAnnotations

from ..core import _get, mcp

_RO = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True)


@mcp.tool(title="Get a Regulation", annotations=_RO)
async def get_regulation(citation: str, agency: Optional[str] = None, layer: Optional[str] = None,
                         limit: int = 30, offset: int = 0) -> str:
    """Free, no API key needed. Get a FAR, DFARS, agency-supplement or 13 CFR section or paragraph, verbatim, with its citation, link and
    dates: e.g. "52.219-14(c)(1)", "FAR 19.104-1", "13 CFR 126.200(d)(1)", "DFARS 252.225-7036".

    Returns each layer separately: `codified` (the regulation of record, eCFR), `overhaul_model` (the FAR
    Overhaul model deviation text, for the same section number) and, for a DFARS section, `dfars_overhaul` (DoD's own
    DFARS Overhaul class deviation text from DPC's current memos, which DoD uses in lieu of the codified DFARS part;
    its `deviation` names the memo and revision), plus `agency_deviations`: the agencies listed with an Overhaul
    deviation for that FAR part (a clause's part is its prescribing part: 52.219-14 -> part 19). A listing marked
    `superseded_by` is an older revision than DPC's current memo. An agency follows the Overhaul text only through its
    own deviation; quote the layer that applies and say which.

    A paragraph is pinpointed only when its label is verified (`pinpointed: true`); otherwise the whole section is
    returned and `note` says so. When you quote a passage, give its `cite_as` and `source_url` (the exact version
    quoted, on the official site) and show the answer's `attribution` line. A long section pages with limit/offset.
    - agency: narrow the deviation list, e.g. "DoD", "GSA", "VA"
    - layer: "codified", "overhaul_model", "dfars_overhaul" or "agency_deviation", comma-separated (default all four)
    """
    params = {"agency": agency, "layer": layer, "limit": limit, "offset": offset}
    data = await _get(f"/api/v1/regulations/{quote(citation.strip(), safe='')}", params)
    return json.dumps(data, indent=2, default=str)


@mcp.tool(title="Search Regulations", annotations=_RO)
async def search_regulations(keywords: str, layer: Optional[str] = None, cfr_title: Optional[int] = None,
                             part: Optional[str] = None, agency: Optional[str] = None,
                             limit: int = 20, offset: int = 0) -> str:
    """Free, no API key needed. Find regulation text by its words: "micro-purchase threshold", "541512" (an SBA size standard), "HUBZone
    35% employees". Best match first; each row says its layer and carries its citation.

    - layer: codified | overhaul_model | dfars_overhaul | agency_deviation | help_article (comma-separated; default
      all five). dfars_overhaul = DoD's DFARS Overhaul class deviation text (DPC)
      help_article = GSA Federal Service Desk guidance on SAM.gov, UEI and the data APIs (not regulation)
    - cfr_title: 48 (FAR, DFARS, supplements) or 13 (SBA size standards, 8(a), HUBZone, WOSB, VOSB/SDVOSB)
    - part: one part, e.g. 19
    - agency: with agency_deviation, one agency's deviations, e.g. "DoD"
    Wrap keywords in double quotes for a phrase. Then get_regulation on a row's section for the full context.
    """
    params = {"keywords": keywords, "layer": layer, "cfr_title": cfr_title, "part": part, "agency": agency,
              "limit": limit, "offset": offset}
    data = await _get("/api/v1/regulations/search", params)
    return json.dumps(data, indent=2, default=str)


@mcp.tool(title="List FAR Overhaul Agency Deviations", annotations=_RO)
async def list_regulation_deviations(part: Optional[str] = None, agency: Optional[str] = None,
                                     limit: int = 100, offset: int = 0) -> str:
    """Free, no API key needed. List agency class deviations adopting the FAR Overhaul, as acquisition.gov's deviation guide lists them per
    FAR part: agency, document, and `effective_date` only when the document states one unconditional date (otherwise
    `effective_text` quotes what it says, e.g. "effective immediately"). Not listed is not "not adopted": the guide
    posts with a lag.
    - part: FAR part 1-53, e.g. "19"
    - agency: e.g. "DoD", "GSA", "VA", or part of the agency's name
    """
    data = await _get("/api/v1/regulations/deviations", {"part": part, "agency": agency, "limit": limit,
                                                         "offset": offset})
    return json.dumps(data, indent=2, default=str)


@mcp.tool(title="Get a FAR Overhaul Agency Deviation", annotations=_RO)
async def get_regulation_deviation(document: str, limit: int = 20000, offset: int = 0) -> str:
    """Free, no API key needed. Get one agency's FAR Overhaul deviation document by its file name (from list_regulation_deviations, e.g.
    "DoD_RFO_Deviation_Part-19.pdf"): the FAR parts it covers, its stated effective date and its text verbatim. Long
    documents come in pieces: limit and offset count characters; `has_next` says there is more.
    """
    data = await _get(f"/api/v1/regulations/deviations/{quote(document.strip(), safe='')}",
                      {"limit": limit, "offset": offset})
    return json.dumps(data, indent=2, default=str)


@mcp.tool(title="Get a GSA Federal Service Desk Article", annotations=_RO)
async def get_help_article(kb: str) -> str:
    """Free, no API key needed. Get a GSA Federal Service Desk (fsd.gov) help article by KB number, e.g. "KB0017604" (SAM.gov API rate
    limits): GSA's own guidance on SAM.gov registration, UEI, entity validation and the data APIs. Guidance, not
    regulation; `checked_at` is when it was last read. Find articles with search_regulations(layer="help_article").
    """
    data = await _get(f"/api/v1/regulations/help-articles/{quote(kb.strip(), safe='')}")
    return json.dumps(data, indent=2, default=str)
