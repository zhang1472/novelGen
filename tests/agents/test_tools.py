import pytest
from pathlib import Path
from src.agents.tools import (
    ReadChekhovRegisterTool,
    UpdateChekhovRegisterTool,
    ReadTimeLedgerTool,
    UpdateTimeLedgerTool,
    ReadRelationshipGraphTool,
    UpdateRelationshipGraphTool,
    ReadChapterTextTool,
)
from src.core.models import GlobalState


@pytest.fixture
def state():
    return GlobalState()


def test_chekhov_tools(state):
    read_tool = ReadChekhovRegisterTool(state=state)
    update_tool = UpdateChekhovRegisterTool(state=state)

    assert "empty" in read_tool._run()

    update_res = update_tool._run(description="Mysterious Letter", chapter=1)
    assert "Added new item" in update_res

    res = read_tool._run()
    assert "Mysterious Letter" in res

    # Extract ID from update_res
    item_id = update_res.split("(ID: ")[1].rstrip(")")
    update_tool._run(description="", status="RESOLVED", item_id=item_id, chapter=2)

    res = read_tool._run()
    assert "RESOLVED" in res


def test_time_tools(state):
    read_tool = ReadTimeLedgerTool(state=state)
    update_tool = UpdateTimeLedgerTool(state=state)

    update_tool._run(days=5, chapter=1, summary="The journey begins")
    res = read_tool._run()
    assert "5 days" in res
    assert "The journey begins" in res


def test_relationship_tools(state):
    read_tool = ReadRelationshipGraphTool(state=state)
    update_tool = UpdateRelationshipGraphTool(state=state)

    update_tool._run(
        source="Alice", target="Bob", delta=10, chapter=1, dimension="trust"
    )
    res = read_tool._run()

    # Expected output format:
    # Alice -> Bob:
    #   - trust: 10 [Ch1]

    assert "Alice -> Bob:" in res
    assert "trust: 10 [Ch1]" in res


def test_chapter_text_tool(state, tmp_path):
    # Mock data directory
    data_dir = Path("data") / "chapters"
    data_dir.mkdir(parents=True, exist_ok=True)

    chapter_file = data_dir / "chapter_99.md"
    chapter_file.write_text("This is the text of chapter 99.", encoding="utf-8")

    try:
        tool = ReadChapterTextTool(state=state)
        res = tool._run(chapter_number=99)
        assert "--- CHAPTER 99 TEXT ---" in res
        assert "This is the text of chapter 99." in res

        # Test missing chapter
        res_missing = tool._run(chapter_number=100)
        assert "Chapter 100 text not found" in res_missing
    finally:
        # Cleanup
        if chapter_file.exists():
            chapter_file.unlink()
