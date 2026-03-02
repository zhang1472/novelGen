from unittest.mock import patch

from src.core.orchestrator import StoryOrchestrator


def _master_plot_json() -> str:
    return """
{
  "vision": "A reluctant hero uncovers a buried conspiracy.",
  "arc": "Fear to responsibility.",
  "theme": "Truth demands sacrifice.",
  "chapters": [
    {
      "chapter_number": 1,
      "title": "Ashes",
      "summary": "Inciting incident and first clue.",
      "goal": "Hook the protagonist into action.",
      "conflict": "Self-preservation vs moral duty.",
      "turning_point": "A witness disappears.",
      "scenes": [
        {
          "scene_number": 1,
          "purpose": "Trigger mystery",
          "pov": "Alex",
          "setting": "Night market",
          "beats": ["Explosion", "Crowd panic", "Found ledger"],
          "outcome": "Alex keeps the ledger."
        }
      ]
    }
  ]
}
""".strip()


def _chapter_plan_json(chapter: int) -> str:
    return f"""
{{
  "chapter_number": {chapter},
  "title": "Chapter {chapter}",
  "summary": "Progresses investigation.",
  "goal": "Advance plot.",
  "conflict": "External pressure rises.",
  "turning_point": "Key clue changes stakes.",
  "scenes": [
    {{
      "scene_number": 1,
      "purpose": "Escalate conflict",
      "pov": "Alex",
      "setting": "Warehouse",
      "beats": ["Sneak in", "Discovery", "Escape"],
      "outcome": "Alex survives and gains evidence."
    }}
  ]
}}
""".strip()


def _review(status: str, feedback: str = "") -> str:
    return (
        "{"
        f'"status":"{status}",'
        f'"feedback":"{feedback}",'
        '"issues":[],'
        '"required_fixes":[]'
        "}"
    )


@patch("src.core.orchestrator.Crew.kickoff")
def test_full_loop_json_contract(mock_kickoff, tmp_path):
    mock_kickoff.side_effect = [
        _master_plot_json(),  # Director master plot
        _review("APPROVE"),  # Architect review for master plot
        '{"chapter_number":1,"constraints":["No deus ex machina"],"required_foreshadowing":[],"continuity_checks":[]}',  # Architect constraints ch1
        _chapter_plan_json(1),  # Director outline ch1
        _review("APPROVE"),  # Architect review ch1
        "Draft chapter 1 text.",  # Writer ch1
        _review("APPROVE"),  # Logic review ch1
        "Polished chapter 1 text.",  # Style editor ch1
        "Observer update ch1.",  # Observer ch1
        '{"chapter_number":2,"constraints":["Reveal the ledger clue"],"required_foreshadowing":[],"continuity_checks":[]}',  # Architect constraints ch2
        _chapter_plan_json(2),  # Director outline ch2
        _review("APPROVE"),  # Architect review ch2
        "Draft chapter 2 text.",  # Writer ch2
        _review("APPROVE"),  # Logic review ch2
        "Polished chapter 2 text.",  # Style editor ch2
        "Observer update ch2.",  # Observer ch2
    ]

    loop = StoryOrchestrator(total_chapters=2, data_dir=str(tmp_path))
    loop.run_chapter_loop()

    assert (tmp_path / "master_plot.json").exists()
    assert (tmp_path / "master_plot.txt").exists()
    assert (tmp_path / "chapters" / "chapter_1.md").exists()
    assert (tmp_path / "chapters" / "chapter_2.md").exists()
    assert mock_kickoff.call_count == 16


@patch("src.core.orchestrator.Crew.kickoff")
def test_master_plot_invalid_json_retries(mock_kickoff, tmp_path):
    mock_kickoff.side_effect = [
        "not-json-master-plot",  # Director master plot attempt 1 (invalid)
        _master_plot_json(),  # Director master plot attempt 2 (valid)
        _review("APPROVE"),  # Architect review
        '{"chapter_number":1,"constraints":["Keep continuity"],"required_foreshadowing":[],"continuity_checks":[]}',  # Architect constraints
        _chapter_plan_json(1),  # Director outline
        _review("APPROVE"),  # Architect review outline
        "Draft chapter text.",
        "APPROVE",  # Legacy fallback for logic review
        "Polished chapter text.",
        "Observer update.",
    ]

    loop = StoryOrchestrator(total_chapters=1, data_dir=str(tmp_path))
    loop.run_chapter_loop()

    assert (tmp_path / "master_plot.json").exists()
    assert mock_kickoff.call_count == 10
