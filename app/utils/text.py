import re
def clean_text(s: str) -> str:
    # simple normalization
    s = s.replace("\r\n", "\n")
    s = re.sub(r"\s+", " ", s)
    return s.strip()
