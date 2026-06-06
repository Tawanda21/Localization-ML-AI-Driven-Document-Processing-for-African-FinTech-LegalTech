def infer_layout(text: str, image_bytes: bytes) -> dict:
    """Placeholder for layout model inference.

    Returns an empty structure now; replace with LayoutLMv3 inference later.
    """
    # Try to run a lightweight LayoutLMv3 inference if transformers & torch are available.
    try:
        # Import at runtime to keep base deps small
        from transformers import LayoutLMv3Processor, LayoutLMv3ForTokenClassification
        import torch
        from PIL import Image
        import io

        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        processor = LayoutLMv3Processor.from_pretrained("microsoft/layoutlmv3-base")
        model = LayoutLMv3ForTokenClassification.from_pretrained("microsoft/layoutlmv3-base")

        encoding = processor(images=img, text=text, return_tensors="pt")
        with torch.no_grad():
            outputs = model(**{k: v for k, v in encoding.items() if k in model.forward.__code__.co_varnames})

        # Basic output parsing (labels may not map directly)
        logits = outputs.logits if hasattr(outputs, "logits") else None
        return {"tokens": [], "boxes": [], "model_logits_shape": list(logits.shape) if logits is not None else None}
    except Exception:
        return {"tokens": [], "boxes": []}
