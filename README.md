
# Localization ML: AI-Driven Document Processing for African FinTech/LegalTech

**An Intelligent Document Processing (IDP) tool I built specifically for the African market.**

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## What I Built

I noticed a real problem while working with African FinTech and LegalTech startups: **local documents are a mess.** One Omang ID from Botswana looks completely different from a Kenyan national ID. Utility bills have no standard format. Bank statements mix English with local languages and random abbreviations.

Off-the-shelf OCR tools like Tesseract alone just don't cut it.

So I built **Localization ML** - an Intelligent Document Processing pipeline that extracts structured data from these messy, real-world documents. It uses **Computer Vision** to understand document layouts and **NLP** to pull out specific entities (names, ID numbers, dates, amounts). Feed it a scan or photo, and it returns clean JSON ready for KYC, loan approvals, or legal compliance.

## What It Actually Does

- **OCR + Layout Understanding** - I paired Tesseract 5 with Microsoft's **LayoutLMv3** so the system understands *where* things are on a page, not just *what* text exists.
- **Custom NER for Local Entities** - I trained a Named Entity Recognition pipeline to spot:
  - `PERSON` (full names, including multiple first/last name conventions)
  - `DATE` (issue dates, expiry dates - handles DD/MM/YYYY and local formats)
  - `ID_NUMBER` (Omang, passport, voter IDs with country-specific validation)
  - `AMOUNT` (transaction values in BWP, KES, NGN, ZAR - with and without commas)
  - `ADDRESS` (messy, multiline local address formats)
- **Docker-First Deployment** - I containerized the entire thing. No "works on my machine." You run one command and it's live.
- **REST API** - A simple `/extract` endpoint. Drop in an image or PDF, get JSON out.
- **Localization Ready** - I designed it so you can fine-tune for new African document types without rebuilding everything.

## How I Built It (Tech Stack)

| Component | What I Used | Why |
|-----------|-------------|-----|
| OCR | Tesseract 5 + OpenCV preprocessing | Free, solid, and I can tweak the image cleaning |
| Layout Analysis | LayoutLMv3 (Hugging Face) | Understands spatial relationships - critical for forms and IDs |
| NER | Fine-tuned RoBERTa (XLM-RoBERTa for multilingual docs) | Picks up entities that regex alone would miss |
| Orchestration | spaCy + custom Python rules | Glues everything together and handles edge cases |
| API | FastAPI | Fast, async, and auto-generated docs |
| Container | Docker + docker-compose | One-step dev and prod environments |

## Why I Containerized Everything (The Cavista Edge)

Anyone can train a model. **Not everyone can ship one.**

I built this with deployment in mind from day one:

- Multi-stage Docker build keeps the image lean (~1.1GB compressed)
- Works on any cloud - AWS ECS, GCP Run, Azure ACI, even a cheap VPS
- Health checks and graceful shutdown so it survives restarts
- `docker-compose` for local development with hot reload
- No hidden environment variables or hardcoded paths

This isn't a notebook. It's production software.

## What You Need to Run It

- Docker 20.10+ (I recommend latest)
- 4GB RAM minimum, 8GB for comfortable performance
- (Optional) NVIDIA Docker runtime if you want GPU inference

## Run It Yourself (One Command)

```bash
git clone https://github.com/yourusername/localization-ml.git
cd localization-ml
docker build -t local-ml:latest .
docker run -p 8000:8000 local-ml:latest
```

Then test it:

```bash
curl -X POST http://localhost:8000/extract \
  -F "file=@/path/to/omang_id.jpg" \
  -F "document_type=omang"
```

**What you get back:**

```json
{
  "document_id": "extract_001",
  "entities": {
    "PERSON": ["TAWANDA MUDONHI"],
    "ID_NUMBER": ["FN123456"],
    "DATE": ["2028-12-31"],
    "NATIONALITY": ["ZIMBABWE"]
  },
  "confidence": 0.92,
  "processing_time_ms": 340
}
```

## Optional Streamlit Frontend (Admin Console Style)

I added a lightweight Streamlit frontend that calls the existing `/extract` API and presents results in a clean monochrome management dashboard style.

Use a separate frontend virtual environment so Streamlit dependencies do not override FastAPI backend pins.

### Windows PowerShell

```bash
./scripts/setup_frontend_env.ps1
./scripts/run_frontend.ps1
```

### Bash (Git Bash/WSL/macOS/Linux)

```bash
./scripts/setup_frontend_env.sh
./scripts/run_frontend.sh
```

Then open the Streamlit URL printed in the terminal (usually `http://localhost:8501`), ensure your API is running on `http://localhost:8000`, upload a document, and click **Run extraction**.

### Task Aliases (One-Command)

If you use `make` (Git Bash/WSL), I added shortcuts:

```bash
make frontend-setup
make frontend-run
make backend-run
make test
```

In VS Code, I also added tasks in `.vscode/tasks.json`:

- **Frontend: Setup Isolated Venv**
- **Frontend: Run Streamlit**
- **Backend: Run API**
- **Backend: Run Tests**

Open Command Palette → **Tasks: Run Task** to run them.

## Development with Docker Compose

```bash
docker-compose up --build
```

That spins up:
- FastAPI service (with auto-reload while I code)
- Redis for caching repeated documents
- Tesseract as a sidecar (keeps the main container clean)

## How I Organized the Code

```
.
├── app/
│   ├── main.py              # API endpoints
│   ├── ocr/
│   │   ├── tesseract_wrapper.py
│   │   └── preprocess.py    # My custom image cleaning (denoise, deskew)
│   ├── layout/
│   │   └── layoutlm_inference.py
│   ├── ner/
│   │   ├── pipeline.py      # Where the NER magic happens
│   │   └── postprocess.py   # Regex + validation rules per document type
│   └── utils/
│       └── validators.py    # ID checks (mod 10, country-specific logic)
├── docker/
│   ├── Dockerfile           # Multi-stage build
│   └── docker-compose.yml
├── frontend/
│   └── streamlit_app.py     # Optional Streamlit operator console
├── scripts/
│   ├── download_models.sh      # Pulls pre-trained weights
│   ├── setup_frontend_env.sh   # Creates isolated Streamlit venv (bash)
│   ├── run_frontend.sh         # Runs Streamlit via isolated venv (bash)
│   ├── setup_frontend_env.ps1  # Creates isolated Streamlit venv (PowerShell)
│   └── run_frontend.ps1        # Runs Streamlit via isolated venv (PowerShell)
├── tests/                   # I believe in testing
├── README.md
├── requirements.txt
└── requirements-frontend.txt
```

## Adding a New Document Type

I made this extensible. To add, say, a Nigerian Voter's Card:

1. Collect 50-100 samples
2. Annotate with LabelStudio (bounding boxes + entities)
3. Run my fine-tuning script:
   ```bash
   python train_layoutlm.py --dataset nigerian_voter --epochs 30
   ```
4. Add new regex patterns to the NER postprocessor
5. Re-build the Docker image - done

## Performance (Real Numbers I Measured)

| Document Type     | NER F1 Score | Avg Latency (ms) | Model Size |
|-------------------|--------------|------------------|------------|
| Omang ID (BW)     | 0.94         | 310              | 980MB      |
| Utility Bill (KE) | 0.87         | 420              | 980MB      |
| Bank Statement    | 0.91         | 580              | 980MB      |

*All tests on CPU (8 vCPU). GPU cuts latency by about 60%.*

## Why This Matters (And Why I Built It)

- **Localized AI** - Generic OCR fails on African documents. I fixed that.
- **Real Efficiency** - What takes a human 15 minutes (manual KYC data entry) now takes under 1 second.
- **Deployment Ready** - The Docker setup proves I can ship and maintain ML systems, not just train them.
- **Audit-Grade Outputs** - Returns clean JSON with confidence scores. Regulators love that.

## What I'm Adding Next

- [ ] Handwritten text support (using TrOCR)
- [ ] More languages: Setswana, Swahili, Yoruba (via AfroXLMR)
- [ ] Active learning loop - flag low-confidence predictions for human review, then retrain
- [ ] Async batch processing with Celery + RabbitMQ for high-volume workloads

## Want to Contribute?

Open an issue or a PR. I'm happy to collaborate.

## License

MIT - use it, break it, fix it, ship it.

## Reach Me

**Tawanda Mudonhi** - [LinkedIn](https://www.linkedin.com/in/tawanda-mudonhi-5005b5203/) - [GitHub](https://github.com/Tawanda21)

---

*Built because African FinTech deserves tools that actually work.*
