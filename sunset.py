#!/usr/bin/env python3
"""sunset.py — sunset/sunrise + golden hour for photo planning.

Uses Open-Meteo (free, no API key). Defaults to Hamburg-Rissen.
Examples:
  sunset                     # today, Rissen
  sunset --date 2026-08-15   # specific day
  sunset --days 7            # next 7 days
  sunset --lat 48.85 --lon 2.35 --date 2026-08-09  # Paris
"""
import argparse, json, sys, urllib.request
from datetime import date, datetime, timedelta, timezone

DEFAULT_LAT, DEFAULT_LON = 53.5789, 9.7554  # Hamburg-Rissen
GOLDEN_OFFSET_MIN = 60   # golden hour starts ~1h before sunset
LEAVE_OFFSET_MIN = 90    # recommended leave-home time before sunset

def fetch(lat, lon, start, end):
    url = ("https://api.open-meteo.com/v1/forecast?"
           f"latitude={lat}&longitude={lon}"
           f"&daily=sunrise,sunset&timezone=Europe%2FBerlin"
           f"&start_date={start}&end_date={end}")
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r)

def main():
    p = argparse.ArgumentParser(description="Sun times for photo planning")
    p.add_argument("--lat", type=float, default=DEFAULT_LAT)
    p.add_argument("--lon", type=float, default=DEFAULT_LON)
    p.add_argument("--date", help="YYYY-MM-DD (default today)")
    p.add_argument("--days", type=int, default=1, help="how many days to show")
    a = p.parse_args()

    start = date.fromisoformat(a.date) if a.date else date.today()
    end = start + timedelta(days=a.days - 1)
    try:
        data = fetch(a.lat, a.lon, start.isoformat(), end.isoformat())
    except Exception as e:
        print(f"API error: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Sun times for {a.lat:.4f}, {a.lon:.4f} (tz Europe/Berlin)\n")
    for sr, ss in zip(data["daily"]["sunrise"], data["daily"]["sunset"]):
        d = sr[:10]
        sr_t = datetime.fromisoformat(sr).astimezone().strftime("%H:%M")
        ss_t = datetime.fromisoformat(ss).astimezone().strftime("%H:%M")
        golden = (datetime.fromisoformat(ss) - timedelta(minutes=GOLDEN_OFFSET_MIN)).astimezone().strftime("%H:%M")
        leave = (datetime.fromisoformat(ss) - timedelta(minutes=LEAVE_OFFSET_MIN)).astimezone().strftime("%H:%M")
        print(f"{d}:  sunrise {sr_t}  |  sunset {ss_t}")
        print(f"      golden hour ~{golden}  |  leave home by ~{leave} for golden hour\n")

if __name__ == "__main__":
    main()
