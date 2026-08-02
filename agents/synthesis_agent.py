"""Synthesis agent: deduplicates and tags raw news/research items."""

from difflib import SequenceMatcher

import data_store


def _similar(a: str, b: str, threshold: float = 0.75) -> bool:
    """Return True if two strings are similar above the threshold."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio() >= threshold


def synthesize(
    raw_items: list[dict],
    sub_area_id: str,
    company_map: dict,
    db_path: str = data_store.DB_PATH,
) -> list[dict]:
    """Deduplicate raw items by headline similarity, tag with company_id, and persist.

    Args:
        raw_items: list of dicts with keys headline, summary, source_url,
                   source_name, fetched_at, is_mock.
        sub_area_id: the sub-area these items belong to.
        company_map: dict mapping company name (str) -> ticker (str) for the
                     companies tracked under this sub-area.
        db_path: path to the SQLite database.

    Returns:
        list of deduplicated dicts, each augmented with company_id and
        persisted to the news_items table.
    """
    # --- Deduplicate by headline similarity ---
    unique: list[dict] = []
    for item in raw_items:
        headline = item.get("headline", "")
        is_dup = False
        for kept in unique:
            if _similar(headline, kept.get("headline", "")):
                is_dup = True
                break
        if not is_dup:
            unique.append(item)

    # --- Tag with company_id ---
    for item in unique:
        text = (item.get("headline", "") + " " + item.get("summary", "")).lower()
        matched_ticker = None
        for company_name, ticker in company_map.items():
            if company_name.lower() in text or ticker.lower() in text:
                matched_ticker = ticker
                break
        item["company_id"] = matched_ticker

    # --- Persist to DB ---
    for item in unique:
        data_store.insert_news_item(
            sub_area_id=sub_area_id,
            company_id=item["company_id"],
            headline=item["headline"],
            summary=item.get("summary", ""),
            source_url=item.get("source_url", ""),
            source_name=item.get("source_name", ""),
            fetched_at=item.get("fetched_at", ""),
            is_mock=item.get("is_mock", False),
            db_path=db_path,
        )

    return unique
