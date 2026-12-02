import argparse
import hashlib
import io
import ipaddress
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import BadZipFile, ZipFile


ROOT = Path(__file__).resolve().parent
REGISTRAR_EXAMPLES = (
    "cscn-demo-20261202-71q8.com",
    "cscn-demo-20261202-43k9.com",
)
DOMAIN_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


def normalize_domain(host):
    if not host:
        return None

    try:
        domain = host.removesuffix(".").encode("idna").decode("ascii").lower()
        ipaddress.ip_address(domain)
    except UnicodeError:
        return None
    except ValueError:
        if len(domain) <= 253 and all(
            DOMAIN_LABEL.fullmatch(label) for label in domain.split(".")
        ):
            return domain
    return None


def analyze_registry(path):
    counts = Counter()
    https_domains = set()
    demo_matches = set()

    with ZipFile(path) as archive, archive.open("register.txt") as member:
        for line in io.TextIOWrapper(member, encoding="utf-8-sig"):
            if not line.strip():
                continue
            _, fields = line.rstrip("\r\n").split(";", 1)
            url_field, domains, _ = fields.rsplit(";", 2)
            counts["rows"] += 1

            for value in domains.split(","):
                domain = normalize_domain(value.strip().removeprefix("*."))
                if domain in REGISTRAR_EXAMPLES:
                    demo_matches.add(domain)

            for value in url_field.split(","):
                url = value.strip()
                is_https = url.lower().startswith("https://")
                counts["https_urls"] += is_https
                try:
                    host = normalize_domain(urlsplit(url).hostname)
                except ValueError:
                    host = None

                if host in REGISTRAR_EXAMPLES:
                    demo_matches.add(host)

                if is_https:
                    if host:
                        https_domains.add(host)
                    else:
                        counts["https_without_domain"] += 1

    return counts, len(https_domains), demo_matches


def rdap_status(http_status):
    if http_status == 200:
        return "домен зарегистрирован"
    if http_status == 404:
        return "запись отсутствует, доступность уточняется у регистратора"
    return "статус неизвестен"


def main():
    parser = argparse.ArgumentParser(description="Сводка HTTPS-записей реестра")
    parser.add_argument("--registry", type=Path, default=ROOT / "register.txt.zip")
    args = parser.parse_args()
    try:
        counts, unique_count, demo_matches = analyze_registry(args.registry)
        with args.registry.open("rb") as file:
            checksum = hashlib.file_digest(file, "sha256").hexdigest()
    except (OSError, ValueError, BadZipFile, KeyError) as error:
        parser.exit(2, f"Не удалось прочитать реестр: {error}\n")

    print(f"Архив: {args.registry.name}")
    print(f"SHA-256: {checksum}")
    print(f"Строк в реестре: {counts['rows']}")
    print(f"URL с HTTPS: {counts['https_urls']}")
    print(f"URL с HTTPS без корректного доменного имени: {counts['https_without_domain']}")
    print(f"Уникальных доменных имён в HTTPS-записях: {unique_count}")

    print("\nУчебные ответы RDAP (заранее заданные коды):")
    for name, status in (
        ("registered.example", 200),
        ("unlisted.example", 404),
        ("unknown.example", 503),
    ):
        print(f"{name} — HTTP {status}, {rdap_status(status)}")

    print("\nПримеры для интерфейса регистратора:")
    for domain in REGISTRAR_EXAMPLES:
        result = "есть в использованном реестре" if domain in demo_matches else "нет в использованном реестре"
        print(f"{domain} — {result}")


if __name__ == "__main__":
    main()
