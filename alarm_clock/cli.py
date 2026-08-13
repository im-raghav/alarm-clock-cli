"""Command-line interface for the alarm clock."""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime

from . import sound, store
from .models import Alarm, InvalidTimeFormat, parse_time


def cmd_add(args: argparse.Namespace) -> int:
    try:
        normalized_time = parse_time(args.time)
    except InvalidTimeFormat as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    alarms = store.load()
    alarm = Alarm(time=normalized_time, label=args.label)
    alarms.append(alarm)
    store.save(alarms)
    print(f"Added alarm {alarm.id}: {alarm.time} \"{alarm.label}\"")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    alarms = sorted(store.load(), key=lambda a: a.time)
    if not alarms:
        print("No alarms set.")
        return 0

    print(f"{'ID':<10}{'TIME':<8}{'STATUS':<10}LABEL")
    for alarm in alarms:
        status = "active" if alarm.active else "fired"
        print(f"{alarm.id:<10}{alarm.time:<8}{status:<10}{alarm.label}")
    return 0


def cmd_remove(args: argparse.Namespace) -> int:
    alarms = store.load()
    remaining = [a for a in alarms if a.id != args.id]
    if len(remaining) == len(alarms):
        print(f"Error: no alarm with id '{args.id}'", file=sys.stderr)
        return 1
    store.save(remaining)
    print(f"Removed alarm {args.id}")
    return 0


def _trigger(alarm: Alarm) -> None:
    banner = f" ALARM: {alarm.label} ({alarm.time}) "
    print("\n" + "=" * len(banner))
    print(banner)
    print("=" * len(banner))
    sound.ring()


def cmd_run(args: argparse.Namespace) -> int:
    print("Alarm clock running. Watching for due alarms. Press Ctrl+C to stop.")
    try:
        while True:
            now = datetime.now()
            current_hm = now.strftime("%H:%M")
            today = now.strftime("%Y-%m-%d")

            alarms = store.load()
            due = [
                a for a in alarms
                if a.active and a.time == current_hm and a.last_fired != today
            ]
            for alarm in due:
                _trigger(alarm)
                alarm.last_fired = today
                alarm.active = False

            if due:
                store.save(alarms)

            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alarm",
        description="A simple command-line alarm clock.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_p = subparsers.add_parser("add", help="Add a new alarm")
    add_p.add_argument("time", help="Time in 24h HH:MM format, e.g. 07:30")
    add_p.add_argument("--label", default="Alarm", help="Label to show when the alarm fires")
    add_p.set_defaults(func=cmd_add)

    list_p = subparsers.add_parser("list", help="List all alarms")
    list_p.set_defaults(func=cmd_list)

    remove_p = subparsers.add_parser("remove", help="Remove an alarm by id")
    remove_p.add_argument("id", help="Alarm id, as shown by 'alarm list'")
    remove_p.set_defaults(func=cmd_remove)

    run_p = subparsers.add_parser("run", help="Start watching for due alarms (foreground)")
    run_p.set_defaults(func=cmd_run)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
