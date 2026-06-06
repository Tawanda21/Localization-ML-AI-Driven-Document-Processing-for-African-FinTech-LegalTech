from app.ocr.preprocess import preprocess_image
from app.ner.pipeline import extract_entities


def test_preprocess_returns_bytes():
    data = b"\x89PNG\r\n\x1a\n"  # minimal PNG header, not a real image
    out = preprocess_image(data)
    assert isinstance(out, (bytes, bytearray))


def test_extract_entities_empty():
    res = extract_entities("")
    assert isinstance(res, dict)
    assert all(isinstance(v, list) for v in res.values())


def test_extract_entities_sample_text():
    text = "TAWANDA MUDONHI FN123456 12/12/2028 1,000 BWP"
    res = extract_entities(text)
    assert "PERSON" in res
    assert "TAWANDA" in " ".join(res["PERSON"]) or res["PERSON"] != []
    assert res["ID_NUMBER"] != []
