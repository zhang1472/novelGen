from src.core.models import (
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

    # Update "general" score (default dimension)
    graph.update_relationship("Alice", "Bob", chapter=1, delta=5)

    conn = graph.get_connection("Alice", "Bob")
    metric = conn.get_metric("general")
    assert metric.value == 5
    assert metric.last_update == 1

    # Update "trust" dimension
    graph.update_relationship(
        "Alice", "Bob", chapter=2, dimension="trust", delta=10, summary="Saved life"
    )

    conn = graph.get_connection("Alice", "Bob")
    trust = conn.get_metric("trust")
    assert trust.value == 10
    assert trust.summary == "Saved life"

    # Check "general" is untouched
    assert conn.get_metric("general").value == 5

    # Asymmetry
    conn_ba = graph.get_connection("Bob", "Alice")
    assert "trust" not in conn_ba.metrics
