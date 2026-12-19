"""Link this Core revision's skills into the current CSS project."""

import os
from pathlib import Path
import subprocess


def install(core: Path, css: Path) -> None:
    if not (css / "dbt_project.yml").is_file() or css.resolve() == core.resolve():
        raise SystemExit("Run this command from the root of a CSS dbt project.")
    source = core / ".agents" / "skills"
    skills = sorted(p.parent for p in source.glob("*/SKILL.md"))
    if not skills:
        raise SystemExit(f"No Core skills found in {source}")
    destination = css / ".agents" / "skills"
    destination.mkdir(parents=True, exist_ok=True)
    links = {destination / skill.name: skill for skill in skills}
    for link, skill in links.items():
        if os.path.lexists(link) and link.resolve() != skill.resolve():
            raise SystemExit(f"Existing skill left untouched: {link}")
    for link, skill in links.items():
        if link.exists():
            continue
        if os.name == "nt":
            # Directory junctions work on Windows without Developer Mode.
            subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    "New-Item -ItemType Junction -Path $env:SKILL_LINK -Target $env:SKILL_SOURCE -ErrorAction Stop",
                ],
                env={**os.environ, "SKILL_LINK": str(link), "SKILL_SOURCE": str(skill)},
                check=True,
            )
        else:
            link.symlink_to(
                os.path.relpath(skill, link.parent), target_is_directory=True
            )
        print(link)


if __name__ == "__main__":
    # Keep the dbt_packages path even when dbt links a local dependency.
    install(Path(__file__).absolute().parents[1], Path.cwd())
