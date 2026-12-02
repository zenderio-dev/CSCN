# HTTPS в Nginx

Учебный сайт `cscn-nginx.test` работает в Ubuntu WSL на HTTP (порт 80) и HTTPS (порт 443). В Windows `hosts` добавлена строка `127.0.0.1 cscn-nginx.test`.

## Файлы

- `cscn-nginx.test.conf` — конфиг сайта для `/etc/nginx/conf.d/`.
- `index.html` — страница сайта. Она показывает протокол, по которому открыта.
- `nginx.crt.txt` — публичный сертификат PEM для сдачи в Forlabs.

Пара RSA 2048 и самоподписанный сертификат выпущены OpenSSL на 365 дней. Сертификат содержит SAN `DNS:cscn-nginx.test`.

```bash
ssl=/etc/nginx/ssl/cscn-nginx.test
sudo mkdir -p "$ssl"
sudo chmod 700 "$ssl"
sudo openssl req -x509 -noenc -days 365 -newkey rsa:2048 -sha256 \
    -subj '/CN=cscn-nginx.test' \
    -addext 'subjectAltName=DNS:cscn-nginx.test' \
    -addext 'basicConstraints=critical,CA:FALSE' \
    -addext 'extendedKeyUsage=serverAuth' \
    -keyout "$ssl/nginx.key" -out "$ssl/nginx.crt"
sudo chmod 600 "$ssl/nginx.key"
```

Закрытый ключ хранится в WSL по пути `/etc/nginx/ssl/cscn-nginx.test/nginx.key`.

После размещения страницы в `/var/www/cscn-nginx.test/` и конфига в `/etc/nginx/conf.d/`:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

## Проверка

Для проверки в Windows держите Ubuntu WSL запущенной. Если WSL остановилась, выполните `wsl.exe -d Ubuntu` и оставьте окно открытым.

Откройте `http://cscn-nginx.test/` и `https://cscn-nginx.test/`. Браузер может запросить ручное подтверждение для самоподписанного сертификата. На скриншоте для сдачи должны быть видны адрес HTTPS и страница с текстом «Подключение по HTTPS».

Для проверки в Git Bash из этой папки:

```bash
curl --noproxy '*' -I http://cscn-nginx.test/
curl --noproxy '*' --cacert nginx.crt.txt -I https://cscn-nginx.test/
```

- [Документация Nginx по HTTPS](https://nginx.org/en/docs/http/configuring_https_servers.html)
