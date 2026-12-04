from django.test import Client, TestCase
from django.urls import reverse

from .models import ContactMessage


class PortfolioViewsTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_home_page_renders_all_sections_and_assets(self):
        response = self.client.get(reverse("portfolio:home"))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")

        for expected in [
            "ALMORADZMI S. SAMUDDIN",
            "09460254093",
            "almoradzmisamuddin734@gmail.com",
            "My Life as a",
            "Basketball",
            "Badminton",
            "Volleyball",
            "Figma",
            "Photoshop",
            "Video Editing",
            "Django",
            "JavaScript",
            "HTML",
            "CSS",
        ]:
            self.assertIn(expected, html)

        for asset_pattern in [
            r"/static/images/profile(?:\.[a-f0-9]+)?\.jpg",
            r"/static/images/basketball(?:\.[a-f0-9]+)?\.svg",
            r"/static/images/badminton(?:\.[a-f0-9]+)?\.svg",
            r"/static/images/volleyball(?:\.[a-f0-9]+)?\.svg",
            r"/static/images/design_studio(?:\.[a-f0-9]+)?\.svg",
            r"/static/images/web_dev(?:\.[a-f0-9]+)?\.svg",
        ]:
            self.assertRegex(html, asset_pattern)

    def test_contact_form_ajax_valid_submission(self):
        response = self.client.post(
            reverse("portfolio:contact_submit"),
            data={
                "name": "Test Visitor",
                "email": "visitor@example.com",
                "subject": "Portfolio Inquiry",
                "message": "Hello Almoradzmi, great portfolio website!",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["success"])
        self.assertEqual(ContactMessage.objects.count(), 1)
        saved = ContactMessage.objects.first()
        self.assertEqual(saved.name, "Test Visitor")
        self.assertEqual(saved.email, "visitor@example.com")

    def test_contact_form_ajax_invalid_submission(self):
        response = self.client.post(
            reverse("portfolio:contact_submit"),
            data={
                "name": "A",
                "email": "not-an-email",
                "subject": "",
                "message": "Hi",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 400)
        payload = response.json()
        self.assertFalse(payload["success"])
        self.assertIn("name", payload["errors"])
        self.assertIn("email", payload["errors"])
        self.assertIn("message", payload["errors"])
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_contact_form_standard_post_redirect(self):
        response = self.client.post(
            reverse("portfolio:home"),
            data={
                "name": "Jane Doe",
                "email": "jane@example.com",
                "subject": "Hello",
                "message": "Just wanted to say your portfolio looks clean!",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)
