"""Prints what a log really shows. Example: python src/analysis/analyse_log.py data/system_logs.csv"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "raspberry_pi"))
from control import motor_speeds  # noqa: E402


def recovery_times(times, errors, start=50, end=20):
    """Seconds from the error passing `start` pixels until it is back within `end` pixels."""
    result, begin = [], None
    for t, e in zip(times, errors):
        if begin is None and abs(e) > start:
            begin = t
        elif begin is not None and abs(e) <= end:
            result.append(t - begin)
            begin = None
    return result


def analyse(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    seen = [r for r in rows if r["Marker Detected"] == "Yes"]
    times = [float(r["Timestamp"]) for r in seen]
    errors = [float(r["Error"]) for r in seen]
    frames = [int(r["Frame"]) for r in rows]
    steps = [float(r["Processing Time"]) for r in seen]
    wrong = sum(
        abs(float(r["Left Motor Speed"]) - motor_speeds(e)[0]) > 0.5
        or abs(float(r["Right Motor Speed"]) - motor_speeds(e)[1]) > 0.5
        for r, e in zip(seen, errors))
    return {
        "rows": len(rows),
        "rows with a marker": len(seen),
        "frame numbers missing from the log": frames[-1] - frames[0] + 1 - len(rows),
        "length (s)": round(times[-1] - times[0], 2),
        "mean time per frame (ms)": round(1000 * sum(steps) / len(steps), 1),
        "frames per second": round(len(steps) / sum(steps), 1),
        "rows where the motor speeds do not match the control law": wrong,
        "recovery times (s)": [round(t, 2) for t in recovery_times(times, errors)],
    }


if __name__ == "__main__":
    for name, value in analyse(sys.argv[1]).items():
        print(f"{name}: {value}")
