import pykakasi
import re
from deep_translator import GoogleTranslator

_KAKASI = pykakasi.kakasi()
_TRANSLATOR = GoogleTranslator(source="ja", target="en")

_CJK_RE = re.compile(
    r"[\u3000-\u303F\u3040-\u309F\u30A0-\u30FF"
    r"\u4E00-\u9FFF\uF900-\uFAFF\U00020000-\U0002FA1F]"
)


def contains_japanese(text: str) -> bool:
    return bool(_CJK_RE.search(text))


def convert(text: str) -> list[dict]:
    """Return list of dicts with keys: original, katakana, romaji."""
    items = _KAKASI.convert(text)
    results = []
    for item in items:
        orig = item["orig"]
        if not contains_japanese(orig):
            continue
        results.append(
            {
                "original": orig,
                "katakana": item["kana"],
                "romaji": item["hepburn"],
            }
        )
    return results


def translate(text: str) -> str:
    try:
        return _TRANSLATOR.translate(text) or ""
    except Exception:
        return ""


def convert_summary(text: str) -> tuple[str, str, str, str]:
    """Return (original, katakana, romaji, english) as combined strings."""
    parts = convert(text)
    if not parts:
        return text, "", "", ""
    original = "".join(p["original"] for p in parts)
    katakana = "".join(p["katakana"] for p in parts)
    romaji = " ".join(p["romaji"] for p in parts)
    english = translate(text.strip())
    return original, katakana, romaji, english
