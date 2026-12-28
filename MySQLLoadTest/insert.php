<?php

declare(strict_types=1);

$configPath = getenv('HOME') . '/.config/cscn-mysql-load-test.cnf';
if (!is_readable($configPath)) {
    fwrite(STDERR, "MySQL client config not found: $configPath\n");
    exit(1);
}

$config = parse_ini_file($configPath, true, INI_SCANNER_RAW);
$client = $config['client'] ?? [];
if (!isset($client['socket'], $client['database'], $client['user'], $client['password'])) {
    fwrite(STDERR, "The MySQL client config is incomplete.\n");
    exit(1);
}

$db = new PDO(
    "mysql:unix_socket={$client['socket']};dbname={$client['database']};charset=utf8mb4",
    $client['user'],
    $client['password'],
    [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_EMULATE_PREPARES => false]
);

$prefixes = ['Northern', 'Hidden', 'Quiet', 'Golden', 'Distant', 'Last', 'Midnight', 'Broken'];
$nouns = ['Signal', 'Harbor', 'Road', 'Horizon', 'Echo', 'Voyage', 'Season', 'Bridge'];
$genres = ['Drama', 'Comedy', 'Thriller', 'Adventure', 'Documentary'];
$rowCount = 10000;
$movies = [];

for ($index = 1; $index <= $rowCount; $index++) {
    $movies[] = [
        sprintf('%s %s %05d', $prefixes[array_rand($prefixes)], $nouns[array_rand($nouns)], $index),
        random_int(1980, 2025),
        $genres[array_rand($genres)],
        random_int(75, 170),
    ];
}

$insert = $db->prepare('INSERT INTO movies (title, release_year, genre, duration_minutes) VALUES (?, ?, ?, ?)');
$startedAt = hrtime(true);
$db->beginTransaction();
try {
    foreach ($movies as $movie) {
        $insert->execute($movie);
    }
    $db->commit();
} catch (Throwable $error) {
    if ($db->inTransaction()) {
        $db->rollBack();
    }
    throw $error;
}

$elapsedSeconds = (hrtime(true) - $startedAt) / 1_000_000_000;
printf("Rows inserted: %d\n", $rowCount);
printf("Insertion and commit time: %.3f s\n", $elapsedSeconds);
