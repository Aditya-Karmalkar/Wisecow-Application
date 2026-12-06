"""Report Linux CPU, memory, disk, and running-process health."""

from __future__ import annotations

import argparse
import logging
import time
from dataclasses import dataclass
from pathlib import Path

import psutil


@dataclass(frozen=True)
class HealthSnapshot:
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    running_processes: int


@dataclass(frozen=True)
class HealthThresholds:
    cpu_percent: float = 80.0
    memory_percent: float = 85.0
    disk_percent: float = 90.0
    running_processes: int = 500


def collect_health(sample_seconds: float = 1.0, mountpoint: str = "/") -> HealthSnapshot:
    """Read the current system metrics, skipping processes that disappear mid-scan."""
    if sample_seconds <= 0:
        raise ValueError("sample_seconds must be greater than zero")

    running_processes = 0
    for process in psutil.process_iter(attrs=["status"]):
        try:
            if process.info.get("status") == psutil.STATUS_RUNNING:
                running_processes += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return HealthSnapshot(
        cpu_percent=psutil.cpu_percent(interval=sample_seconds),
        memory_percent=psutil.virtual_memory().percent,
        disk_percent=psutil.disk_usage(mountpoint).percent,
        running_processes=running_processes,
    )


def find_alerts(
    metrics: HealthSnapshot, thresholds: HealthThresholds
) -> list[str]:
    """Return one readable alert for each metric over its configured limit."""
    alerts = []
    if metrics.cpu_percent > thresholds.cpu_percent:
        alerts.append(
            f"CPU usage is {metrics.cpu_percent:.1f}% (limit {thresholds.cpu_percent:.1f}%)."
        )
    if metrics.memory_percent > thresholds.memory_percent:
        alerts.append(
            f"Memory usage is {metrics.memory_percent:.1f}% "
            f"(limit {thresholds.memory_percent:.1f}%)."
        )
    if metrics.disk_percent > thresholds.disk_percent:
        alerts.append(
            f"Disk usage is {metrics.disk_percent:.1f}% (limit {thresholds.disk_percent:.1f}%)."
        )
    if metrics.running_processes > thresholds.running_processes:
        alerts.append(
            f"There are {metrics.running_processes} running processes "
            f"(limit {thresholds.running_processes})."
        )
    return alerts


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-threshold", type=float, default=80.0)
    parser.add_argument("--memory-threshold", type=float, default=85.0)
    parser.add_argument("--disk-threshold", type=float, default=90.0)
    parser.add_argument("--process-threshold", type=int, default=500)
    parser.add_argument("--mountpoint", default="/", help="Filesystem path to check")
    parser.add_argument("--sample-seconds", type=float, default=1.0)
    parser.add_argument(
        "--interval-seconds",
        type=float,
        default=60.0,
        help="Time between checks; ignored with --once",
    )
    parser.add_argument("--once", action="store_true", help="Take one snapshot and exit")
    parser.add_argument("--log-file", type=Path, help="Also write output to this log file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.sample_seconds <= 0:
        build_parser().error("--sample-seconds must be greater than zero")
    if not args.once and args.interval_seconds <= 0:
        build_parser().error("--interval-seconds must be greater than zero")

    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if args.log_file:
        handlers.append(logging.FileHandler(args.log_file, encoding="utf-8"))
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=handlers,
        force=True,
    )

    thresholds = HealthThresholds(
        cpu_percent=args.cpu_threshold,
        memory_percent=args.memory_threshold,
        disk_percent=args.disk_threshold,
        running_processes=args.process_threshold,
    )
    while True:
        metrics = collect_health(args.sample_seconds, args.mountpoint)
        logging.info(
            "CPU %.1f%% | memory %.1f%% | disk %.1f%% on %s | running processes %d",
            metrics.cpu_percent,
            metrics.memory_percent,
            metrics.disk_percent,
            args.mountpoint,
            metrics.running_processes,
        )

        alerts = find_alerts(metrics, thresholds)
        if alerts:
            for alert in alerts:
                logging.warning("ALERT: %s", alert)
        else:
            logging.info("All metrics are within their configured limits.")

        if args.once:
            return 1 if alerts else 0
        time.sleep(args.interval_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
