import importlib.metadata


def test_pdf_and_docx_parser_dependencies_are_packaged():
    requirements = importlib.metadata.requires("ml-job-swarm") or []

    assert any(requirement.lower().startswith("pymupdf") for requirement in requirements)
    assert any(
        requirement.lower().startswith("python-docx")
        for requirement in requirements
    )
