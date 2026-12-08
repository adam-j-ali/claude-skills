#!/usr/bin/env python3
"""Audit the live lead tracker for recoverable leads and process leaks.

  python3 tracker-hygiene.py            report only
  python3 tracker-hygiene.py --revive   flip qualifying Lost leads back to To call

WHY THIS EXISTS
---------------
A 2026-08-10 read of all 133 leads found the funnel leaks hardest at "nobody
picked up", not at "no":

  177 dials, 102 of them "No answer" (58%)
  47 of 97 contacted leads never reached a human at all (48%)
  25 businesses dialled exactly ONCE, no answer, then written off  (19% of the DB)
  only 16 of 133 leads carried a nextDate, while call notes are full of
  "f/u in a month", "call back in 3 months", "circling back later"

None of that is rejection. It is abandonment, and it is recoverable for free.

It imports tracker.get() rather than handling any credential itself.
"""
import argparse
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path.home() / "money/lead-tracker-cloud"))
import tracker  # noqa: E402

ENGAGED = {"Reached", "Meeting set", "Demo sent", "Won"}
DEAD_FOREVER = re.compile(
    r"out of business|shut down|retired|sold (the )?business|closed|"
    r"out of service|not in service|disconnect|deceased|wrong number",
    re.I)
SOFT_NO = re.compile(
    r"call back|callback|f/u|follow up|circl\w* back|not right now|"
    r"not (?:at the moment|atm)|later|next (?:week|month)|in a (?:week|month)|"
    r"in \d+ months?|try again|hasn.t looked|will look|catch up first|"
    r"attempting.*themselves|already hired|alr hired|just hired|someone working on",
    re.I)
MIN_DIALS = 3


def g(l, k):
    return (l.get(k) or "").strip()


def calls(l):
    return l.get("calls") or []


def spoke(l):
    return any("no answer" not in (c.get("outcome") or "").lower() for c in calls(l))


def blob(l):
    return " ".join([g(l, "notes"), g(l, "nextAction")] +
                    [(c.get("note") or "") + " " + (c.get("outcome") or "")
                     for c in calls(l)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--revive", action="store_true")
    a = ap.parse_args()

    d = tracker.get()
    leads = d.get("leads", d if isinstance(d, list) else [])
    print(f"### TARGET: live lead tracker, {len(leads)} leads\n")

    under_dialled, soft_no_no_date, never_dialled, truly_dead, overdue = [], [], [], [], []
    today = date.today()

    for l in leads:
        st, n, b = g(l, "status"), len(calls(l)), blob(l)
        dead = bool(DEAD_FOREVER.search(b))

        if st == "Lost" and dead:
            truly_dead.append(l)
            continue
        # 1. written off without a fair number of attempts and never spoken to
        if st == "Lost" and not spoke(l) and n < MIN_DIALS:
            under_dialled.append((l, n))
        # 2. a soft no with no diary date is a lead decaying in a text field
        if st in ("Lost", "Not now", "Reached") and SOFT_NO.search(b) and not g(l, "nextDate"):
            soft_no_no_date.append(l)
        # 3. never dialled
        if n == 0 and st not in ("Won",):
            never_dialled.append(l)
        # 4. overdue diary
        nd = g(l, "nextDate")
        if nd:
            try:
                if datetime.strptime(nd[:10], "%Y-%m-%d").date() < today and st not in ("Won", "Lost"):
                    overdue.append((l, nd))
            except ValueError:
                pass

    def show(title, rows, fmt):
        print(f"\n{'='*74}\n{title}  ({len(rows)})\n{'='*74}")
        for r in rows[:40]:
            print("  " + fmt(r))

    show("OVERDUE — a diary date already passed. Call these TODAY.",
         overdue, lambda r: f"{g(r[0],'nextDate')}  {g(r[0],'business')[:38]:<38} "
                            f"{g(r[0],'status'):<11} {g(r[0],'phone')}")

    show(f"UNDER-DIALLED — marked Lost, never spoke to a human, fewer than {MIN_DIALS} dials",
         under_dialled, lambda r: f"{r[1]} dial(s)  {g(r[0],'business')[:40]:<40} "
                                  f"{g(r[0],'phone'):<14} {g(r[0],'trade')[:22]}")

    show("SOFT NO WITH NO DIARY DATE — they said 'later' and nobody wrote it down",
         soft_no_no_date, lambda l: f"{g(l,'business')[:36]:<36} {g(l,'status'):<11} "
                                    f"{(SOFT_NO.search(blob(l)).group(0))[:26]:<26} {g(l,'phone')}")

    show("NEVER DIALLED", never_dialled,
         lambda l: f"{g(l,'business')[:40]:<40} {g(l,'status'):<11} {g(l,'phone'):<14} "
                   f"{g(l,'trade')[:20]}")

    print(f"\n{'='*74}")
    print(f"  genuinely dead (closed / retired / disconnected), leave alone: {len(truly_dead)}")
    recoverable = {id(x[0] if isinstance(x, tuple) else x)
                   for x in under_dialled + soft_no_no_date + overdue}
    print(f"  RECOVERABLE WITHOUT FINDING A SINGLE NEW LEAD: {len(recoverable)}")
    print(f"  plus {len(never_dialled)} never dialled at all")

    if a.revive:
        n = 0
        for l, _ in under_dialled:
            tracker.cmd_patch([g(l, "business"), "status=To call",
                               f"nextAction=REVIVED by hygiene audit: written off after "
                               f"{len(calls(l))} dial(s) with no human contact. "
                               f"Minimum {MIN_DIALS} dials at different times of day "
                               f"before Lost."])
            n += 1
        print(f"\n  revived {n} lead(s) to 'To call'")
    else:
        print("\n  (report only — pass --revive to flip the under-dialled back to 'To call')")


if __name__ == "__main__":
    main()
