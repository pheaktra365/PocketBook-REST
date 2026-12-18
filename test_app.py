from unittest.mock import patch
from database import open_db, ROOT
import unittest

from app import app, parse_amount


class PocketTests(unittest.TestCase):
    def setUp(self):
        db = open_db()
        self.addCleanup(db.close)
        with db, db.cursor() as cur:
            cur.execute("SET search_path TO pg_temp")
            schema = (ROOT / "schema.sql").read_text(encoding="utf-8")
            cur.execute(schema.replace("CREATE TABLE", "CREATE TEMP TABLE"))
        mock = patch("app.open_db", lambda: db)
        mock.start()
        self.addCleanup(mock.stop)
        self.addCleanup(app.config.update, app.config.copy())
        app.config.update(TESTING=True, KEEP_TEST_CONNECTION=True)
        self.client = app.test_client()
        self.client.get("/")
        with self.client.session_transaction() as session:
            self.data = dict(token=session["token"], month="2026-12", day="2026-12-14",
                             kind="Expense", category="Food", amount="2.50")

    def save(self, **changes):
        return self.client.post("/save", data=self.data | changes, follow_redirects=True).text

    def test_amount(self):
        self.assertEqual(parse_amount("0.29"), 29)
        for value in ["-1", "0", "1.001", "nan", ""]:
            with self.assertRaises(ValueError):
                parse_amount(value)

    def test_net(self):
        self.save(kind="Income", category="Salary", amount="100")
        self.assertIn("$97.50", self.save())

    def test_budget(self):
        self.save(action="budget", amount="2")
        self.assertIn("Over by $0.50", self.save())
        self.assertNotIn("Over by", self.client.get("/?month=2027-01").text)

    def test_export(self):
        self.save()
        self.save(day="2027-01-01")
        report = self.client.get("/export?month=2026-12").text
        self.assertIn("2026-12-14,Expense,Food,2.50", report)
        self.assertNotIn("2027", report)

    def test_delete(self):
        self.save()
        page = self.client.post("/delete/1", data=self.data, follow_redirects=True)
        self.assertIn("No entries", page.text)

    def test_bad_date(self):
        self.assertIn("Check the date", self.save(day="2026-02-30"))

    def test_no_token(self):
        self.assertEqual(self.client.post("/save").status_code, 400)

    def test_edit(self):
        self.save()
        self.save(entry_id="1", amount="12.25")
        report = self.client.get("/export?month=2026-12").text
        self.assertIn("Food,12.25", report)
        self.assertEqual(len(report.splitlines()), 2)

    def test_budget_update(self):
        self.save(action="budget", amount="1")
        self.save(action="budget", amount="10")
        self.assertIn("Left $7.50", self.save())

    def test_api_guards(self):
        for method, suffix in [("POST", ""), ("PUT", "/1"), ("DELETE", "/1")]:
            res = self.client.open("/api/entries" + suffix, method=method)
            self.assertEqual(res.status_code, 403)
        self.assertEqual(self.client.get("/api/entries").json["count"], 0)

    def test_api_invalid_input(self):
        headers = {"X-CSRF-Token": self.data["token"]}
        for value in ["0", "1.234", -2, None]:
            data = dict(day="2026-12-18", kind="Expense", category="Food", amount=value)
            res = self.client.post("/api/entries", headers=headers, json=data)
            self.assertEqual(res.status_code, 400)
        self.assertEqual(self.client.post("/api/entries", headers=headers).status_code, 415)
        self.assertEqual(self.client.get("/api/entries?month=2026-13").status_code, 400)
        self.assertEqual(self.client.get("/api/entries").json["count"], 0)
