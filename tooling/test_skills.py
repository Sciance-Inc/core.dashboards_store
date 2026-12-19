"""Local regression checks for the Core skills. Run with the Core dev environment."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from cookiecutter.main import cookiecutter
import yaml


ROOT = Path(__file__).resolve().parents[1]
SKILLS = Path(".agents/skills")
OPS = SKILLS / "pbit-edit/scripts"
BOOTSTRAP = SKILLS / "pbit-create/scripts/bootstrap_dashboard.py"
MODELS = SKILLS / "dbt-model/scripts/check_models.py"
GABARIT = Path("reporting/gabarit_tdb/gabarit.pbit")


class TestSkills(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)

    def run_script(self, *args, cwd=ROOT, error=None):
        proc = subprocess.run(
            [sys.executable, *args], cwd=cwd, text=True, capture_output=True
        )
        if error:
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(error, proc.stderr + proc.stdout)
        else:
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)

    def test_scaffold_and_install(self):
        core = self.temp / "core"
        for folder in (SKILLS, Path("tooling/template"), GABARIT.parent):
            shutil.copytree(ROOT / folder, core / folder)
        for file in ("dbt_project.yml", "tooling/install_skills.py"):
            shutil.copy(ROOT / file, core / file)
        args = (BOOTSTRAP, "educ_serv", "attendance_review", "attrev")
        self.run_script(*args, cwd=core)
        self.run_script(*args, cwd=core, error="already registered")
        report = core / "reporting/educ_serv/attendance_review/attendance_review.pbit"
        self.assertEqual(report.read_bytes(), (ROOT / GABARIT).read_bytes())
        tree = core / "models/dashboards/educ_serv/attendance_review"
        self.assertEqual(
            {p.name for p in tree.iterdir()},
            {"features", "staging", "dimensions", "pbi_tables"},
        )

        def entry(root):
            cfg = yaml.safe_load((root / "dbt_project.yml").read_text())
            return cfg["models"]["core_dashboards_store"]["dashboards"]["educ_serv"][
                "attendance_review"
            ]

        self.assertEqual(entry(core)["+schema"], "dashboard_attendance_review")
        self.assertEqual(entry(core)["+tags"], ["attendance_review"])
        self.assertIn(
            "stamp_model('dashboard_attendance_review')",
            entry(core)["pbi_tables"]["+post-hook"][0],
        )
        css = Path(
            cookiecutter(
                str(core / "tooling/template"),
                no_input=True,
                output_dir=str(self.temp),
                default_config={"replay_dir": str(self.temp / "replay")},
            )
        )
        self.assertFalse(entry(css)["+enabled"])
        pkg = css / "dbt_packages/core_dashboards_store"
        pkg.parent.mkdir(exist_ok=True)
        core.rename(pkg)
        installer = pkg / "tooling/install_skills.py"
        self.run_script(installer, cwd=css)
        self.run_script(installer, cwd=css)
        expected = {
            "dashboard-install",
            "field-scout",
            "dbt-model",
            "pbit-create",
            "pbit-edit",
            "pbit-review",
        }
        self.assertEqual({p.name for p in (css / SKILLS).iterdir()}, expected)
        ignored = (css / ".gitignore").read_text().splitlines()
        for name in expected:
            self.assertIn(f"/.agents/skills/{name}", ignored)
            skill = css / SKILLS / name
            self.assertTrue(skill.samefile(pkg / SKILLS / name))
            metadata = (
                (skill / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
            )
            self.assertEqual(yaml.safe_load(metadata)["name"], name)
            ui = yaml.safe_load(
                (skill / "agents/openai.yaml").read_text(encoding="utf-8")
            )
            self.assertIn("$" + name, ui["interface"]["default_prompt"])
        (pkg / SKILLS / "example-skill").mkdir()
        (pkg / SKILLS / "example-skill/SKILL.md").touch()
        (css / SKILLS / "example-skill").mkdir()
        self.run_script(installer, cwd=css, error="left untouched")

    def test_dashboard_install_guides(self):
        skill = ROOT / SKILLS / "dashboard-install"
        index = (skill / "SKILL.md").read_text(encoding="utf-8")
        project = yaml.safe_load((ROOT / "dbt_project.yml").read_text())
        dashboards = project["models"]["core_dashboards_store"]["dashboards"]
        for domain, entries in dashboards.items():
            for slug, config in entries.items():
                if slug.startswith("+"):
                    continue
                with self.subTest(dashboard=slug):
                    guide = Path("references") / f"{slug}.md"
                    self.assertIn(f"]({guide.as_posix()})", index)
                    body = (skill / guide).read_text(encoding="utf-8")
                    self.assertIn(f"dashboards.{domain}.{slug}", body)
                    self.assertIn(slug, config["+tags"])
                    self.assertIn(f"+tag:{slug}", body)
                    folder = ROOT / "reporting" / domain / slug
                    self.assertTrue(
                        any(
                            p.relative_to(ROOT).as_posix() in body
                            for p in folder.glob("*.pbit")
                        ),
                        f"Missing PBIT reference for {slug}",
                    )

    def test_sql_conventions(self):
        core = self.temp
        shutil.copy(ROOT / "dbt_project.yml", core)
        shutil.copytree(ROOT / "tooling/licence", core / "tooling/licence")
        model = Path(
            "models/dashboards/educ_serv/absenteeism/pbi_tables/abstsm_report_filters.sql"
        )
        (core / model.parent).mkdir(parents=True)
        shutil.copy(ROOT / model.with_name("schema.yml"), core / model.parent)
        original = (ROOT / model).read_text()
        (core / model).write_text(original)
        self.run_script(ROOT / MODELS, model, cwd=core)
        wrong_name = model.with_name("wrong_report_filters.sql")
        (core / wrong_name).write_text(original)
        self.run_script(
            ROOT / MODELS, wrong_name, cwd=core, error="dashboard-prefixes.yml"
        )
        for old, new, msg in [
            ('alias="report_filters"', 'alias="wrong"', "expected config"),
            ("config(", 'config(schema="wrong", tags=["bad"], ', "dbt_project.yml"),
            ("Copyright", "Missing", "sql-header.txt"),
            ("select", "SELECT   ", "failed formatting check"),
        ]:
            (core / model).write_text(original.replace(old, new))
            self.run_script(ROOT / MODELS, model, cwd=core, error=msg)

    def test_gabarit(self):
        candidate = self.temp / "new.pbit"
        self.run_script(
            OPS / "patch_gabarit.py",
            GABARIT,
            candidate,
            "--dashboard-suffix",
            "_dashboard_attendance_review",
            "--stamper-dashboard",
            "dashboard_attendance_review",
            "--table-name",
            "report_filters",
        )
        self.run_script(
            OPS / "validate_pbit.py",
            candidate,
            "--baseline",
            GABARIT,
            "--dashboard",
            "attendance_review",
        )
        self.run_script(
            OPS / "validate_pbit.py",
            candidate,
            "--dashboard",
            "other",
            error="incorrect schema suffix",
        )
        self.run_script(
            OPS / "patch_gabarit.py", candidate, candidate, error="in place"
        )

    def test_shape_title_apostrophes(self):
        sys.path.insert(0, str(ROOT / OPS))
        self.addCleanup(sys.path.pop, 0)
        from validate_pbit import inventory

        source = ROOT / GABARIT
        for old, new, expected in [
            ("H1 Section", "L'école", "'L''école'"),
            ("L'école", "L'avis de l'école", "'L''avis de l''école'"),
        ]:
            candidate = self.temp / f"{new}.pbit"
            self.run_script(
                OPS / "patch_gabarit.py",
                source,
                candidate,
                "--replace-text",
                f"{old}={new}",
            )
            titles = [
                obj["properties"]["text"]["expr"]["Literal"]["Value"]
                for cfg in inventory(candidate)["visuals"].values()
                for obj in cfg.get("singleVisual", {})
                .get("objects", {})
                .get("text", [])
                if "text" in obj.get("properties", {})
            ]
            self.assertIn(expected, titles)
            source = candidate

    def test_broken_sync(self):
        sys.path.insert(0, str(ROOT / OPS))
        self.addCleanup(sys.path.pop, 0)
        from validate_pbit import check_slicer, inventory

        report = inventory(
            ROOT / "reporting/human_resources/efficacite/efficacite.pbit"
        )
        for (page, _), cfg in report["visuals"].items():
            sync = cfg.get("singleVisual", {}).get("syncGroup", {})
            if (
                report["pages"][page] == "Trajectoire"
                and sync.get("groupName") == "type_indice"
            ):
                sync["filterChanges"] = False
        with self.assertRaisesRegex(ValueError, "sync disabled"):
            check_slicer(
                report,
                "eff_report_indices_besoin.type_indice",
                "ACP",
                ["Efficacité", "Comparable", "Trajectoire"],
            )

    def test_slicer(self):
        args = (
            OPS / "validate_pbit.py",
            "reporting/human_resources/efficacite/efficacite.pbit",
            "--dashboard",
            "efficacite",
            "--slicer",
            "eff_report_indices_besoin.type_indice",
        )
        pages = ("Efficacité", "Comparable", "Trajectoire")
        self.run_script(*args, "ACP", *pages)
        self.run_script(*args, "IMSE", *pages, error="wrong default")


if __name__ == "__main__":
    unittest.main()
