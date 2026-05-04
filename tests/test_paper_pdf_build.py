import importlib.util
from pathlib import Path


def _load_paper_pdf_module():
    module_path = Path("scripts/13_build_paper_pdf.py")
    spec = importlib.util.spec_from_file_location("build_paper_pdf", module_path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


paper_pdf = _load_paper_pdf_module()


def test_find_tex_engine_prefers_tectonic(monkeypatch) -> None:
    def fake_which(name: str) -> str | None:
        return f"/usr/bin/{name}" if name in {"tectonic", "latexmk"} else None

    monkeypatch.setattr(paper_pdf.shutil, "which", fake_which)

    assert paper_pdf.find_tex_engine() == "tectonic"


def test_find_tex_engine_falls_back_to_latexmk(monkeypatch) -> None:
    def fake_which(name: str) -> str | None:
        return "/usr/bin/latexmk" if name == "latexmk" else None

    monkeypatch.setattr(paper_pdf.shutil, "which", fake_which)

    assert paper_pdf.find_tex_engine() == "latexmk"


def test_build_paper_pdf_reports_missing_engine(tmp_path: Path, monkeypatch, capsys) -> None:
    paper_dir = tmp_path / "paper"
    paper_dir.mkdir()
    (paper_dir / "main.tex").write_text("\\documentclass{article}\\begin{document}x\\end{document}")
    monkeypatch.setattr(paper_pdf, "find_tex_engine", lambda: None)

    exit_code = paper_pdf.build_paper_pdf(paper_dir=paper_dir, build_dir=tmp_path / "build")

    assert exit_code == 2
    assert "No supported TeX engine found" in capsys.readouterr().err


def test_build_paper_pdf_rejects_unsupported_engine(tmp_path: Path, capsys) -> None:
    paper_dir = tmp_path / "paper"
    paper_dir.mkdir()
    (paper_dir / "main.tex").write_text("\\documentclass{article}\\begin{document}x\\end{document}")

    exit_code = paper_pdf.build_paper_pdf(
        paper_dir=paper_dir,
        build_dir=tmp_path / "build",
        engine="pdflatex",
    )

    assert exit_code == 2
    assert "Unsupported TeX engine" in capsys.readouterr().err
