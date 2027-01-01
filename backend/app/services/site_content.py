"""What the public website shows under "What's new". Newest first.

Add an entry here when a feature goes live: the website picks it up within half an hour (GET /api/public/stats),
without a new website build. Describe only what is live, in plain words, with the page it is on.
"""

WHATS_NEW = [
    {"date": "2027-01-01", "title": "Add a case in 30 seconds", "href": "/advocates",
     "text": "Pick the court and type the case number or CNR: Nyay Apex then finds it in the cause lists every morning. Students get their own Start here page."},
    {"date": "2026-12-30", "title": "Rent agreement and deeds in Hindi", "href": "/individuals",
     "text": "किरायानामा, लीव एंड लाइसेंस, विक्रय अनुबंध, दानपत्र, ऋण अनुबंध, समझौता और मुख्तारनामा: the full deed in formal Hindi, as Word or PDF."},
    {"date": "2026-12-30", "title": "Sign, register, and never miss a renewal", "href": "/features#agreements",
     "text": "Each agreement shows if it can be e-signed and if it must be registered; add its end and notice dates for reminders, and compare two versions word by word."},
    {"date": "2026-12-30", "title": "Drafting made easier", "href": "/features#filing",
     "text": "Find a format by typing a word, fill its blanks in a short form, and find every draft again in My drafts, on any device."},
    {"date": "2026-12-30", "title": "Rent agreement and everyday deeds for individuals", "href": "/individuals",
     "text": "Rent and leave and licence agreements, power of attorney, agreement to sell, gift, loan and settlement, in the standard format."},
    {"date": "2026-12-29", "title": "17 more High Courts", "href": "/features#research",
     "text": "Judgments of Madras, Karnataka, Calcutta, Kerala, Patna and the other High Courts are being added, newest years first."},
    {"date": "2026-12-29", "title": "Sign up by QR, fill the form from your card", "href": "/login?view=register",
     "text": "Scan a QR code to sign up on your phone; a photo of your Bar Council ID, college ID or visiting card fills the form."},
    {"date": "2026-12-29", "title": "Evidence and trial tools", "href": "/features#evidence-tools",
     "text": "Section 63 BSA certificate, contradictions finder, cheque bounce kit, and an old-or-new criminal law check in every draft."},
    {"date": "2026-12-28", "title": "Agreements & MoUs", "href": "/features#agreements",
     "text": "26 agreements, deeds and MoUs under Indian law, and a clause-by-clause review of any agreement, in Word or PDF."},
    {"date": "2026-12-28", "title": "Cause lists for every court", "href": "/features#hearings",
     "text": "Add a High Court, district court or tribunal list as a PDF or text; your matters are found by CNR or case number."},
    {"date": "2026-12-24", "title": "The Constitution and 200 Central Acts", "href": "/features#bare-acts",
     "text": "Bare Acts from India Code, section by section, with the old CrPC added; ask about them with your own document."},
]


def whats_new(limit: int = 6) -> list[dict]:
    return sorted(WHATS_NEW, key=lambda e: e["date"], reverse=True)[:limit]
