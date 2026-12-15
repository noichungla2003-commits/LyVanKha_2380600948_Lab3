from hashlib import sha256

from ecdsa import BadSignatureError, NIST256p, SigningKey, VerifyingKey


class ECCCipher:
    def generate_keys(self):
        key = SigningKey.generate(curve=NIST256p)
        return key.to_pem(), key.verifying_key.to_pem()

    def sign(self, message, private):
        key = SigningKey.from_pem(private)
        return key.sign_deterministic(message.encode("utf-8"), hashfunc=sha256)

    def verify(self, message, signature, public):
        key = VerifyingKey.from_pem(public)
        try:
            return key.verify(signature, message.encode("utf-8"), hashfunc=sha256)
        except BadSignatureError:
            return False
