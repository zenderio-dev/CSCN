#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
PS4='$ '
set -x
php insert.php
mysql --defaults-file="$HOME/.config/cscn-mysql-load-test.cnf" --table \
    --execute='SELECT COUNT(*) AS row_count FROM movies;'
