import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch
from src.main import IterativeGenerationLoop
from src.core.state_models import GlobalState


@patch("src.main.Crew.kickoff")
def test_full_loop_logic(mock_kickoff, tmp_path):
    # Setup
    mock_kickoff.side_effect = [
        "Master Plot: A grand adventure.", # Master Plot
        "Constraint: Hero must find a key.", # Architect Ch 1
        "Outline: Hero enters the cave.",     # Director Ch 1
        "Text: He found a silver key.",      # Writer Ch 1
        "State Update: Added key to items.", # Observer Ch 1
        "Constraint: Hero must use the key.",# Architect Ch 2
        "Outline: Hero opens the door.",     # Director Ch 2
        "Text: The door opened.",            # Writer Ch 2
        "State Update: Key used."            # Observer Ch 2
    ]
    
    with patch("src.main.StateManager") as MockManager:
        # Mock state manager to use tmp_path
        manager_inst = MockManager.return_value
        manager_inst.storage_dir = tmp_path
        manager_inst.load_state.return_value = GlobalState()
        
        # Ensure data dir exists for master_plot.txt
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        master_plot_file = data_dir / "master_plot.txt"
        if master_plot_file.exists():
            master_plot_file.unlink()

        loop = IterativeGenerationLoop(total_chapters=2)
        # Manually set the mock manager
        loop.state_manager = manager_inst
        
        loop.run()
        
        # Master Plot (1) + 4 tasks per chapter * 2 chapters = 9
        assert mock_kickoff.call_count == 9
