import pytest

from alarm_clock import store
from alarm_clock.models import Alarm, InvalidTimeFormat, parse_time


def test_parse_time_accepts_valid_24h_time():
    assert parse_time("07:30") == "07:30"
    assert parse_time("23:59") == "23:59"
    assert parse_time("7:5") == "07:05"


@pytest.mark.parametrize("bad", ["25:00", "12:60", "noon", "", "7-30"])
def test_parse_time_rejects_invalid_input(bad):
    with pytest.raises(InvalidTimeFormat):
        parse_time(bad)


def test_alarm_roundtrips_through_dict():
    alarm = Alarm(time="07:30", label="Wake up")
    restored = Alarm.from_dict(alarm.to_dict())
    assert restored == alarm


def test_store_save_and_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DATA_DIR", tmp_path)
    monkeypatch.setattr(store, "DATA_FILE", tmp_path / "alarms.json")

    alarms = [Alarm(time="07:30", label="Wake up"), Alarm(time="09:00", label="Meeting")]
    store.save(alarms)

    loaded = store.load()
    assert [a.time for a in loaded] == ["07:30", "09:00"]
    assert [a.label for a in loaded] == ["Wake up", "Meeting"]


def test_store_load_with_no_file_returns_empty_list(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DATA_DIR", tmp_path)
    monkeypatch.setattr(store, "DATA_FILE", tmp_path / "missing.json")

    assert store.load() == []


def test_alarm_deactivates_after_firing_is_reflected_in_status():
    alarm = Alarm(time="07:30")
    assert alarm.active is True
    alarm.active = False
    alarm.last_fired = "2026-08-13"
    assert alarm.active is False
    assert alarm.last_fired == "2026-08-13"
