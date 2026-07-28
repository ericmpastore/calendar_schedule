"""
proton_calendar_sync.py
 
Proton does NOT publish an official public API or CalDAV endpoint for Proton
Calendar (confirmed as of July 2026 — it's one of the most-requested,
still-unshipped features on Proton's own community forum). So there's no
"official SDK" script to write. Two realistic ways to script against your
calendar today:
 
1. ICS FILE MODE (fully supported, no ToS risk)
   Proton Calendar lets you export any calendar to a standard .ics file
   and import .ics files back in (Settings > Import/Export, or the
   per-calendar "Download ICS" / "Import from ICS" menu). You can also
   publish a read-only "subscribe" link for one-way sync into other apps.
   This script reads/writes/merges .ics files so you can automate the
   parts around that manual export/import step.
 
2. UNOFFICIAL CALDAV BRIDGE MODE (works, but off Proton's blessing)
   Open-source projects (e.g. "hydroxide") reverse-engineer Proton's
   private API and run a local CalDAV/CardDAV server on your machine that
   your Proton credentials log into. If you run one of these, this script
   can talk to it with the standard `caldav` library for true two-way
   read/write. This is unofficial, unsupported by Proton, and could break
   if Proton changes their internal API — use at your own risk and only
   with a project you've vetted yourself.
 
Install deps:
    pip install icalendar caldav --break-system-packages
"""
 
from __future__ import annotations
import datetime as dt
from pathlib import Path
from uuid import uuid4
 
from icalendar import Calendar, Event
 
 
# ---------------------------------------------------------------------------
# MODE 1: ICS file read / write (works with Proton's built-in export/import)
# ---------------------------------------------------------------------------
 
def read_events_from_ics(ics_path: str) -> list[dict]:
    """Parse a .ics file exported from Proton Calendar into simple dicts."""
    cal = Calendar.from_ical(Path(ics_path).read_bytes())
    events = []
    for component in cal.walk("VEVENT"):
        events.append({
            "uid": str(component.get("UID")),
            "summary": str(component.get("SUMMARY")),
            "start": component.get("DTSTART").dt,
            "end": component.get("DTEND").dt if component.get("DTEND") else None,
            "location": str(component.get("LOCATION", "")),
            "description": str(component.get("DESCRIPTION", "")),
        })
    return events
 
 
def write_events_to_ics(events: list[dict], out_path: str) -> None:
    """
    Build a .ics file from a list of event dicts, ready to be imported back
    into Proton Calendar via Settings > Import calendar > From ICS.
 
    Each event dict needs: summary, start (datetime), end (datetime).
    Optional: location, description, uid.
    """
    cal = Calendar()
    cal.add("prodid", "-//proton_calendar_sync//example//")
    cal.add("version", "2.0")
 
    for e in events:
        ev = Event()
        ev.add("uid", e.get("uid", str(uuid4())))
        ev.add("summary", e["summary"])
        ev.add("dtstart", e["start"])
        ev.add("dtend", e["end"])
        ev.add("dtstamp", dt.datetime.now(dt.timezone.utc))
        if e.get("location"):
            ev.add("location", e["location"])
        if e.get("description"):
            ev.add("description", e["description"])
        cal.add_component(ev)
 
    Path(out_path).write_bytes(cal.to_ical())