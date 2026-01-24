from unittest.mock import patch
from src.main import IterativeGenerationLoop
from src.core.models import GlobalState


@patch("src.main.Crew.kickoff")
def test_full_loop_logic(mock_kickoff, tmp_path):
    # Setup
    mock_kickoff.side_effect = [
        "Master Plot: A grand adventure.",  # Master Plot
        "Constraint: Hero must find a key.",  # Architect Ch 1
        "Outline: Hero enters the cave.",  # Director Ch 1
        "Text: He found a silver key.",  # Writer Ch 1
        "State Update: Added key to items.",  # Observer Ch 1
        "Constraint: Hero must use the key.",  # Architect Ch 2
        "Outline: Hero opens the door.",  # Director Ch 2
        "Text: The door opened.",  # Writer Ch 2
        "State Update: Key used.",  # Observer Ch 2
    ]

    with patch("src.main.StateManager") as MockManager:
        # Mock state manager to use tmp_path
        manager_inst = MockManager.return_value
        manager_inst.storage_dir = tmp_path
        manager_inst.load_state.return_value = GlobalState()

        # Ensure data dir exists for master_plot.txt
        # data_dir logic is handled by loop using tmp_path now

        loop = IterativeGenerationLoop(total_chapters=2, data_dir=str(tmp_path))
        # Manually set the mock manager (though it would be created by init, we want our pre-configured mock)
        loop.state_manager = manager_inst

        loop.run()

        # Master Plot (1) + 4 tasks per chapter * 2 chapters = 9
        assert mock_kickoff.call_count == 9
