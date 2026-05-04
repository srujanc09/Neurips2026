.PHONY: install fix-uv-editable test lint format-check format type quality validate summarize tables figures ceas-examples agreement citations gate-report seed-report seed-template seed-assets assets reviewer-package adjudication-report paper-pdf clean

UV_RUN := uv run --no-sync

install:
	uv sync --all-extras --no-editable --reinstall-package claim-evidence-alignment
	$(MAKE) fix-uv-editable

fix-uv-editable:
	@if command -v chflags >/dev/null 2>&1; then \
		find .venv/lib -name '_editable_impl_*.pth' -exec chflags nohidden {} \; 2>/dev/null || true; \
	fi

test:
	$(UV_RUN) pytest

lint:
	$(UV_RUN) ruff check src tests scripts

format-check:
	$(UV_RUN) ruff format --check src tests scripts

format:
	$(UV_RUN) ruff format src tests scripts

type:
	$(UV_RUN) mypy src/ceas

quality: fix-uv-editable lint format-check type test

validate:
	PYTHONPATH=src $(UV_RUN) python scripts/00_validate_audit.py

summarize:
	PYTHONPATH=src $(UV_RUN) python scripts/01_summarize_audit.py

tables:
	PYTHONPATH=src $(UV_RUN) python scripts/02_render_tables.py

figures:
	PYTHONPATH=src $(UV_RUN) python scripts/03_render_figures.py

ceas-examples:
	PYTHONPATH=src $(UV_RUN) python scripts/04_render_ceas_examples.py

agreement:
	PYTHONPATH=src $(UV_RUN) python scripts/06_agreement.py

citations:
	PYTHONPATH=src $(UV_RUN) python scripts/07_validate_citations.py

gate-report:
	PYTHONPATH=src $(UV_RUN) python scripts/08_gate_report.py

seed-report:
	PYTHONPATH=src $(UV_RUN) python scripts/09_seed_report.py

seed-template:
	PYTHONPATH=src $(UV_RUN) python scripts/09_seed_report.py --default-template

seed-assets:
	PYTHONPATH=src $(UV_RUN) python scripts/10_build_seed_assets.py

assets:
	PYTHONPATH=src $(UV_RUN) python scripts/05_build_paper_assets.py

reviewer-package:
	PYTHONPATH=src $(UV_RUN) python scripts/11_build_reviewer_package.py

adjudication-report:
	PYTHONPATH=src $(UV_RUN) python scripts/12_adjudication_report.py

paper-pdf:
	PYTHONPATH=src $(UV_RUN) python scripts/13_build_paper_pdf.py

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache outputs/* paper/build
