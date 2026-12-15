import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5.QtWidgets import QApplication, QMessageBox

from api import app
from desktop import Dashboard


class LabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication.instance() or QApplication([])
        cls.window = Dashboard()
        cls.client = app.test_client()

    def setUp(self):
        keys = tempfile.TemporaryDirectory()
        self.addCleanup(keys.cleanup)
        config = patch.dict(app.config, KEY_ROOT=Path(keys.name), TESTING=True)
        config.start()
        self.addCleanup(config.stop)
        # Keep real requests and responses inside Flask's test client.
        def local_call(algorithm, action, **data):
            url = f"/api/{algorithm}/{action}"
            response = self.client.post(url, json=data) if data else self.client.get(url)
            if response.status_code != 200:
                raise ValueError(response.json["error"])
            return response.json

        for mock in (patch("desktop.call_api", local_call),
                     patch.object(QMessageBox, "question", return_value=QMessageBox.Yes)):
            mock.start()
            self.addCleanup(mock.stop)

    def test_classical_tabs(self):
        samples = [
            ("HELLO", "KHOOR"),
            ("ATTACKATDAWN", "LXFOPVEFRNHR"),
            ("WEAREDISCOVEREDFLEEATONCE", "WECRLTEERDSOEEFEAOCAIVDEN"),
            ("INSTRUMENTS", "GATLMZCLRQXA"),
            ("ABCDEFG", "ADGBECF"),
        ]
        self.assertEqual(self.window.count(), 8)
        for index, (plain, expected) in enumerate(samples):
            with self.subTest(tab=index):
                tab = self.window.widget(index)
                tab.plain.setPlainText(plain)
                tab.encrypt.click()
                self.assertEqual(tab.encrypted.toPlainText(), expected)
                tab.plain.clear()
                tab.decrypt.click()
                self.assertEqual(tab.plain.toPlainText(), plain)

    def test_rsa(self):
        tab = self.window.widget(5)
        tab.generate.click()
        tab.plain.setPlainText("HUTECH University")
        tab.encrypt.click()
        self.assertEqual(len(tab.encrypted.toPlainText()), 512)
        tab.plain.clear()
        tab.decrypt.click()
        self.assertEqual(tab.plain.toPlainText(), "HUTECH University")

    def test_signatures(self):
        for index, prefix in [(5, ""), (6, ""), (7, "rsa"), (7, "ecc")]:
            with self.subTest(tab=index, algorithm=prefix):
                tab = self.window.widget(index)
                getattr(tab, prefix + "generate").click()
                message = getattr(tab, prefix + "message")
                signature = getattr(tab, prefix + "signature")
                verify = getattr(tab, prefix + "verify")
                message.setPlainText("Đại học HUTECH")
                getattr(tab, prefix + "sign").click()
                verify.click()
                self.assertIn("signature valid.", tab.status.text())
                original = signature.toPlainText()
                signature.setPlainText(f"{int(original[0], 16) ^ 1:x}" + original[1:])
                verify.click()
                self.assertIn("signature invalid.", tab.status.text())
                signature.setPlainText(original)
                message.setPlainText("Edited")
                verify.click()
                self.assertIn("signature invalid.", tab.status.text())

    def test_invalid_input(self):
        self.assertEqual(self.client.post("/api/ecc/sign", json={"message": "X"}).status_code, 409)
        self.assertEqual(self.client.post("/api/rsa/encrypt", json={"key_type": "private"}).status_code, 400)
        self.assertEqual(self.client.post("/api/caesar/encrypt", json={}).status_code, 400)


if __name__ == "__main__":
    unittest.main()
