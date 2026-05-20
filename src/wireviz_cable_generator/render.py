from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def render_wireviz(yaml_path: str | Path, svg_dir: str | Path, html_dir: str | Path) -> list[str]:
    executable = shutil.which("wireviz")
    if not executable:
        return ["wireviz executable not found; skipped SVG/HTML rendering"]

    yaml_path = Path(yaml_path)
    svg_path = Path(svg_dir) / f"{yaml_path.stem}.svg"
    html_path = Path(html_dir) / f"{yaml_path.stem}.html"
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.parent.mkdir(parents=True, exist_ok=True)

    warnings: list[str] = []
    for output_path in [svg_path, html_path]:
        result = subprocess.run(
            [executable, str(yaml_path), "-o", str(output_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip()
            warnings.append(f"wireviz render failed for {output_path.name}: {detail}")
    return warnings
