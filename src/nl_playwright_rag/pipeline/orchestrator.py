from __future__ import annotations

from pathlib import Path

from ..config import Settings
from .ingest import ingest_project
from .nl_extractor import extract_natural_language_flows
from .playwright_generator import generate_playwright


def run_all(
    selenium_dir: str | Path,
    workspace: str | Path,
    output_dir: str | Path,
    settings: Settings,
    *,
    workers: int | None = None,
    force_nl: bool | None = None,
    cache_enabled: bool | None = None,
) -> None:
    ingest_project(selenium_dir, workspace, settings)
    extract_natural_language_flows(workspace, settings, workers=workers, force=force_nl, cache_enabled=cache_enabled)
    generate_playwright(workspace, output_dir, settings)


def run_module(
    selenium_dir: str | Path,
    workspace: str | Path,
    output_dir: str | Path,
    settings: Settings,
    module: str,
    *,
    workers: int | None = None,
    force_nl: bool | None = None,
    cache_enabled: bool | None = None,
) -> None:
    ingest_project(selenium_dir, workspace, settings)
    extract_natural_language_flows(workspace, settings, module=module, workers=workers, force=force_nl, cache_enabled=cache_enabled)
    generate_playwright(workspace, output_dir, settings, module=module)
