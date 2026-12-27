"""
User-editable settings for the profile generators.

OBSERVER drives the time-of-day lighting of the observatory scene and the
sunrise/sunset calculation.  The default values come from the location you
published in your own portfolio (Portfolio-prince/src/core/content.ts:
"Maur Mandi, Punjab").  Set latitude/longitude to None to fall back to a plain
wall-clock schedule, or change the timezone to any IANA name.
"""

OBSERVER = {
    "place": "Maur Mandi, Punjab, India",
    "timezone": "Asia/Kolkata",      # IANA name; tzdata is listed in requirements.txt for Windows
    "utc_offset_hours": 5.5,         # fallback when the timezone database is unavailable
    "latitude": 29.98,               # decimal degrees, north positive
    "longitude": 75.25,              # decimal degrees, east positive
}

GITHUB_USER = "Prince770445"

# Repositories excluded from language statistics because they contain vendored
# code (committed virtual environments / node_modules) that would distort the
# "bytes of code" measure.  Forks are always excluded.
LANGUAGE_STATS_EXCLUDE = {"FSD-2-"}

# Repositories never shown in the constellation (empty placeholders / duplicates).
CONSTELLATION_EXCLUDE = {"abc", "prince", "Seating-paln", "FSD--2-"}
