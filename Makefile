PYTHON ?= C:/Users/mirok/AppData/Local/Programs/Python/Python314/python.exe

.PHONY: frontend-setup frontend-run backend-run test

frontend-setup:
	pwsh -ExecutionPolicy Bypass -File ./scripts/setup_frontend_env.ps1

frontend-run:
	pwsh -ExecutionPolicy Bypass -File ./scripts/run_frontend.ps1

backend-run:
	$(PYTHON) -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

test:
	$(PYTHON) -m pytest -q
