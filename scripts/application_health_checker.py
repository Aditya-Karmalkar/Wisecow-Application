"""Check whether an HTTP application responds with the expected status code."""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class HealthCheckResult:
    url: str
    is_up: bool
    status_code: int | None
    detail: str


def check_application(
    url: str,
    expected_status: int = 200,
    timeout_seconds: float = 5.0,
) -> HealthCheckResult:
    """Make one GET request and compare its status with the expected status."""
    parsed_url = urlparse(url)
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        return HealthCheckResult(url, False, None, "Provide a valid HTTP or HTTPS URL.")
    if timeout_seconds <= 0:
        return HealthCheckResult(url, False, None, "Timeout must be greater than zero.")

    request = urllib.request.Request(
        url,
        method="GET",
        headers={"User-Agent": "AccuKnox-Application-Health-Checker/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            status_code = response.getcode()
    except urllib.error.HTTPError as error:
        status_code = error.code
        error.close()
    except urllib.error.URLError as error:
        return HealthCheckResult(url, False, None, f"No HTTP response: {error.reason}")
    except (TimeoutError, OSError) as error:
        return HealthCheckResult(url, False, None, f"Request failed: {error}")

    is_up = status_code == expected_status
    detail = (
        f"HTTP {status_code}; expected {expected_status}."
        if not is_up
        else f"HTTP {status_code}."
    )
    return HealthCheckResult(url, is_up, status_code, detail)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Application URL to check")
    parser.add_argument("--expected-status", type=int, default=200)
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args(argv)

    result = check_application(args.url, args.expected_status, args.timeout)
    state = "UP" if result.is_up else "DOWN"
    print(f"{state}: {result.url} — {result.detail}")
    return 0 if result.is_up else 1


if __name__ == "__main__":
    sys.exit(main())
