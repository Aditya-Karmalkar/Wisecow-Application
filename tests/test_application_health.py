import unittest
import urllib.error
from unittest.mock import patch

from scripts.application_health_checker import check_application


class FakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def getcode(self):
        return self.status_code


class ApplicationHealthTests(unittest.TestCase):
    @patch("scripts.application_health_checker.urllib.request.urlopen")
    def test_expected_status_means_up(self, urlopen):
        urlopen.return_value = FakeResponse(200)

        result = check_application("https://example.test/health")

        self.assertTrue(result.is_up)
        self.assertEqual(result.status_code, 200)

    @patch("scripts.application_health_checker.urllib.request.urlopen")
    def test_unexpected_http_status_means_down(self, urlopen):
        urlopen.side_effect = urllib.error.HTTPError(
            "https://example.test/health", 503, "Unavailable", None, None
        )

        result = check_application("https://example.test/health")

        self.assertFalse(result.is_up)
        self.assertEqual(result.status_code, 503)

    @patch("scripts.application_health_checker.urllib.request.urlopen")
    def test_invalid_url_is_rejected_without_a_request(self, urlopen):
        result = check_application("file:///etc/passwd")

        self.assertFalse(result.is_up)
        self.assertIsNone(result.status_code)
        urlopen.assert_not_called()

    @patch("scripts.application_health_checker.urllib.request.urlopen")
    def test_connection_error_means_down(self, urlopen):
        urlopen.side_effect = urllib.error.URLError("connection refused")

        result = check_application("http://127.0.0.1:9/health")

        self.assertFalse(result.is_up)
        self.assertIsNone(result.status_code)


if __name__ == "__main__":
    unittest.main()
