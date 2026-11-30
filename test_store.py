from datetime import date, timedelta

from store import Store

D = date(2026, 11, 30)  # Pazartesi
NEXT = D + timedelta(days=1)
PREV = D - timedelta(days=1)


def titles(s, day):
    return sorted(t.title for t in s.tasks_for(day))


def test_one_off_only_on_its_day(tmp_path):
    s = Store(tmp_path / "d.json")
    s.add_task("Market", D)
    assert titles(s, D) == ["Market"]
    assert titles(s, NEXT) == []


def test_pinned_shows_from_start_onward(tmp_path):
    s = Store(tmp_path / "d.json")
    s.add_task("İngilizce", D, pinned=True)
    assert titles(s, D) == ["İngilizce"]
    assert titles(s, D + timedelta(days=40)) == ["İngilizce"]
    assert titles(s, PREV) == []


def test_done_is_per_day(tmp_path):
    s = Store(tmp_path / "d.json")
    tid = s.add_task("İngilizce", D, pinned=True)
    s.set_done(tid, D, True)
    assert s.progress(D) == (1, 1)
    assert s.progress(NEXT) == (0, 1)


def test_pin_existing_task(tmp_path):
    s = Store(tmp_path / "d.json")
    tid = s.add_task("Spor", D)
    s.set_done(tid, D, True)
    s.pin(tid, D)
    assert titles(s, NEXT) == ["Spor"]
    assert s.progress(D) == (1, 1)


def test_unpin_keeps_past_and_today(tmp_path):
    s = Store(tmp_path / "d.json")
    tid = s.add_task("Okuma", PREV, pinned=True)
    s.set_done(tid, D, True)
    s.unpin(tid, D)
    assert titles(s, PREV) == ["Okuma"]          # geçmiş korunur
    assert titles(s, D) == ["Okuma"]             # bugün tek seferlik kalır
    assert s.progress(D) == (1, 1)               # tamamlanma korunur
    assert titles(s, NEXT) == []                 # yarından itibaren yok


def test_delete_scopes(tmp_path):
    s = Store(tmp_path / "d.json")
    tid = s.add_task("Yürüyüş", PREV, pinned=True)
    s.delete(tid, D, "today")
    assert titles(s, D) == [] and titles(s, NEXT) == ["Yürüyüş"]
    s.delete(tid, NEXT, "future")
    assert titles(s, PREV) == ["Yürüyüş"] and titles(s, NEXT) == []
    s.delete(tid, PREV, "all")
    assert titles(s, PREV) == []


def test_weekdays_filter(tmp_path):
    s = Store(tmp_path / "d.json")
    s.add_task("İş", D, pinned=True, days=[0, 1, 2, 3, 4])
    saturday = D + timedelta(days=5)
    assert titles(s, saturday) == []
    assert titles(s, saturday + timedelta(days=2)) == ["İş"]


def test_persistence_and_move(tmp_path):
    p = tmp_path / "d.json"
    s = Store(p)
    a = s.add_task("A", PREV)
    s.add_task("B", PREV)
    s.set_done(a, PREV, True)
    assert s.move_unfinished(PREV, D) == 1
    s2 = Store(p)
    assert titles(s2, PREV) == ["A"] and titles(s2, D) == ["B"]
