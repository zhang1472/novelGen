from src.core.state_models import (
    ChekhovRegister,
    TimeLedger,
    RelationshipGraph,
    ForeshadowingItem,
    Status,
)


def test_chekhov_register_add_and_update():
    register = ChekhovRegister()
    item = ForeshadowingItem(
        description="A loaded gun in the drawer",
        status=Status.OPEN,
        chapter_introduced=1,
    )
    register.add_item(item)
    assert len(register.items) == 1
    assert register.items[0].status == Status.OPEN

    register.update_status(item.id, Status.RESOLVED, chapter_resolved=3)
    assert register.items[0].status == Status.RESOLVED
    assert register.items[0].chapter_resolved == 3


def test_time_ledger_advance():
    ledger = TimeLedger()
    assert ledger.story_time_days == 0

    ledger.advance_time(days=2)
    assert ledger.story_time_days == 2

    ledger.record_discourse_step(chapter=1, summary="Introduction")
    assert len(ledger.discourse_log) == 1
    assert ledger.discourse_log[0]["chapter"] == 1


def test_relationship_graph_update():
    graph = RelationshipGraph()
    graph.update_relationship("Alice", "Bob", 5)  # Alice likes Bob (+5)

    score = graph.get_relationship("Alice", "Bob")
    assert score == 5

    # Test asymmetry
    assert graph.get_relationship("Bob", "Alice") == 0  # Default neutral

    graph.update_relationship("Alice", "Bob", -2)  # Something bad happens
    assert (
        graph.get_relationship("Alice", "Bob") == 3
    )  # Cumulative? Or set? Usually set for simple graphs, but let's assume 'set' for now or 'update' implies change.
    # Re-reading requirement: "Adjacency Matrix or Dict". Let's assume set_relationship for simplicity, or modify logic if 'update' implies accumulation.
    # Let's stick to 'set' behavior for 'update_relationship' unless specified otherwise.

    graph.update_relationship("Alice", "Bob", 3)
    assert graph.get_relationship("Alice", "Bob") == 6
