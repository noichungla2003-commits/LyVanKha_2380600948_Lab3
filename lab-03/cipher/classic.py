from string import ascii_letters, ascii_uppercase

ALPHABET = list(ascii_uppercase)


class CaesarCipher:
    def __init__(self):
        self.alphabet = ALPHABET

    def encrypt_text(self, text: str, key: int) -> str:
        return self._shift(text, key)

    def decrypt_text(self, text: str, key: int) -> str:
        return self._shift(text, -key)

    def _shift(self, text: str, key: int) -> str:
        alphabet_len = len(self.alphabet)
        output = []
        for letter in text.upper():
            if letter in self.alphabet:
                letter = self.alphabet[(self.alphabet.index(letter) + key) % alphabet_len]
            output.append(letter)
        return "".join(output)


class PlayFairCipher:
    def create_playfair_matrix(self, key):
        letters = []
        for letter in self._normalize(key) + ascii_uppercase.replace("J", ""):
            if letter not in letters:
                letters.append(letter)
        return [letters[i:i + 5] for i in range(0, 25, 5)]

    def find_letter_coords(self, matrix, letter):
        for row in range(len(matrix)):
            for col in range(len(matrix[row])):
                if matrix[row][col] == letter:
                    return row, col
        raise ValueError(f"Letter {letter} is not in the matrix")

    def playfair_encrypt(self, plain_text, matrix):
        text = self._normalize(plain_text)
        pairs = []
        i = 0
        while i < len(text):
            first = text[i]
            second = text[i + 1] if i + 1 < len(text) else "X"
            if first == second:
                second = "X"
                i += 1
            else:
                i += 2
            pairs.append(first + second)
        return "".join(self._transform(pair, matrix, 1) for pair in pairs)

    def playfair_decrypt(self, cipher_text, matrix):
        text = self._normalize(cipher_text)
        if len(text) % 2:
            raise ValueError("Cipher text must have an even number of letters")
        decrypted = "".join(self._transform(text[i:i + 2], matrix, -1) for i in range(0, len(text), 2))
        return self._remove_padding(decrypted)

    def _normalize(self, text):
        return "".join(letter for letter in text.upper().replace("J", "I") if letter in ascii_uppercase)

    def _transform(self, pair, matrix, step):
        row1, col1 = self.find_letter_coords(matrix, pair[0])
        row2, col2 = self.find_letter_coords(matrix, pair[1])
        if row1 == row2:
            return matrix[row1][(col1 + step) % 5] + matrix[row2][(col2 + step) % 5]
        if col1 == col2:
            return matrix[(row1 + step) % 5][col1] + matrix[(row2 + step) % 5][col2]
        return matrix[row1][col2] + matrix[row2][col1]

    def _remove_padding(self, text):
        if text.endswith("X"):
            text = text[:-1]
        plain = []
        for i, letter in enumerate(text):
            is_filler = letter == "X" and i % 2 == 1 and i + 1 < len(text) and text[i - 1] == text[i + 1]
            if not is_filler:
                plain.append(letter)
        return "".join(plain)


class RailFenceCipher:
    def rail_fence_encrypt(self, plain_text, num_rails):
        order = self._read_order(len(plain_text), num_rails)
        return "".join(plain_text[index] for index in order)

    def rail_fence_decrypt(self, cipher_text, num_rails):
        plain = [""] * len(cipher_text)
        for char, index in zip(cipher_text, self._read_order(len(cipher_text), num_rails)):
            plain[index] = char
        return "".join(plain)

    def _read_order(self, length, num_rails):
        if num_rails < 1:
            raise ValueError("Number of rails must be at least 1")
        cycle = max(2 * (num_rails - 1), 1)
        rail_of = [min(i % cycle, cycle - i % cycle) for i in range(length)]
        return sorted(range(length), key=lambda index: rail_of[index])


class TranspositionCipher:
    def encrypt(self, text, key):
        return "".join(text[index] for index in self._read_order(len(text), key))

    def decrypt(self, text, key):
        plain = [""] * len(text)
        for symbol, index in zip(text, self._read_order(len(text), key)):
            plain[index] = symbol
        return "".join(plain)

    def _read_order(self, length, key):
        if key < 1:
            raise ValueError("Key must be at least 1")
        return [pointer for col in range(key) for pointer in range(col, length, key)]


class VigenereCipher:
    def vigenere_encrypt(self, plain_text, key):
        return self._shift(plain_text, key, 1)

    def vigenere_decrypt(self, encrypted_text, key):
        return self._shift(encrypted_text, key, -1)

    def _shift(self, text, key, direction):
        key_shifts = [ord(k) - ord("A") for k in key.upper() if k in ascii_uppercase]
        if not key_shifts:
            raise ValueError("Key must contain at least one letter A-Z")
        output = []
        key_index = 0
        for char in text:
            if char in ascii_letters:
                base = ord("A") if char.isupper() else ord("a")
                shift = key_shifts[key_index % len(key_shifts)] * direction
                output.append(chr((ord(char) - base + shift) % 26 + base))
                key_index += 1
            else:
                output.append(char)
        return "".join(output)
