from django.test import SimpleTestCase, override_settings

from .auth_email_copy import auth_email_payload


class LocalizedAuthEmailTests(SimpleTestCase):
    @override_settings(DEBUG=True, FRONTEND_BASE_URL="http://localhost:3000")
    def test_preview_emails_include_localized_body_and_matching_link(self):
        for locale, expected in (("en", "Reset password"), ("ru", "Изменить пароль")):
            with self.subTest(locale=locale):
                payload = auth_email_payload("reset-password", "example-token", locale)
                url = f"http://localhost:3000/{locale}/reset-password/example-token/"
                self.assertIn(url, payload["text_content"])
                self.assertIn(url, payload["html_content"])
                self.assertIn(expected, payload["html_content"])

    @override_settings(DEBUG=False, FRONTEND_BASE_URL="https://example.test")
    def test_invalid_locale_keeps_georgian_and_production_links_use_existing_routes(self):
        georgian = auth_email_payload("activate", "example-token", "//invalid.test")
        self.assertEqual(georgian["subject"], "გაააქტიურე FlexDrive ანგარიში")
        english = auth_email_payload("activate", "example-token", "en")
        self.assertIn("https://example.test/activate/example-token/", english["text_content"])
