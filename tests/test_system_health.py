import unittest

from scripts.system_health_monitor import HealthSnapshot, HealthThresholds, find_alerts


class SystemHealthTests(unittest.TestCase):
    def test_metrics_under_thresholds_do_not_alert(self):
        metrics = HealthSnapshot(25.0, 40.0, 60.0, 100)

        self.assertEqual(find_alerts(metrics, HealthThresholds()), [])

    def test_each_metric_over_threshold_has_an_alert(self):
        metrics = HealthSnapshot(81.0, 86.0, 91.0, 501)

        alerts = find_alerts(metrics, HealthThresholds())

        self.assertEqual(len(alerts), 4)
        self.assertTrue(any("CPU" in alert for alert in alerts))
        self.assertTrue(any("Memory" in alert for alert in alerts))
        self.assertTrue(any("Disk" in alert for alert in alerts))
        self.assertTrue(any("processes" in alert for alert in alerts))

    def test_values_equal_to_threshold_do_not_alert(self):
        thresholds = HealthThresholds(80.0, 85.0, 90.0, 500)
        metrics = HealthSnapshot(80.0, 85.0, 90.0, 500)

        self.assertEqual(find_alerts(metrics, thresholds), [])


if __name__ == "__main__":
    unittest.main()
