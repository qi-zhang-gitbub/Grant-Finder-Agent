"""Conservative rules applied to model-extracted fields."""
def validate(grant, pages, today, low, high):
    if grant.deadline and grant.deadline < today:
        return "Excluded", "Deadline passed"
    if grant.status == "closed" or grant.eligibility == "ineligible":
        return "Excluded", "Reported closed or ineligible"
    if grant.award_min is not None and grant.award_max is not None and grant.award_min > grant.award_max:
        return "Unverified", "Inconsistent award range"
    if ((grant.award_min is not None and grant.award_min > high) or
        (grant.award_max is not None and grant.award_max < low)):
        return "Excluded", "Reported individual award outside target"
    if not grant.official_source or grant.url not in pages:
        return "Unverified", "Official extracted source missing"
    quote = " ".join((grant.evidence or "").split())
    if len(quote) < 15 or quote not in " ".join(pages[grant.url].split()):
        return "Unverified", "Supporting quotation not found in extracted page"
    if grant.status != "open" or (grant.deadline is None and not grant.rolling):
        return "Unverified", "Application window unclear"
    if grant.award_min is None or grant.award_max is None:
        return "Unverified", "Potential funding overlap; one award bound unknown" if (grant.award_min is not None or grant.award_max is not None) else "Individual award range unknown"
    return "Evidence-supported candidate", "Human review required; eligibility: " + grant.eligibility
