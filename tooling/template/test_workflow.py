"""Check the dbt targets in a generated CSS project without publishing images."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from cookiecutter.main import cookiecutter


def check_workflow(project):
    workflow = yaml.safe_load((project / ".github/workflows/build_docker.yml").read_text())
    profile = yaml.safe_load((project / "depechecode/deployment_profiles.yml").read_text())
    steps = workflow["jobs"]["extract_metadata"]["steps"]
    script = next(step["run"] for step in steps if step.get("id") == "branch")

    for ref, head, target, deploy in [
        ("refs/pull/2/merge", "feat/indices", "develop", "false"),
        ("refs/pull/3/merge", "master", "develop", "false"),
        ("refs/heads/fix/ci", "", "develop", "false"),
        ("refs/tags/master", "", "develop", "false"),
        ("refs/heads/develop", "", "develop", "true"),
        ("refs/heads/staging", "", "staging", "true"),
        ("refs/heads/main", "", "main", "true"),
        ("refs/heads/master", "", "master", "true"),
    ]:
        name = ref.split("/", 2)[2]
        output = subprocess.check_output(
            ["bash", "-ec", script],
            env={
                "GITHUB_REF": ref,
                "GITHUB_REF_NAME": name,
                "GITHUB_HEAD_REF": head,
                "GITHUB_OUTPUT": "/dev/stdout",
            },
            text=True,
        )
        assert dict(line.split("=", 1) for line in output.splitlines()) == {
            "target_branch": (head or name).replace("/", "-"),
            "dbt_target": target,
            "deploy": deploy,
        }, ref
        assert target in profile["etl_profile"]["outputs"]


def test_generated_workflow():
    with TemporaryDirectory() as output:
        project = cookiecutter(
            str(Path(__file__).resolve().parent), no_input=True, output_dir=output
        )
        check_workflow(Path(project))


if __name__ == "__main__":
    test_generated_workflow()
