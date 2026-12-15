from validators import validate

def render_report(batch, pages, today, low, high):
    groups = {}
    seen = set()
    for grant in batch.grants:
        key = (" ".join(grant.funder.casefold().split()), " ".join(grant.name.casefold().split()))
        if key in seen:
            continue
        seen.add(key)
        status, reason = validate(grant, pages, today, low, high)
        groups.setdefault(status, []).append(
            f"{grant.name} — {grant.funder}\n"
            f"  Award: {grant.award_min if grant.award_min is not None else 'unknown'} to {grant.award_max if grant.award_max is not None else 'unknown'} USD; deadline: {grant.deadline or 'unknown'}\n"
            f"  {reason}\n  Fit: {grant.fit}\n  Source: {grant.url or 'unknown'}\n"
            f"  Reported evidence: {grant.evidence or 'none'}")
    lines = [f"Grant research as of {today}; target USD {low:,}–{high:,}"]
    for status in ("Evidence-supported candidate", "Unverified", "Excluded"):
        rows = groups.get(status, [])
        lines.append(f"\n{status} ({len(rows)})")
        lines.extend(rows or ["None"])
    return "\n".join(lines)
