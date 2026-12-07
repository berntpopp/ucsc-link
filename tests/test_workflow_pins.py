"""Release workflow pins must track the trusted fleet revisions.

The router pin lives only in the workflows, so a Dependabot bump needs no test edit.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETUP_UV_SHA = "68559e99cc807c1eb7e9238fd43a15bba460eec2"
ROUTER_REF = "berntpopp/genefoundry-router/.github/workflows/"
PINNED = re.compile(r"@(?P<sha>[0-9a-f]{40})(?:\s+#\s*(?P<comment>.*\S))?\s*$")
CODEQL_SHA = "33d7b85da1a04171e211befe2c739303b9a4c066"


def test_release_workflows_pin_the_trusted_actions() -> None:
    workflows = ROOT / ".github" / "workflows"
    assert SETUP_UV_SHA in (workflows / "ci.yml").read_text(encoding="utf-8")
    security_text = (workflows / "security.yml").read_text(encoding="utf-8")
    assert security_text.count(CODEQL_SHA) == 2


def test_all_router_reusable_workflows_use_one_immutable_trusted_builder() -> None:
    """Every router reference is a full commit SHA, and all share one SHA and comment."""
    pins: set[tuple[str, str | None]] = set()
    builders: set[str] = set()
    for path in sorted((ROOT / ".github").rglob("*.y*ml")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if ROUTER_REF not in line:
                continue
            match = PINNED.search(line)
            assert match, f"{path.name}:{number} must pin the router to a full 40-hex SHA"
            pins.add((match["sha"], match["comment"]))
            builders.add(line.split(ROUTER_REF, 1)[1].split("@", 1)[0])

    assert {"_container-ci.yml", "_container-release.yml"} <= builders
    assert len(pins) == 1, f"router references disagree: {sorted(pins, key=str)}"
