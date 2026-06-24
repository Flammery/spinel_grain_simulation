"""Portable project-root and output path handling."""

from dataclasses import dataclass
from pathlib import Path


CASE_SUBDIRECTORIES = ("cae", "input", "logs", "odb", "figures", "tables", "reports")


def find_project_root(start=None):
    """Find the nearest parent containing `AGENTS.md` and `configs`."""
    current = Path.cwd() if start is None else Path(start)
    current = current.resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current,) + tuple(current.parents):
        if (candidate / "AGENTS.md").is_file() and (candidate / "configs").is_dir():
            return candidate
    raise FileNotFoundError(
        "Project root not found from {}; expected AGENTS.md and configs/".format(
            current
        )
    )


@dataclass(frozen=True)
class ProjectPaths:
    """Canonical paths rooted at a discovered or supplied project directory."""

    root: Path

    @classmethod
    def discover(cls, start=None):
        """Construct paths by finding the nearest project root."""
        return cls(find_project_root(start))

    @property
    def configs(self):
        """Configuration directory."""
        return self.root / "configs"

    @property
    def outputs(self):
        """Generated output directory."""
        return self.root / "outputs"

    @property
    def temporary(self):
        """Disposable temporary directory."""
        return self.root / "tmp"

    def case_output(self, case_name, create=False):
        """Return a confined output path and optionally create it."""
        if not isinstance(case_name, str) or not case_name:
            raise ValueError("case_name must be a non-empty string")
        if case_name in {".", ".."} or Path(case_name).name != case_name:
            raise ValueError("case_name must be one safe path segment")
        path = self.outputs / case_name
        if create:
            path.mkdir(parents=True, exist_ok=False)
            for name in CASE_SUBDIRECTORIES:
                (path / name).mkdir()
        return path

    def case_artifacts(self, case_name):
        """Return canonical files/directories for one isolated case."""
        root = self.case_output(case_name)
        values = {name: root / name for name in CASE_SUBDIRECTORIES}
        values.update({
            "root": root,
            "manifest": root / "manifest.json",
            "resolved_config": root / "config_resolved.json",
        })
        return values
