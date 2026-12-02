# Подпись файла в OpenSSL

В практикуме один и тот же файл `message.txt` подписывается двумя разными ключами RSA длиной 2048 бит. В обоих случаях используется SHA-256.

| Вариант | Открытый ключ | Подпись |
| --- | --- | --- |
| Закрытый ключ без пароля | `result/public.pem` | `result/message.sig` |
| Закрытый ключ с паролем | `result/public-protected.pem` | `result/message-protected.sig` |

Закрытые ключи расположены в `result/private/`. Git игнорирует эту папку. Для второго закрытого ключа OpenSSL шифрует PEM с помощью AES-256-CBC. Заголовок `BEGIN ENCRYPTED PRIVATE KEY` виден в демонстрации.

## Запуск в Git Bash

Из этого каталога выполните:

```bash
bash demo.sh
```

Сценарий выводит выполненные команды и два ответа `Verified OK`. По умолчанию пароль генерируется на время демонстрации. Для повторного запуска укажите имя нового каталога. Чтобы задать собственный пароль и позднее воспользоваться закрытым ключом, добавьте `--ask-pass`.

```bash
bash demo.sh --ask-pass result-2
```

## Проверка готовых подписей

OpenSSL проверяет подпись по открытому ключу и исходному файлу. Пароль требуется для чтения защищённого закрытого ключа при подписи. Для проверки подписи достаточно:

```bash
openssl dgst -sha256 -verify result/public.pem \
    -signature result/message.sig message.txt
openssl dgst -sha256 -verify result/public-protected.pem \
    -signature result/message-protected.sig message.txt
```

- [Инструкция из задания](https://www.zimuel.it/blog/sign-and-verify-a-file-using-openssl)
- [Документация OpenSSL по подписи и проверке](https://docs.openssl.org/3.5/man1/openssl-dgst/)
