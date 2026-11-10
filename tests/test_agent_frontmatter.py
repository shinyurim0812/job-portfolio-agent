"""에이전트·스킬 지침의 머리말(YAML)이 읽히는지. description의 'plan: ' 같은 콜론이 목록에서 에이전트를 사라지게 한 적이 있다."""
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted(ROOT.glob(".claude/agents/*.md")) + sorted(ROOT.glob(".claude/skills/*/SKILL.md"))


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.parent.name + "/" + p.name)
def test_frontmatter_parses_with_name_and_description(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert text.startswith("---\n"), "머리말이 없다"
    meta = yaml.safe_load(text.split("---\n", 2)[1])
    assert isinstance(meta, dict) and meta.get("name") and meta.get("description")


def test_files_found():
    assert len(FILES) >= 7
