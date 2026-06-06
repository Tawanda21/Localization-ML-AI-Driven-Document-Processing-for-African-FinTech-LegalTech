#!/usr/bin/env bash
set -euo pipefail
echo "Model download helper (scaffold)."

# Example: download a LayoutLMv3 checkpoint from Hugging Face if HF_TOKEN is set.
HF_TOKEN=${HF_TOKEN:-}
MODELS_DIR=${MODELS_DIR:-models}
mkdir -p "$MODELS_DIR"

if [ -z "$HF_TOKEN" ]; then
	echo "HF_TOKEN not set — skipping automatic model downloads."
	echo "To download models set HF_TOKEN and add model URLs below."
	exit 0
fi
echo "HF_TOKEN set — attempting to download a small example model metadata."

# Example: download the LayoutLMv3 base processor/model metadata (not full large weights)
MODEL_DIR="$MODELS_DIR/layoutlmv3-base"
mkdir -p "$MODEL_DIR"
if command -v gh >/dev/null 2>&1; then
	echo "gh CLI available — use it to fetch model info (user should be authenticated)."
else
	echo "gh CLI not found. You can use huggingface-cli or git-lfs to fetch model weights."
fi

echo "Download script finished (manual steps required for full weights)."
exit 0
