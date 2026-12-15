import sys
from pathlib import Path

import requests
from PyQt5 import QtWidgets, uic

CLASSIC = {
    "caesar": ("Caesar", "Shift", "3"),
    "vigenere": ("Vigenère", "Keyword", "LEMON"),
    "railfence": ("Rail Fence", "Rails", "3"),
    "playfair": ("Playfair", "Keyword", "MONARCHY"),
    "transposition": ("Transposition", "Columns", "3"),
}
UI = Path(__file__).resolve().parent / "ui"


def call_api(algorithm, action, **data):
    port = 5001
    url = f"http://127.0.0.1:{port}/api/{algorithm}/{action}"
    try:
        if action == "generate_keys":
            response = requests.get(url, timeout=15)
        else:
            response = requests.post(url, json=data, timeout=8)
        result = response.json()
    except requests.RequestException as error:
        raise ValueError(f"Check the API on port {port}.") from error
    if not response.ok:
        raise ValueError(result.get("error", "Request failed."))
    return result


class Window(QtWidgets.QMainWindow):
    def __init__(self, algorithm):
        super().__init__()
        form = "caesar" if algorithm in CLASSIC else algorithm
        uic.loadUi(str(UI / f"{form}.ui"), self)
        self.resize(900 if form in ("rsa", "signatures") else 540, 530)
        if algorithm in CLASSIC:
            title, label, example = CLASSIC[algorithm]
            self.setWindowTitle(title)
            self.heading.setText(title)
            self.keyLabel.setText(label)
            self.key.setText(example)
        if algorithm in CLASSIC or algorithm == "rsa":
            for action in ("encrypt", "decrypt"):
                self.bind(action, self.transform, algorithm, action)
        if algorithm == "signatures":
            self.setup_signing("rsa", "rsa")
            self.setup_signing("ecc", "ecc")
        elif algorithm in ("rsa", "ecc"):
            self.setup_signing(algorithm, "")

    def bind(self, name, callback, *args):
        button = getattr(self, name)
        button.clicked.connect(lambda checked=False: self.run(callback, *args))

    def run(self, callback, *args):
        try:
            self.status.setText(callback(*args))
        except (ValueError, KeyError) as error:
            self.status.setText(str(error))

    def transform(self, algorithm, action):
        encrypting = action == "encrypt"
        source, target = (self.plain, self.encrypted) if encrypting else (self.encrypted, self.plain)
        text = source.toPlainText()
        if not text:
            raise ValueError("Enter the input text first.")
        if algorithm == "rsa":
            name = "message" if encrypting else "ciphertext"
            payload = {name: text, "key_type": "public" if encrypting else "private"}
        else:
            key = self.key.text().strip()
            if not key:
                raise ValueError("Enter a key.")
            if algorithm in ("railfence", "transposition") and not 1 <= int(key) <= 10000:
                raise ValueError("Choose a number from 1 to 10000.")
            payload = {"plain_text" if encrypting else "cipher_text": text, "key": key}
        suffix = "message" if algorithm in ("caesar", "rsa") else "text"
        result = call_api(algorithm, action, **payload)
        target.setPlainText(result[f"{action}ed_{suffix}"])
        return "Encrypted." if encrypting else "Decrypted."

    def setup_signing(self, algorithm, prefix):
        for action in ("generate", "sign", "verify"):
            self.bind(prefix + action, self.signing, algorithm, prefix, action)
        for name in ("message", "signature"):
            getattr(self, prefix + name).textChanged.connect(self.status.clear)

    def signing(self, algorithm, prefix, action):
        title = algorithm.upper()
        if action == "generate":
            answer = QtWidgets.QMessageBox.question(
                self, title, f"Generate a new {title} pair? This replaces any previous keys.",
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)
            if answer != QtWidgets.QMessageBox.Yes:
                return "Cancelled."
            call_api(algorithm, "generate_keys")
            return f"{title} keys generated."
        message = getattr(self, prefix + "message").toPlainText()
        signature = getattr(self, prefix + "signature")
        if action == "sign":
            signature.setPlainText(call_api(algorithm, action, message=message)["signature"])
            return f"{title} message signed."
        result = call_api(algorithm, action, message=message, signature=signature.toPlainText())
        return f"{title} signature valid." if result["is_verified"] else f"{title} signature invalid."


class Dashboard(QtWidgets.QTabWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lab 03  ·  Cryptography")
        self.resize(1000, 600)
        for name in [*CLASSIC, "rsa", "ecc", "signatures"]:
            window = Window(name)
            self.addTab(window, window.windowTitle())


def launch(name=None):
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet("""
        QWidget { font: 10pt 'Segoe UI'; color: #16324a; background: #f3f7fa; }
        QLabel#heading { font: bold 19pt 'Segoe UI'; padding: 8px 0; }
        QLabel#status { color: #115963; padding: 7px; background: #dfeef0; }
        QPlainTextEdit, QLineEdit { background: white; border: 1px solid #b6cbd9;
            border-radius: 5px; padding: 7px; }
        QPushButton { padding: 9px; background: #12655f; color: white; border-radius: 5px; }
        QPushButton:hover { background: #0c4c49; }
        QTabBar::tab { padding: 11px; background: #e2ebf1; }
        QTabBar::tab:selected { color: white; background: #16324a; }
    """)
    window = Window(name) if name else Dashboard()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    launch()
