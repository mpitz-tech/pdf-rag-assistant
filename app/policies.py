"""Output-side privacy: mask personal contact data in anything we return.

Refusing PII *requests* happens in query understanding. This covers the other direction:
a legitimate answer (or a citation snippet) that happens to contain someone's email address or
phone number because it appears in a source document.
"""

import re
from typing import Tuple

_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
# Phone numbers are only masked with a clear phone signal, because financial tables are full of
# digit runs that look like phone numbers ("752 667 2,217 2,098"). Signals: a +country code, a
# parenthesized area code, the 555-555-5555 / 555.555.5555 pattern, or a "Tel"/"Phone"/"call" label.
_PHONE = re.compile(
    r"\+\s?\d{1,3}[\s.-]?(?:\(\d{1,4}\)[\s.-]?)?\d{1,4}(?:[\s.-]\d{2,4}){1,4}"
    r"|\(\d{3}\)\s?\d{3}[\s.-]\d{4}"
    r"|\b\d{3}([-.])\d{3}\1\d{4}\b"
    r"|(?:(?<=Tel: )|(?<=Tel\. )|(?<=Phone: )|(?<=Phone )|(?<=Fax: )|(?<=call us at ))1?-?\d[\d\s().-]{6,18}\d",
    re.IGNORECASE)
_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def mask_pii(text: str) -> Tuple[str, int]:
    """Replace emails, phone numbers and SSN-like numbers; return (masked text, count)."""
    count = 0

    def sub(pattern, label, value):
        nonlocal count
        def repl(match):
            nonlocal count
            if label == "[phone removed]" and len(re.sub(r"\D", "", match.group(0))) < 7:
                return match.group(0)
            count += 1
            return label
        return pattern.sub(repl, value)

    text = sub(_EMAIL, "[email removed]", text)
    text = sub(_SSN, "[id number removed]", text)
    text = sub(_PHONE, "[phone removed]", text)
    return text, count
