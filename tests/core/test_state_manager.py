import pytest
import shutil
from pathlib import Path
from src.core.state_manager import StateManager
from src.core.state_models import GlobalState, ForeshadowingItem, Status

@pytest.fixture
def temp_storage():
    storage = Path("tests/temp_data")
    if storage.exists():
        shutil.rmtree(storage)
    storage.mkdir(parents=True)
    yield storage
    shutil.rmtree(storage)

def test_save_and_load_state(temp_storage):
    manager = StateManager(storage_dir=str(temp_storage))
    state = GlobalState()
    
    # Add some data
    item = ForeshadowingItem(description="The hidden key", chapter_introduced=1)
    state.chekhov_register.add_item(item)
    state.time_ledger.advance_time(1)
    state.relationship_graph.update_relationship("Alice", "Bob", 10)
    
    manager.save_state(state, "test_state.json")
    
    loaded_state = manager.load_state("test_state.json")
    
    assert len(loaded_state.chekhov_register.items) == 1
    assert loaded_state.chekhov_register.items[0].description == "The hidden key"
    assert loaded_state.time_ledger.story_time_days == 1
    assert loaded_state.relationship_graph.get_relationship("Alice", "Bob") == 10

def test_load_nonexistent_returns_empty_state(temp_storage):
    manager = StateManager(storage_dir=str(temp_storage))
    state = manager.load_state("nonexistent.json")
    assert isinstance(state, GlobalState)
    assert len(state.chekhov_register.items) == 0
