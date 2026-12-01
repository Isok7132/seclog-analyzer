
import pandas as pd

from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model

from logs import cleaning
from logs.models import SecurityEvent


class CleaningTests(TestCase):

    def test_valid_and_invalid_rows(self):
        raw = pd.DataFrame({
            "timestamp": [
                "2026-10-05 10:00:00",
                "қате уақыт",
                "2026-10-05 10:05:00",
                "2026-10-05 10:10:00",
                "2026-10-05 10:00:00",
            ],
            "source_ip": [
                "10.0.0.1",
                "10.0.0.2",
                "999.9.9.9",
                "10.0.0.4 ",
                "10.0.0.1",
            ],
            "username": ["admin", "admin", "admin", None, "admin"],
            "event_type": [
                "login_failed",
                "LOGIN_FAILED",
                "LOGIN_FAILED",
                "FILE_ACCESS",
                "LOGIN_FAILED",
            ],
            "severity": ["HIGH", "low", "low", "low", "high"],
        })

        clean, report = cleaning.clean_events_df(raw)

        self.assertEqual(report["total"], 5)
        self.assertEqual(report["invalid_timestamp"], 1)
        self.assertEqual(report["invalid_ip"], 1)
        self.assertEqual(report["duplicates"], 1)
        self.assertEqual(report["valid"], 2)
        self.assertEqual(
            list(clean["event_type"]),
            ["LOGIN_FAILED", "FILE_ACCESS"],
        )

    def test_missing_columns(self):
        with self.assertRaises(ValueError):
            cleaning.clean_events_df(
                pd.DataFrame({
                    "timestamp": ["2026-10-05 10:00:00"]
                })
            )


class UploadTests(TestCase):

    CSV = (
        "timestamp,source_ip,username,event_type,severity,message\n"
        "2026-10-05 10:00:00,10.0.0.1,admin,LOGIN_FAILED,low,ok\n"
        "2026-10-05 10:01:00,10.0.0.2,nurbek,FILE_ACCESS,medium,ok\n"
        "2026-10-05 10:02:00,999.9.9.9,guest,LOGIN_FAILED,low,bad ip\n"
    )

    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_superuser(
            username="admin",
            email="a@example.com",
            password="pass12345-test",
        )

    def test_requires_login(self):
        response = self.client.get(reverse("upload"))

        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])

    def test_valid_csv_is_imported_and_bad_rows_skipped(self):
        self.client.force_login(self.user)

        upload = SimpleUploadedFile(
            "log.csv",
            self.CSV.encode("utf-8"),
            content_type="text/csv",
        )

        response = self.client.post(
            reverse("upload"),
            {"csv_file": upload},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(SecurityEvent.objects.count(), 2)
        self.assertEqual(response.context["report"]["invalid_ip"], 1)

    def test_rejects_non_csv_extension(self):
        self.client.force_login(self.user)

        upload = SimpleUploadedFile(
            "log.txt",
            b"hello",
            content_type="text/plain",
        )

        response = self.client.post(
            reverse("upload"),
            {"csv_file": upload},
        )

        self.assertEqual(SecurityEvent.objects.count(), 0)
        self.assertContains(response, ".csv")
