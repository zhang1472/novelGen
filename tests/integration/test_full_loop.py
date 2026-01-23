import pytest
from unittest.mock import MagicMock, patch
from src.main import IterativeGenerationLoop
from src.core.state_models import GlobalState

@patch("src.main.Crew.kickoff")
def test_full_loop_logic(mock_kickoff, tmp_path):
    # Setup
    mock_kickoff.side_effect = [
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
        
        loop = IterativeGenerationLoop(total_chapters=2)
        # Manually set the mock manager
        loop.state_manager = manager_inst
        
        loop.run()
        
        # Check if kickoff was called 4 times per chapter * 2 chapters = 8
        assert mock_kickoff.call_count == 8
        
        # Check if save_state was called twice
        assert manager_inst.save_state.call_count == 2
