"""Campaign project configuration and root discovery.

A *campaign* is a directory containing ``hunch_project.yaml`` plus
``experiments/``, ``rubrics/``, and optionally ``providers/``.
The CLI and MCP server resolve the campaign root from ``--root``,
``HUNCH_KIT_WORKSPACE``, or by walking upward from the current
working directory for ``hunch_project.yaml``.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, TextIO, TypedDict

import yaml

from ._local_files import is_local_file, local_files

PROJECT_FILENAME = "hunch_project.yaml"


class ImageMask(TypedDict):
    pixel_sha256: str
    rectangle: list[int] | None


@dataclass
class ProjectConfig:
    """Campaign-level defaults stored in ``hunch_project.yaml``."""

    name: str = ""
    description: str = ""
    default_provider: str = "echo"
    default_rubric: str = ""
    providers_path: str = "providers"
    blind_image_masks: dict[str, ImageMask | list[int]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v or v == 0}

    def save(self, campaign_root: Path) -> Path:
        campaign_root = Path(campaign_root)
        campaign_root.mkdir(parents=True, exist_ok=True)
        path = campaign_root / PROJECT_FILENAME
        path.write_text(
            yaml.dump(
                self.to_dict(),
                default_flow_style=False,
                sort_keys=False,
                allow_unicode=True,
            ),
            encoding="utf-8",
        )
        return path

    @classmethod
    def load(cls, campaign_root: Path) -> ProjectConfig:
        path = Path(campaign_root) / PROJECT_FILENAME
        if not path.is_file():
            return cls()
        with path.open(encoding="utf-8") as stream:
            return cls._from_stream(stream)

    @classmethod
    def load_local(cls, campaign_root: Path) -> ProjectConfig:
        """Read campaign metadata for an export confined to local files."""
        for _, stream in local_files(campaign_root, PROJECT_FILENAME):
            return cls._from_stream(stream)
        return cls()

    @classmethod
    def _from_stream(cls, stream: TextIO) -> ProjectConfig:
        data = yaml.safe_load(stream) or {}
        known = {f.name for f in cls.__dataclass_fields__.values()}
        return cls(**{k: v for k, v in data.items() if k in known})


def find_project_root(start: Path | None = None, *, local_only: bool = False) -> Path | None:
    """Walk upward from *start* (or cwd) until ``hunch_project.yaml`` is found.

    A local-only search skips linked markers and returns None when no
    marker is found. It raises OSError when a regular marker exists
    but cannot be opened for permission or sharing lock reasons.
    """
    current = Path(start or Path.cwd()).resolve()
    is_marker = is_local_file if local_only else Path.is_file
    for parent in [current, *current.parents]:
        if is_marker(parent / PROJECT_FILENAME):
            return parent
    return None


def resolve_campaign_root(
    *,
    explicit: str | Path | None = None,
    start: Path | None = None,
    local_only: bool = False,
) -> Path:
    """Resolve the campaign directory.

    1. If *explicit* is set, return it as a resolved path.
    2. Else if ``find_project_root(start or cwd)`` finds a file, return it.
    3. Else return ``Path.cwd().resolve()``.
    """
    if explicit is not None and str(explicit).strip():
        return Path(explicit).expanduser().resolve()
    found = find_project_root(start or Path.cwd(), local_only=local_only)
    if found is not None:
        return found
    return Path.cwd().resolve()


def infer_campaign_root_from_experiment_dir(experiment_dir: Path) -> Path:
    """Infer campaign root from an experiment folder (``.../experiments/<id>``)."""
    experiment_dir = Path(experiment_dir).resolve()
    found = find_project_root(experiment_dir)
    if found is not None:
        return found
    parent = experiment_dir.parent
    if parent.name == "experiments":
        return parent.parent
    return parent


def providers_dir(campaign_root: Path, config: ProjectConfig | None = None) -> Path:
    """Absolute path to the local providers package directory."""
    cfg = config if config is not None else ProjectConfig.load(campaign_root)
    return (Path(campaign_root) / cfg.providers_path).resolve()
