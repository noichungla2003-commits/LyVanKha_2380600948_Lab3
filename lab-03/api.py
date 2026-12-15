from pathlib import Path

from flask import Flask, abort, jsonify, request

from cipher.classic import (CaesarCipher, PlayFairCipher, RailFenceCipher,
                            TranspositionCipher, VigenereCipher)
from cipher.ecc import ECCCipher
from cipher.rsa import RSACipher

app = Flask(__name__)
app.config["KEY_ROOT"] = Path(__file__).resolve().parent / "cipher"
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
ciphers = {"rsa": RSACipher(), "ecc": ECCCipher()}


def field(name):
    data = request.get_json(silent=True)
    value = data.get(name) if isinstance(data, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Enter a non-empty {name}.")
    return value


def key_dir(algorithm):
    if algorithm not in ciphers:
        abort(404)
    return app.config["KEY_ROOT"] / algorithm / "keys"


def load_key(algorithm, kind):
    return (key_dir(algorithm) / f"{kind}Key.pem").read_bytes()


@app.errorhandler(FileNotFoundError)
def missing_keys(error):
    return jsonify(error="Generate keys first."), 409


@app.errorhandler(ValueError)
def bad_input(error):
    return jsonify(error=str(error)), 400


@app.before_request
def check_origin():
    if request.headers.get("Sec-Fetch-Site") == "cross-site":
        abort(403)


@app.post("/api/<algorithm>/<any(encrypt,decrypt):action>")
def classic(algorithm, action):
    encrypting = action == "encrypt"
    text = field("plain_text" if encrypting else "cipher_text")
    key = field("key")
    if algorithm == "caesar":
        cipher = CaesarCipher()
        transform = cipher.encrypt_text if encrypting else cipher.decrypt_text
        result = transform(text, int(key))
    elif algorithm == "vigenere":
        cipher = VigenereCipher()
        transform = cipher.vigenere_encrypt if encrypting else cipher.vigenere_decrypt
        result = transform(text, key)
    elif algorithm == "playfair":
        cipher = PlayFairCipher()
        transform = cipher.playfair_encrypt if encrypting else cipher.playfair_decrypt
        result = transform(text, cipher.create_playfair_matrix(key))
    elif algorithm in ("railfence", "transposition"):
        if not 1 <= int(key) <= 10000:
            raise ValueError("Choose a number from 1 to 10000.")
        if algorithm == "railfence":
            cipher = RailFenceCipher()
            transform = cipher.rail_fence_encrypt if encrypting else cipher.rail_fence_decrypt
        else:
            cipher = TranspositionCipher()
            transform = cipher.encrypt if encrypting else cipher.decrypt
        result = transform(text, int(key))
    else:
        abort(404)
    suffix = "message" if algorithm == "caesar" else "text"
    return jsonify({f"{action}ed_{suffix}": result})


@app.get("/api/<algorithm>/generate_keys")
def generate_keys(algorithm):
    folder = key_dir(algorithm)
    folder.mkdir(parents=True, exist_ok=True)
    private, public = ciphers[algorithm].generate_keys()
    (folder / "privateKey.pem").write_bytes(private)
    (folder / "publicKey.pem").write_bytes(public)
    return jsonify(message="Keys generated successfully")


@app.post("/api/rsa/encrypt")
def encrypt():
    if field("key_type") != "public":
        raise ValueError("Encryption requires the public key.")
    ciphertext = ciphers["rsa"].encrypt(field("message"), load_key("rsa", "public"))
    return jsonify(encrypted_message=ciphertext.hex())


@app.post("/api/rsa/decrypt")
def decrypt():
    if field("key_type") != "private":
        raise ValueError("Decryption requires the private key.")
    data = bytes.fromhex(field("ciphertext"))
    message = ciphers["rsa"].decrypt(data, load_key("rsa", "private"))
    return jsonify(decrypted_message=message)


@app.post("/api/<algorithm>/sign")
def sign(algorithm):
    private = load_key(algorithm, "private")
    signature = ciphers[algorithm].sign(field("message"), private)
    return jsonify(signature=signature.hex())


@app.post("/api/<algorithm>/verify")
def verify(algorithm):
    public = load_key(algorithm, "public")
    signature = bytes.fromhex(field("signature"))
    valid = ciphers[algorithm].verify(field("message"), signature, public)
    return jsonify(is_verified=valid)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, threaded=False)
