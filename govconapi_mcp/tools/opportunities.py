"""Opportunity Discovery stage, SAM.gov contract notices, open and past."""
from __future__ import annotations

import json
from typing import Optional

from ..core import mcp, _get
from mcp.types import ToolAnnotations


@mcp.tool(title="Search Opportunities", annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
async def search_opportunities(
    naics: Optional[str] = None,
    psc: Optional[str] = None,
    naics_multiple: Optional[str] = None,
    agency: Optional[str] = None,
    keywords: Optional[str] = None,
    state: Optional[str] = None,
    set_aside: Optional[str] = None,
    notice_type: Optional[str] = None,
    posted_after: Optional[str] = None,
    due_before: Optional[str] = None,
    due_after: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    value_min: Optional[float] = None,
    value_max: Optional[float] = None,
    has_attachments: Optional[bool] = None,
    solicitation_number: Optional[str] = None,
    content: Optional[str] = None,
    fields: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_order: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
) -> str:
    """Search federal contract opportunities (SAM.gov data) with filters.

    Every filter is optional. Use specific values:
    - naics: 6-digit NAICS code, e.g. "541330" (engineering services)
    - psc: 1-4 char Product Service Code, e.g. "D302" (IT services)
    - naics_multiple: comma-separated NAICS codes, e.g. "541511,541512"
    - agency: agency name substring (use full names, e.g. "FEDERAL EMERGENCY MANAGEMENT" not "FEMA"; use lookup_agency tool first)
    - keywords: full-text search across title, agency, description (min 3 chars)
    - state: 2-letter state code (CA, TX), several codes comma-separated (VA,MD,DC), or a full name (California)
    - set_aside: a plain term (HUBZone, WOSB, 8(a), Veteran, Small Business, Indian Small
      Business, Buy Indian, ...) or an exact SAM code (SBA, SDVOSBC, HZC, ...). An
      unrecognized value returns 400 WITH THE FULL VALID-TERM LIST in the response body, retry using that list rather than guessing another synonym.
    - notice_type: Solicitation, Combined Synopsis/Solicitation, Presolicitation, Sources
      Sought, Award Notice, Justification, Justification and Approval (J&A), Special
      Notice, Sale of Surplus Property, Modification/Amendment/Cancel, Consolidate/
      (Substantially) Bundle. Comma-separate several to match any. Invalid values 400
      the same way as set_aside, the full list comes back in the error.
    - posted_after / due_before / due_after / date_from / date_to: YYYY-MM-DD. Paid plans
      have no search window. On the free trial, search reaches the last 90 days: an older
      date_from is clamped, not silently dropped, and the response's `window` block
      (`clamped`, `date_from_requested`, `reason`) discloses exactly what happened.
      To list what is still open to respond to: due_after = today with notice_type
      "Solicitation,Combined Synopsis/Solicitation,Sources Sought,Presolicitation", then keep the newest notice per
      solicitation_number. Notices stay searchable after they close,
      so without due_after the results include closed ones.
    - value_min / value_max: USD amounts (only Award Notice records have values)
    - has_attachments: true/false
    - solicitation_number: exact solicitation number (case-insensitive), e.g. "N5523627Q0003". Returns every
      notice in that procurement (presolicitation, solicitation, amendments, award), so sort_by=posted_date to
      walk the chain or pick the newest deadline
    - content: full-text search INSIDE the attached documents (PDF, Word, Excel, scanned pages), not just the
      title and description: award method, clearance level, incumbent, CMMC or FedRAMP language. Quoted phrases
      work, e.g. "lowest price technically acceptable". Pro plan and the free trial. Each result then lists
      matched_files (the files whose text matched, newest first) unless fields leaves it out
    - fields: comma-separated response fields to return, e.g. "notice_id,title,response_deadline,solicitation_number",
      to scan many notices cheaply before fetching the full record with get_opportunity
    - sort_by: posted_date, due_date, award_amount, title, agency, relevance (used
      automatically when keywords is set and sort_by is omitted)
    - sort_order: asc | desc (default desc), e.g. sort_by=due_date + sort_order=asc for
      "what's due soonest first"
    - limit: max 1000

    Returns JSON with `data` (matching opportunities), `pagination`, `filters_applied`,
    and `window` (the free trial's 90-day floor, or null fields on paid plans). For full-database sync use the
    recent_changes tool instead. Each result's `award_uei_sam` (when present) is the same
    identifier get_entity/get_company_profile take as `uei`, and `notice_id` is what
    get_opportunity takes.
    """
    # The API ignores an empty solicitation_number or content and returns every notice, so an
    # empty value is refused here rather than turned into an unfiltered search.
    exact = {"solicitation_number": solicitation_number, "content": content, "fields": fields}
    for name, value in exact.items():
        if value is not None:
            exact[name] = value.strip()
            if not exact[name]:
                raise RuntimeError(f"`{name}` is empty: leave it out or give a value.")
    solicitation_number, content, fields = exact["solicitation_number"], exact["content"], exact["fields"]
    params = {
        "naics": naics, "psc": psc, "naics_multiple": naics_multiple,
        "agency": agency, "keywords": keywords, "state": state,
        "set_aside": set_aside, "notice_type": notice_type,
        "posted_after": posted_after, "due_before": due_before, "due_after": due_after,
        "date_from": date_from, "date_to": date_to,
        "value_min": value_min, "value_max": value_max,
        "has_attachments": has_attachments, "solicitation_number": solicitation_number,
        "content": content, "fields": fields, "sort_by": sort_by, "sort_order": sort_order,
        "limit": limit, "offset": offset,
    }
    data = await _get("/api/v1/opportunities/search", params)
    return json.dumps(data, indent=2, default=str)


@mcp.tool(title="Get Opportunity", annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
async def get_opportunity(notice_id: str, attachments: bool = False) -> str:
    """Fetch a single contract opportunity by its notice_id.

    Returns the full record including agency, contacts, description, attachment download links,
    award data (if applicable), and 50+ structured fields.

    - attachments: true returns the notice's attached files instead: each file's name, size, type,
      resource_id and SAM.gov download URL, so you can pick the solicitation, statement of work or
      wage determination before downloading. The files download from SAM.gov, not from this API.
    """
    if attachments:
        data = await _get(f"/api/v1/opportunities/{notice_id}/attachments")
        return json.dumps(data, indent=2, default=str)
    data = await _get(f"/api/v1/opportunities/{notice_id}")
    return json.dumps(data, indent=2, default=str)


@mcp.tool(title="Recent Opportunity Changes", annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
async def recent_changes(
    since: str,
    limit: int = 100,
    offset: int = 0,
) -> str:
    """List opportunities added or updated since a timestamp.

    Use this for incremental sync instead of paginating through search results.
    Keyset-based, so depth doesn't degrade performance.

    - since: ISO 8601 timestamp, e.g. "2026-04-12T00:00:00Z"
    - limit: max 1000 per page

    Returns `data` (changed records), `pagination`, and `sync.server_time`, save server_time and pass it as `since` on your next call.
    """
    params = {"since": since, "limit": limit, "offset": offset}
    data = await _get("/api/v1/opportunities/delta", params)
    return json.dumps(data, indent=2, default=str)
