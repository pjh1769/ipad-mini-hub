#!/usr/bin/env python3
"""Build weather.json snapshot for ipad-mini-hub.

Run by .github/workflows/weather.yml every 10 minutes (server-side, modern TLS),
because the iPad mini 1st gen (iOS 8.4.1 Safari) does not trust the Let's Encrypt
ISRG Root X1/X2 chain used by api.open-meteo.com. The hub fetches this file from
the same GitHub Pages origin instead (weather.json?t=<5-min bucket>).

Output (v1):
{
  "v": 1,
  "generated": <epoch ms>,
  "source": "open-meteo",
  "locs": {
    "hopyeong": {"temp": -3.9, "feels": -8.9, "code": 2, "isDay": 1, "tmin": -4.2, "tmax": 1.3},
    "mullae":   {...}
  }
}
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

LOCS = {
    'hopyeong': (37.6571, 127.2412),
    'mullae': (37.5179, 126.8967),
}
FRESH_MS = 55 * 60 * 1000  # rewrite (heartbeat) at least hourly even if values are unchanged


def fetch(lat, lon):
    q = urllib.parse.urlencode({
        'latitude': lat,
        'longitude': lon,
        'current': 'temperature_2m,apparent_temperature,weather_code,is_day',
        'daily': 'temperature_2m_max,temperature_2m_min',
        'timezone': 'Asia/Seoul',
        'forecast_days': 1,
    })
    req = urllib.request.Request(
        'https://api.open-meteo.com/v1/forecast?' + q,
        headers={'User-Agent': 'ipad-mini-hub-weather-snapshot/1.0'},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode('utf-8'))


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else 'weather.json'
    now = int(time.time() * 1000)
    locs = {}
    for key, (lat, lon) in LOCS.items():
        data = fetch(lat, lon)
        cur = data['current']
        day = data.get('daily') or {}
        tmin = day.get('temperature_2m_min') or [None]
        tmax = day.get('temperature_2m_max') or [None]
        locs[key] = {
            'temp': cur['temperature_2m'],
            'feels': cur['apparent_temperature'],
            'code': int(round(cur['weather_code'])),
            'isDay': 1 if cur.get('is_day') == 1 else 0,
            'tmin': tmin[0],
            'tmax': tmax[0],
        }
    prev = None
    try:
        with open(out_path, encoding='utf-8') as f:
            prev = json.load(f)
    except Exception:
        prev = None
    if (
        isinstance(prev, dict)
        and prev.get('locs') == locs
        and isinstance(prev.get('generated'), int)
        and now - prev['generated'] < FRESH_MS
    ):
        print('unchanged and fresh (<55 min): keep previous file, no write')
        return 0
    doc = {'v': 1, 'generated': now, 'source': 'open-meteo', 'locs': locs}
    tmp = out_path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
        f.write('\n')
    os.replace(tmp, out_path)
    print('wrote', out_path)
    print(json.dumps(doc, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
