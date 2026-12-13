"""Load a selected organization's Markdown context."""
from pathlib import Path

PROFILE_FILES = ("organization.md", "programs.md", "funding_preferences.md")
MAX_PROFILE_CHARS = 24000

def load_profile(directory):
    """Read only the three expected files; fail clearly on incomplete profiles."""
    directory = Path(directory)
    sections = []
    for filename in PROFILE_FILES:
        path = directory / filename
        with path.open(encoding="utf-8") as handle:
            content = handle.read(MAX_PROFILE_CHARS + 1).strip()
        if not content:
            raise ValueError(f"Empty profile file: {filename}")
        sections.append(f"--- {filename} ---\n{content}")
    profile = "\n\n".join(sections)
    if len(profile) > MAX_PROFILE_CHARS:
        raise ValueError("Profile exceeds the 24,000-character limit.")
    return profile
