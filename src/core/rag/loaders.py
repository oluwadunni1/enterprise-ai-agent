"""Document loaders — normalise every file type into LangChain Documents.

Every loaded Document must have these metadata fields:
    source_doc_id  — unique identifier derived from the filename
    doc_type       — hr_policy | contract | contract_template | annual_report | department_report
    department     — HR | FIN | PROC | OPS | TECH | LEGAL | EXEC | ALL
    allowed_roles  — list of role strings permitted to retrieve this chunk
    effective_date — ISO date string
    synthetic      — bool

Metadata is read from:
    1. YAML frontmatter (our synthetic .md docs) — primary source
    2. Filename-based inference (fallback for real documents)
    3. A manual override dict passed to load_document()
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document

logger = logging.getLogger("core.rag")

# All roles defined in the system — used as the default when a doc has no restriction
ALL_ROLES = ["junior_staff", "manager", "compliance_officer", "app_admin"]

# Mapping from filename keywords → doc_type
_DOC_TYPE_PATTERNS: list[tuple[str, str]] = [
    (r"hr_policy|employee_handbook|staff_handbook", "hr_policy"),
    (r"contract_template", "contract_template"),
    (r"contract", "contract"),
    (r"annual_report", "annual_report"),
    (r"dept_report|department_report|quarterly", "department_report"),
]

# Mapping from filename keywords → department code
_DEPT_PATTERNS: list[tuple[str, str]] = [
    (r"\bhr\b|human_resources", "HR"),
    (r"\bfin\b|finance", "FIN"),
    (r"\blegal\b|compliance", "LEGAL"),
    (r"\bops\b|operations", "OPS"),
    (r"\bproc\b|procurement", "PROC"),
    (r"\btech\b|technology", "TECH"),
    (r"\bexec\b|executive|annual_report", "EXEC"),
]


# ── YAML Frontmatter Parsing ────────────────────────────────────────────────


def _parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Extract YAML frontmatter and return (metadata_dict, body_text).

    Handles the ``---\\n...\\n---\\n`` delimited block at the top of markdown files.
    Returns ({}, text) if no frontmatter is found.
    """
    if not text.startswith("---"):
        return {}, text

    # Find the closing ---
    end_idx = text.find("\n---", 3)
    if end_idx == -1:
        return {}, text

    frontmatter_str = text[4:end_idx].strip()
    body = text[end_idx + 4:].lstrip("\n")

    metadata: dict[str, Any] = {}
    for line in frontmatter_str.splitlines():
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip().strip('"')

        # Handle list values like: allowed_roles: ["manager", "app_admin"]
        if value.startswith("[") and value.endswith("]"):
            items = re.findall(r'"([^"]+)"', value)
            metadata[key] = items if items else []
        elif value.lower() == "true":
            metadata[key] = True
        elif value.lower() == "false":
            metadata[key] = False
        else:
            metadata[key] = value

    return metadata, body


# ── Metadata Inference ──────────────────────────────────────────────────────


def _infer_doc_type(filename: str) -> str:
    """Infer doc_type from filename patterns."""
    name = filename.lower()
    for pattern, doc_type in _DOC_TYPE_PATTERNS:
        if re.search(pattern, name):
            return doc_type
    return "general"


def _infer_department(filename: str) -> str:
    """Infer department code from filename patterns."""
    name = filename.lower()
    for pattern, dept in _DEPT_PATTERNS:
        if re.search(pattern, name):
            return dept
    return "ALL"


def _infer_allowed_roles(doc_type: str, department: str) -> list[str]:
    """Infer allowed_roles based on doc_type and department."""
    if doc_type in ("annual_report", "department_report", "contract_template", "contract"):
        # Financial and contract documents: management and above only
        return ["manager", "compliance_officer", "app_admin"]
    # HR policies and general docs: all roles
    return ALL_ROLES


def _normalise_metadata(
    raw_meta: dict[str, Any],
    path: Path,
    overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Merge frontmatter + inference + overrides into a canonical metadata dict."""
    filename = path.stem.lower()

    doc_type = raw_meta.get("doc_type") or _infer_doc_type(filename)
    department = raw_meta.get("department") or _infer_department(filename)
    allowed_roles = raw_meta.get("allowed_roles") or _infer_allowed_roles(doc_type, department)
    effective_date = raw_meta.get("effective_date", "")
    synthetic = raw_meta.get("synthetic", False)
    title = raw_meta.get("title", path.stem.replace("_", " ").title())

    metadata: dict[str, Any] = {
        "source_doc_id": path.stem,
        "source_file": str(path),
        "doc_type": doc_type,
        "department": department,
        "allowed_roles": allowed_roles,
        "effective_date": effective_date,
        "synthetic": synthetic,
        "title": title,
    }

    if overrides:
        metadata.update(overrides)

    return metadata


# ── Loaders ─────────────────────────────────────────────────────────────────


def load_markdown(
    path: Path,
    overrides: dict[str, Any] | None = None,
) -> list[Document]:
    """Load a markdown file, extract YAML frontmatter, return one Document."""
    raw_text = path.read_text(encoding="utf-8")
    frontmatter_meta, body = _parse_frontmatter(raw_text)
    metadata = _normalise_metadata(frontmatter_meta, path, overrides)

    # Use full text (frontmatter stripped) as page_content
    doc = Document(page_content=body.strip(), metadata=metadata)
    logger.debug("Loaded markdown: %s (%d chars)", path.name, len(body))
    return [doc]


def load_pdf(
    path: Path,
    overrides: dict[str, Any] | None = None,
) -> list[Document]:
    """Load a PDF file using PyPDFLoader (one Document per page)."""
    loader = PyPDFLoader(str(path))
    pages = loader.load()

    # Normalise metadata on each page
    base_meta = _normalise_metadata({}, path, overrides)
    for i, page in enumerate(pages):
        page.metadata.update(base_meta)
        page.metadata["page"] = i + 1

    logger.debug("Loaded PDF: %s (%d pages)", path.name, len(pages))
    return pages


def load_text(
    path: Path,
    overrides: dict[str, Any] | None = None,
) -> list[Document]:
    """Load a plain text file using TextLoader."""
    loader = TextLoader(str(path), encoding="utf-8")
    docs = loader.load()
    base_meta = _normalise_metadata({}, path, overrides)
    for doc in docs:
        doc.metadata.update(base_meta)
    logger.debug("Loaded text: %s (%d chars)", path.name, sum(len(d.page_content) for d in docs))
    return docs


# ── Dispatcher ───────────────────────────────────────────────────────────────


_LOADER_MAP: dict[str, Any] = {
    ".md": load_markdown,
    ".txt": load_text,
    ".pdf": load_pdf,
}


def load_document(
    path: Path,
    overrides: dict[str, Any] | None = None,
) -> list[Document]:
    """Dispatch to the correct loader based on file extension.

    Args:
        path: Absolute path to the document.
        overrides: Metadata fields to override after loading (useful for
                   renaming counterparties in real CUAD contracts, e.g.
                   overrides={"department": "LEGAL"}).

    Returns:
        List of LangChain Documents with normalised metadata.

    Raises:
        ValueError: If the file extension is not supported.
    """
    suffix = path.suffix.lower()
    loader_fn = _LOADER_MAP.get(suffix)

    if loader_fn is None:
        raise ValueError(
            f"Unsupported file type '{suffix}' for '{path.name}'. "
            f"Supported types: {list(_LOADER_MAP.keys())}"
        )

    return loader_fn(path, overrides)


def load_directory(
    directory: Path,
    recursive: bool = True,
    overrides: dict[str, Any] | None = None,
) -> list[Document]:
    """Load all supported documents from a directory.

    Args:
        directory: Root directory to scan.
        recursive: If True, recurse into subdirectories.
        overrides: Metadata overrides applied to every document.

    Returns:
        Flat list of all loaded Documents.
    """
    pattern = "**/*" if recursive else "*"
    all_docs: list[Document] = []
    skipped = 0

    for path in sorted(directory.glob(pattern)):
        if not path.is_file():
            continue
        if path.suffix.lower() not in _LOADER_MAP:
            skipped += 1
            continue
        if path.name.startswith(".") or path.name.endswith(".gitkeep"):
            continue

        try:
            docs = load_document(path, overrides)
            all_docs.extend(docs)
        except Exception as e:
            logger.warning("Failed to load '%s': %s", path.name, e)

    logger.info(
        "Loaded %d documents from '%s' (skipped %d unsupported files)",
        len(all_docs),
        directory,
        skipped,
    )
    return all_docs
