from app.database import init_db, insert_event, list_events, search_events

def test_event_persistence_and_search():
    init_db()
    insert_event("sample.mp4", 2.5, "person", 0.91, "Person detected near the entrance.", "test-model")
    rows = search_events("entrance")
    assert any(row["label"] == "person" for row in rows)
    assert list_events(1)[0]["video_name"] == "sample.mp4"
