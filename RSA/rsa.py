import base64
import binascii
import math
import sys


def is_prime(number):
    if number < 2:
        return False
    if number % 2 == 0:
        return number == 2

    for divisor in range(3, math.isqrt(number) + 1, 2):
        if number % divisor == 0:
            return False
    return True


def generate_keys(p, q):
    if not is_prime(p) or not is_prime(q):
        raise ValueError("p и q должны быть простыми числами.")
    if p == q:
        raise ValueError("p и q должны быть разными.")

    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    if e >= phi or math.gcd(e, phi) != 1:
        for e in range(3, phi, 2):
            if math.gcd(e, phi) == 1:
                break
        else:
            raise ValueError("Для этой пары p и q выберите простые числа побольше.")

    d = pow(e, -1, phi)
    return (e, n), (d, n)


def transform_number(number, key):
    exponent, modulus = key
    if not 0 <= number < modulus:
        raise ValueError(f"Число должно быть от 0 до {modulus - 1}.")
    return pow(number, exponent, modulus)


def encrypt_text(text, public_key):
    _, n = public_key
    block_size = (n.bit_length() + 7) // 8
    encrypted = bytearray()

    for char in text:
        code = ord(char)
        if code >= n:
            raise ValueError(f"Код символа {char!r} равен {code}. Выберите p и q, чтобы n > {code}.")
        cipher_number = transform_number(code, public_key)
        encrypted.extend(cipher_number.to_bytes(block_size, "big"))

    return base64.b64encode(encrypted).decode("ascii")


def decrypt_text(encoded, private_key):
    _, n = private_key
    block_size = (n.bit_length() + 7) // 8
    try:
        encrypted = base64.b64decode(encoded, validate=True)
    except binascii.Error as error:
        raise ValueError("Некорректный текст Base64.") from error
    if len(encrypted) % block_size != 0:
        raise ValueError("Шифротекст содержит неполный блок RSA.")

    chars = []
    for offset in range(0, len(encrypted), block_size):
        block = encrypted[offset:offset + block_size]
        cipher_number = int.from_bytes(block, "big")
        chars.append(chr(transform_number(cipher_number, private_key)))

    return "".join(chars)


def main():
    try:
        p = int(input("Введите p: "))
        q = int(input("Введите q: "))
        public_key, private_key = generate_keys(p, q)

        print(f"Открытый ключ (e, n): {public_key}")
        print(f"Закрытый ключ (d, n): {private_key}")

        _, n = public_key
        number = int(input(f"Введите число m (0 ≤ m < {n}): "))
        encrypted_number = transform_number(number, public_key)
        decrypted_number = transform_number(encrypted_number, private_key)
        print(f"Зашифрованное число: {encrypted_number}")
        print(f"Расшифрованное число: {decrypted_number}")
        print(f"Проверка числа: {'совпадает' if number == decrypted_number else 'не совпадает'}")

        message = input("Введите текст: ")
        encrypted_text = encrypt_text(message, public_key)
        decrypted_text = decrypt_text(encrypted_text, private_key)
        print(f"Шифротекст Base64: {encrypted_text}")
        print(f"Расшифрованный текст: {decrypted_text}")
        print(f"Проверка текста: {'совпадает' if message == decrypted_text else 'не совпадает'}")
        return 0 if number == decrypted_number and message == decrypted_text else 1
    except (ValueError, EOFError) as error:
        print(f"Ошибка: {error or 'ввод прерван'}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
