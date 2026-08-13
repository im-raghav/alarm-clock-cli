# Alarm Clock CLI

A command-line alarm clock: add alarms, list them, remove them, and run a
watcher that beeps when one is due. Pure Python standard library, no
database, no external services.

```
$ python -m alarm_clock add 07:30 --label "Wake up"
Added alarm a4a6736f: 07:30 "Wake up"

$ python -m alarm_clock list
ID        TIME    STATUS    LABEL
a4a6736f  07:30   active    Wake up

$ python -m alarm_clock run
Alarm clock running. Watching for due alarms. Press Ctrl+C to stop.
```

## Scoping this exercise

The brief was intentionally open ("no detailed spec, decide what to build").
Given a ~30 minute build window, I treated this as a scoping problem first:
what's the smallest version of "alarm clock" that's still a complete,
correct tool, versus what's a stretch goal that would eat the whole budget
for one feature.

**In scope:**
- Add a one-shot alarm at a given HH:MM (24h), with an optional label
- List alarms and their status (active / fired)
- Remove an alarm by id
- A `run` command that watches the clock and fires alarms (banner + audible
  beep) when their time arrives
- Alarms persist across process runs (add now, run the watcher later, or in
  a separate terminal)

**Explicitly cut, and why:**
- *Recurring / day-of-week alarms* — real value, but it's a second data
  model (which weekdays, next-fire calculation) layered on top of the core
  one. Cutting it kept the core loop correct and tested instead of half-done
  in two places.
- *Snooze* — needs interactive input while the watcher is in a blocking
  sleep loop (a second thread or async input handling). Not worth the
  complexity for a CLI demo; noted here as the natural next feature.
- *Timezones* — assumes local system time throughout. Reasonable default
  for a single-machine CLI tool; would matter for anything networked.
- *Packaging / pip install* — runs via `python -m alarm_clock` from the
  repo. A `pyproject.toml` with a console-script entry point would be the
  next step for real distribution, but adds nothing to the review of the
  core logic.

## Design decisions

**Layering.** Four small modules instead of one script, so each piece can be
reasoned about (and tested) independently:
- `models.py` — the `Alarm` dataclass and time-string validation. Pure, no
  I/O, easy to unit test.
- `store.py` — JSON persistence at `~/.alarm_clock/alarms.json`. All file
  I/O lives behind `load()`/`save()`, so the storage mechanism could change
  later without touching the CLI.
- `sound.py` — the audible alert. Isolated because it's the one genuinely
  platform-specific piece (`winsound` on Windows, terminal bell elsewhere).
- `cli.py` — argparse subcommands, wires the above together.

**Storage: a JSON file, not a database.** The brief explicitly ruled out a
database, and a single-user local tool with a handful of alarms doesn't need
one — a flat file is simpler to read, back up, and reason about. It lives
under the user's home directory rather than the current working directory
so the tool behaves the same no matter where it's invoked from.

**Firing model: polling, not a scheduler library.** `run` wakes up once a
second, reloads alarms from disk, and compares `HH:MM` against the current
time. This is intentionally simple over "correct-looking but subtly wrong":
a scheduling library would compute next-fire timestamps, but that's real
complexity (recurring rules, timezone edges, missed-wake corrections) that
this scope doesn't need. Reloading from disk each tick — rather than holding
state in memory — means `add`/`remove` from another terminal while `run` is
active take effect immediately, which is worth the (mild) I/O cost at a
1-second interval.

**One-shot semantics.** An alarm fires at most once: on match, it's marked
`last_fired = today` and flipped to inactive. This avoids re-firing every
second for the same minute, and avoids re-firing on a later day without
building the recurrence logic that was cut above. `list` shows the
distinction (`active` vs `fired`) so it's clear an alarm did its job rather
than silently vanishing.

## Implementation plan (the order I actually built this in)

1. Nail down the data model and time validation first (`models.py`) — this
   is the part every other module depends on, and the part cheapest to get
   wrong.
2. Persistence (`store.py`) — thin JSON load/save around that model.
3. CLI commands (`add`, `list`, `remove`) — straightforward once the above
   exist.
4. The `run` watch loop — the one piece with actual logic (matching,
   one-shot deactivation), so it came after the simpler CRUD commands were
   verified working.
5. Sound as its own module, added last since it's cosmetic to the core
   logic and platform-dependent.
6. Tests for the pure logic (time parsing, persistence round-trip, one-shot
   state transitions) — deliberately not testing the `run` loop's timing
   itself with real sleeps, since that would make the suite slow and flaky
   for no real coverage gain; the matching logic it depends on is tested
   directly instead.

## Usage

```
python -m alarm_clock add 07:30 --label "Wake up"
python -m alarm_clock add 9:00 --label "Standup"
python -m alarm_clock list
python -m alarm_clock remove <id>
python -m alarm_clock run
```

Time must be 24h `HH:MM` (single-digit hour/minute is accepted and
normalized, e.g. `9:5` -> `09:05`). Invalid input is rejected with a clear
message and a non-zero exit code, rather than a stack trace.

## Testing

```
pip install pytest
python -m pytest
```

Covers: time-format validation (valid and invalid input), `Alarm`
round-tripping through its dict representation, store save/load, and the
active -> fired state transition. Run against `tmp_path` so tests never
touch a real `~/.alarm_clock` directory.

## Known limitations

- No recurring alarms, snooze, or timezone awareness (see scoping notes
  above).
- `run` is a foreground process; there's no background/daemon mode or
  system tray integration.
- Sound on non-Windows falls back to the terminal bell character, which
  depends on the terminal emulator actually honoring it.
