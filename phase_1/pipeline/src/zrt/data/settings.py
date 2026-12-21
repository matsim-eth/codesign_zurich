"""Personal settings of one collaborator (phase_1/settings.local.yaml)."""
from __future__ import annotations

from pathlib import Path

import yaml

from .common import Model

_TEMPLATE = Path("phase_1") / "settings.template.yaml"
_LOCAL = Path("phase_1") / "settings.local.yaml"


class PersonalSettings(Model):
    euler_user: str | None = None
    ssh_auth_sock: str | None = None
    euler_share: str = "public"
    runs_root: str | None = None
    scenario_dir: str | None = None
    results_store_dir: str | None = None
    local_cache_dir: str = "~/.cache/zrt"        # raw outputs of the runs; never inside a git repository
    jar_path: str = "$HOME/codesign_zurich/switzerland/target/switzerland.jar"

    @classmethod
    def load(cls, path: Path | None = None) -> PersonalSettings:
        """Read the settings file; keys with null values are dropped, so the defaults apply."""
        if path is None:
            start = Path.cwd().resolve()
            root = next((p for p in [start, *start.parents] if (p / _TEMPLATE).is_file()), None)
            if root is None:
                raise FileNotFoundError(
                    f"no folder above {start} holds {_TEMPLATE.as_posix()}; "
                    f"run from the repository or pass the path of {_LOCAL.name}"
                )
            path = root / _LOCAL
        path = Path(path)
        if not path.is_file():
            template = path.with_name("settings.template.yaml")
            raise FileNotFoundError(
                f"personal settings not found: expected {path}. "
                f"Create it with: cp {template.as_posix()} {path.as_posix()} "
                f"(phase_1/requirements.md, section 2)"
            )
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return cls.model_validate({k: v for k, v in data.items() if v is not None})

    def require(self, *names: str) -> None:
        """Raise ValueError listing every named setting that is not set."""
        missing = [n for n in names if getattr(self, n) is None]
        if missing:
            raise ValueError(f"missing personal settings: {', '.join(missing)} (phase_1/settings.local.yaml)")
