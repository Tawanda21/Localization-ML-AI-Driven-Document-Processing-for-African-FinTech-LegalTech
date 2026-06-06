from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
import time

from .ocr.preprocess import preprocess_image
from .ocr.tesseract_wrapper import extract_text
from .layout.layoutlm_inference import infer_layout
from .ner.pipeline import extract_entities


app = FastAPI(title="Localization ML")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/extract")
async def extract(file: UploadFile = File(...), document_type: str = Form(None)):
    start = time.time()
    content = await file.read()

    # Preprocess image for better OCR
    pre = preprocess_image(content)

    # OCR
    text = extract_text(pre)

    # Layout features (placeholder)
    layout = infer_layout(text, pre)

    # NER
    entities = extract_entities(text)

    response = {
        "document_id": "extract_001",
        "entities": entities,
        "confidence": 0.9,
        "processing_time_ms": int((time.time() - start) * 1000),
        "layout": layout,
    }
    return JSONResponse(response)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
