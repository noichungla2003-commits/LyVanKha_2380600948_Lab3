# Lab 03 · Desktop cryptography

Python 3.10, PyQt5 and Flask. The dashboard has eight tabs. Five use classical cipher functions adapted from Lab 02, two demonstrate RSA and ECC, and the last one places both signature workflows side by side.

## Run on Windows

Open PowerShell at the repository root. Install the dependencies once.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r lab-03/requirements.txt
```

Run the two commands in separate terminals from the same root. Leave the API running while using the desktop client.

```powershell
.\.venv\Scripts\python.exe lab-03/api.py
.\.venv\Scripts\python.exe lab-03/desktop.py
```


All eight tabs use the local API on port 5001. Press Ctrl+C in the server terminal to stop it.

For an individual window, replace desktop.py with caesar_cipher.py, rsa_cipher.py, ecc_cipher.py or signatures_cipher.py. Edit the forms in lab-03/ui with Qt Designer. The client loads them directly with PyQt5.uic. The five classical algorithms share one form.

## Manual checks

Enter the input and key, select Encrypt, compare the output, then select Decrypt.

| Tab | Input | Key | Expected ciphertext |
| --- | --- | --- | --- |
| Caesar | HELLO | 3 | KHOOR |
| Vigenère | ATTACKATDAWN | LEMON | LXFOPVEFRNHR |
| Rail Fence | WEAREDISCOVEREDFLEEATONCE | 3 | WECRLTEERDSOEEFEAOCAIVDEN |
| Playfair | INSTRUMENTS | MONARCHY | GATLMZCLRQXA |
| Transposition | ABCDEFG | 3 | ADGBECF |

Caesar uppercases input. Playfair combines I/J, drops nonletters and removes likely X padding, so the original spelling may change.

1. Generate RSA keys. Encrypt `HUTECH University` and decrypt it. Expect the same message. RSA-OAEP with SHA-256 accepts up to 190 UTF-8 bytes with this 2048-bit key.
2. Sign a message in RSA and verify it. Change one character in the message and verify again. Expect an invalid signature.
3. Generate ECC keys and repeat the signing check. Change a single hex digit in the signature to check rejection.
4. Open Digital signatures. Use both columns independently with the same message and the existing key pairs.

## API examples

Import [the Postman collection](lab-03/Lab03.postman_collection.json) and run each folder in order. The collection saves ciphertext and signatures for later requests. Key generation replaces the current pair for that algorithm. Old signatures and ciphertext will no longer work with the new keys.

Lab 03 stores local PEM files under each algorithm's keys directory. Git ignores these files. This teaching demo uses local, unauthenticated HTTP and unencrypted private key files. Use sample data only.
## Automated checks

Run `.\.venv\Scripts\python.exe -m unittest discover -s lab-03 -v` at the repository root. The tests run the Qt controls offscreen and use Flask's test client with temporary keys.
