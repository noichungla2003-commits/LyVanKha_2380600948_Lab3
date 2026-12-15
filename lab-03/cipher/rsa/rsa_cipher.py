from Crypto.Cipher import PKCS1_OAEP
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15


class RSACipher:
    def generate_keys(self):
        key = RSA.generate(2048)
        return key.export_key(), key.public_key().export_key()

    def encrypt(self, message, public):
        data = message.encode("utf-8")
        if len(data) > 190:
            raise ValueError("RSA accepts up to 190 UTF-8 bytes per message.")
        return PKCS1_OAEP.new(RSA.import_key(public), hashAlgo=SHA256).encrypt(data)

    def decrypt(self, ciphertext, private):
        cipher = PKCS1_OAEP.new(RSA.import_key(private), hashAlgo=SHA256)
        return cipher.decrypt(ciphertext).decode("utf-8")

    def sign(self, message, private):
        digest = SHA256.new(message.encode("utf-8"))
        return pkcs1_15.new(RSA.import_key(private)).sign(digest)

    def verify(self, message, signature, public):
        digest = SHA256.new(message.encode("utf-8"))
        verifier = pkcs1_15.new(RSA.import_key(public))
        try:
            verifier.verify(digest, signature)
            return True
        except (ValueError, TypeError):
            return False
