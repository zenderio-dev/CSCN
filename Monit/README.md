# Monit и Nginx

Учебный Nginx отвечает на `http://127.0.0.1:18080/`. Monit проверяет его PID и HTTP-ответ каждые три секунды. Если процесс остановлен, Monit вызывает команду запуска Nginx. Записи Monit видны в системном журнале Ubuntu.

## Демонстрация

На настроенном стенде выполните в PowerShell:

```powershell
wsl.exe -d Ubuntu -u root --exec bash /opt/monit-cscn/demo.sh
```

Сценарий показывает PID рабочего Nginx, отправляет тестовое письмо, останавливает учебный процесс, ждёт его восстановления и выводит журнал за время опыта. Для скриншота в кадре должны быть строки `process is not running`, `trying to restart`, новый PID и две доставки в локальный ящик.

Только журнал Monit можно посмотреть отдельно:

```powershell
wsl.exe -d Ubuntu -u root --exec journalctl -u monit-cscn-watch.service -n 25 --no-pager
```

## Как устроена отправка

`smtp_inbox.py` принимает SMTP на `127.0.0.1:12525` и сохраняет письма для `admin@monit.test` в локальный Maildir `/opt/monit-cscn/inbox`. `send_manual.py` отправляет тестовое письмо через этот сервер. В `monitrc` директива `set mailserver` указывает тот же порт, а `alert` отправляет письмо при исчезновении процесса или ошибке HTTP-проверки. Для демонстрации используется локальный ящик.

## Настройка в Ubuntu WSL

Команды выполняются в Ubuntu с правами root. Для стенда нужны установленные Nginx, Python 3 и curl. Подготовьте пустой каталог `/opt/monit-cscn`, проверьте, что порты 18080 и 12525 свободны, затем запустите следующие команды из папки с исходниками.

```bash
lab=/opt/monit-cscn
install -d "$lab/runtime"
install -m 0600 monitrc "$lab/monitrc"
install -m 0644 nginx.conf smtp_inbox.py send_manual.py "$lab/"
install -m 0755 demo.sh "$lab/demo.sh"

packages=$(mktemp -d)
chown _apt:root "$packages"
(
    cd "$packages"
    apt-get download monit python3-aiosmtpd python3-public
    for package in ./*.deb; do
        dpkg-deb -x "$package" "$lab/runtime"
    done
)

/usr/sbin/nginx -e stderr -p "$lab/" -c nginx.conf -t
"$lab/runtime/usr/bin/monit" -c "$lab/monitrc" -t

systemd-run --unit=monit-cscn-smtp \
    --setenv=PYTHONPATH="$lab/runtime/usr/lib/python3/dist-packages" \
    /usr/bin/python3 "$lab/smtp_inbox.py"

# После запуска приёмника проверьте ручную отправку.
python3 "$lab/send_manual.py"

/usr/sbin/nginx -e stderr -p "$lab/" -c nginx.conf
systemd-run --unit=monit-cscn-watch \
    "$lab/runtime/usr/bin/monit" -I -c "$lab/monitrc"
```

Службы стенда запущены через `systemd-run`. После полного выключения WSL команды запуска нужно выполнить заново.

- [Инструкция из задания](https://sheensay.ru/monit)
- [Документация Monit](https://mmonit.com/monit/documentation/monit.html)
