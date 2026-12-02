import argparse
import io
import ipaddress
import re
import socket
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import BadZipFile, ZipFile


def split_values(field):
    return [value.strip() for value in field.split(",") if value.strip()]


def normalize_domain(domain):
    return domain.rstrip(".").encode("idna").decode("ascii").lower()


def load_registry(path):
    urls, domains, addresses, networks = set(), set(), set(), set()

    with ZipFile(path) as archive, archive.open("register.txt") as member:
        for line in io.TextIOWrapper(member, encoding="utf-8-sig"):
            if not line.strip():
                continue
            _, fields = line.rstrip("\r\n").split(";", 1)
            # В URL встречаются точки с запятой, поэтому последние поля берём справа.
            url_field, domain_field, ip_field = fields.rsplit(";", 2)
            urls.update(split_values(url_field))
            domains.update(normalize_domain(domain) for domain in split_values(domain_field))

            for value in split_values(ip_field):
                if "/" in value:
                    networks.add(ipaddress.ip_network(value, strict=False))
                else:
                    addresses.add(ipaddress.ip_address(value))

    return urls, domains, addresses, networks


def get_host(url):
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Введите полный URL, например https://example.com/.")
    host = parsed.hostname
    if any(char.isspace() for char in host):
        raise ValueError("Имя хоста содержит пробельный символ.")
    if parsed.port == 0:
        raise ValueError("Порт должен быть больше нуля.")

    try:
        return str(ipaddress.ip_address(host))
    except ValueError:
        domain = normalize_domain(host)
        labels = domain.split(".")
        if len(domain) > 253 or not all(
            re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
            for label in labels
        ):
            raise ValueError("Некорректное имя домена.") from None
        return domain


def domain_match(host, domains):
    if host in domains:
        return host

    labels = host.split(".")
    for start in range(1, len(labels)):
        wildcard = "*." + ".".join(labels[start:])
        if wildcard in domains:
            return wildcard
    return None


def resolve_addresses(host):
    records = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    addresses = {ipaddress.ip_address(record[4][0]) for record in records}
    return sorted(addresses, key=lambda address: (address.version, int(address)))


def main():
    parser = argparse.ArgumentParser(description="Проверка URL по реестру запрещённых сайтов")
    parser.add_argument("url", nargs="?", help="URL для проверки")
    parser.add_argument(
        "--registry",
        type=Path,
        default=Path(__file__).with_name("register.txt.zip"),
        help="ZIP-архив с файлом register.txt",
    )
    args = parser.parse_args()
    try:
        url = (args.url if args.url is not None else input("Введите URL: ")).strip()
        host = get_host(url)
    except (ValueError, EOFError) as error:
        parser.exit(2, f"Ошибка ввода: {error or 'URL не введён.'}\n")

    try:
        urls, domains, addresses, networks = load_registry(args.registry)
    except (OSError, BadZipFile, KeyError, ValueError) as error:
        parser.exit(2, f"Ошибка чтения реестра: {error}\n")

    print(f"1. URL {url}: {'найден' if url in urls else 'не найден'} в реестре")
    matched_domain = domain_match(host, domains)
    domain_result = f"найден в реестре ({matched_domain})" if matched_domain else "не найден в реестре"
    print(f"2. Домен {host}: {domain_result}")

    try:
        resolved = resolve_addresses(host)
    except OSError:
        print(f"3. IP: не удалось определить адреса для {host}.")
        return 1

    print("3. IP-адреса:")
    for address in resolved:
        found = address in addresses or any(
            address.version == network.version and address in network for network in networks
        )
        print(f"   {address}: {'найден' if found else 'не найден'} в реестре")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
