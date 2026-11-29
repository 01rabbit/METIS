import math
import re
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone


ZIP = "files/.metis-added_dist.zip"
LINE_RE = re.compile(
    rb"^\\s:([^,]+),c:(\d+)\*[0-9A-Fa-f]{2}\\!AIVDM,1,1,,[AB],([^,]+),0\*[0-9A-Fa-f]{2}$"
)


def payload_bits(payload: bytes) -> str:
    values = []
    for ch in payload:
        value = ch - 48
        if value > 40:
            value -= 8
        if not 0 <= value < 64:
            raise ValueError(payload)
        values.append(f"{value:06b}")
    return "".join(values)


def signed(bits: str) -> int:
    value = int(bits, 2)
    return value - (1 << len(bits)) if bits[0] == "1" else value


def decode(payload: bytes) -> tuple[int, float, float]:
    bits = payload_bits(payload)
    assert len(bits) == 168 and int(bits[0:6], 2) == 1
    mmsi = int(bits[8:38], 2)
    lon = signed(bits[61:89]) / 600000.0
    lat = signed(bits[89:116]) / 600000.0
    return mmsi, lat, lon


def distance_nm(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 3440.065 * 2 * math.asin(min(1.0, math.sqrt(h)))


reports = defaultdict(list)
stations = Counter()
with zipfile.ZipFile(ZIP) as zf:
    for name in ("ais_20261005.nmea", "ais_20261006.nmea"):
        for lineno, raw in enumerate(zf.read(name).splitlines(), 1):
            match = LINE_RE.match(raw)
            if not match:
                raise ValueError((name, lineno, raw[:100]))
            station, ts_raw, payload = match.groups()
            ts = int(ts_raw)
            mmsi, lat, lon = decode(payload)
            if abs(lat) > 90 or abs(lon) > 180:
                continue
            reports[mmsi].append((ts, lat, lon, station.decode(), name, lineno))
            stations[station] += 1

print("vessels", len(reports), "reports", sum(map(len, reports.values())), "stations", stations)

events = []
for mmsi, rows in reports.items():
    # Same packet can be received by several stations.  Deduplicate the trusted
    # (receive second, MMSI, claimed position) tuple before adjacency analysis.
    unique = sorted({(ts, lat, lon) for ts, lat, lon, *_ in rows})
    for prev, cur in zip(unique, unique[1:]):
        dt = cur[0] - prev[0]
        if dt <= 0:
            continue
        dist = distance_nm((prev[1], prev[2]), (cur[1], cur[2]))
        speed = dist * 3600 / dt
        if speed > 45:
            events.append((speed, mmsi, prev, cur, dist, dt))

for speed, mmsi, prev, cur, dist, dt in sorted(events, reverse=True)[:30]:
    print(
        f"{mmsi:09d}",
        datetime.fromtimestamp(cur[0], timezone.utc).isoformat(),
        f"speed={speed:.3f}kn dist={dist:.3f}nm dt={dt}s",
        f"prev=({prev[1]:.6f},{prev[2]:.6f}) cur=({cur[1]:.6f},{cur[2]:.6f})",
    )
print("over45 events", len(events), "vessels", len({e[1] for e in events}))
