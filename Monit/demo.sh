#!/usr/bin/env bash
set -euo pipefail

lab=/opt/monit-cscn
watch=monit-cscn-watch.service
smtp=monit-cscn-smtp.service
url=http://127.0.0.1:18080/

systemctl is-active --quiet "$watch"
systemctl is-active --quiet "$smtp"
since=$(date '+%Y-%m-%d %H:%M:%S.%6N')
smtp_cursor=$(journalctl -u "$smtp" -n 1 --show-cursor --no-pager -o cat |
    sed -n 's/^-- cursor: //p')
test -n "$smtp_cursor"

deliveries() {
    journalctl -u "$smtp" --after-cursor="$smtp_cursor" --no-pager -o cat
}
old_pid=$(cat "$lab/nginx.pid")
before=$(curl -fsS "$url")
echo "Before stop: lab nginx PID $old_pid, $before"
/usr/bin/python3 "$lab/send_manual.py"

echo "Stopping lab nginx..."
/usr/sbin/nginx -e stderr -p "$lab/" -c nginx.conf -s quit

for attempt in {1..20}; do
    new_pid=$(cat "$lab/nginx.pid" 2>/dev/null || true)
    if [[ -n "$new_pid" && "$new_pid" != "$old_pid" ]] &&
        curl -fsS "$url" >/dev/null 2>&1 &&
        deliveries |
            grep -F 'SMTP delivered to admin@monit.test | Monit: nginx-lab Does not exist' >/dev/null; then
        break
    fi
    sleep 1
done

echo
echo "Monit journal:"
journalctl -u "$watch" --since "$since" --no-pager -o short-iso
echo
echo "Local inbox delivery:"
deliveries
echo
if [[ -z "$new_pid" || "$new_pid" == "$old_pid" ]]; then
    echo "Expected a new lab nginx PID." >&2
    exit 1
fi
deliveries |
    grep -F 'SMTP delivered to admin@monit.test | Monit: nginx-lab Does not exist' >/dev/null
deliveries | grep -F 'SMTP delivered to admin@monit.test | Manual SMTP test' >/dev/null
after=$(curl -fsS "$url")
echo "After restart: lab nginx PID $new_pid, $after"
curl -sS -o /dev/null -w 'Existing site on port 80: HTTP %{http_code}\n' http://127.0.0.1/
