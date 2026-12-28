CREATE DATABASE cscn_call_log CHARACTER SET utf8mb4;
USE cscn_call_log;

CREATE TABLE call_log (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    started_at DATETIME NOT NULL,
    ended_at DATETIME NOT NULL,
    duration_seconds INT UNSIGNED
        GENERATED ALWAYS AS (TIMESTAMPDIFF(SECOND, started_at, ended_at)) STORED NOT NULL,
    caller_number CHAR(4) NOT NULL,
    callee_number CHAR(4) NOT NULL,
    CHECK (ended_at > started_at),
    CHECK (caller_number <> callee_number)
);

-- Первая секунда учебной недели с понедельника по воскресенье.
SET @week_start = CAST('2026-12-07 00:00:00' AS DATETIME);

INSERT INTO call_log (started_at, ended_at, caller_number, callee_number)
WITH RECURSIVE call_numbers AS (
    SELECT 1 AS call_index
    UNION ALL
    SELECT call_index + 1 FROM call_numbers WHERE call_index < 1000
),
samples AS (
    -- Фиксированные начальные значения RAND позволяют повторить выборку.
    SELECT
        RAND(42) AS day_sample,
        RAND(113) AS period_sample,
        RAND(509) AS time_sample,
        RAND(871) AS length_group,
        RAND(924) AS length_sample,
        RAND(368) AS caller_sample,
        RAND(777) AS callee_sample
    FROM call_numbers
    LIMIT 1000
),
call_parameters AS (
    SELECT
        -- В будни звонков больше. Основное время звонков с 09:00 до 17:59.
        CASE WHEN day_sample < 0.88 THEN FLOOR(day_sample * 5 / 0.88)
             ELSE 5 + FLOOR((day_sample - 0.88) * 2 / 0.12)
        END AS day_offset,
        CASE WHEN period_sample < 0.85 THEN 9 * 3600 + FLOOR(time_sample * 9 * 3600)
             ELSE 18 * 3600 + FLOOR(time_sample * 5 * 3600)
        END AS second_of_day,
        -- Большинство звонков короткие. Есть и разговоры до получаса.
        CASE WHEN length_group < 0.70 THEN 15 + FLOOR(length_sample * 166)
             WHEN length_group < 0.95 THEN 181 + FLOOR(length_sample * 420)
             ELSE 601 + FLOOR(length_sample * 1200)
        END AS seconds,
        FLOOR(caller_sample * 40) AS caller_index,
        1 + FLOOR(callee_sample * 39) AS callee_offset
    FROM samples
),
calls AS (
    SELECT
        TIMESTAMPADD(SECOND, second_of_day, TIMESTAMPADD(DAY, day_offset, @week_start)) AS started_at,
        seconds,
        1000 + caller_index AS caller_number,
        1000 + MOD(caller_index + callee_offset, 40) AS callee_number
    FROM call_parameters
)
SELECT started_at, TIMESTAMPADD(SECOND, seconds, started_at), caller_number, callee_number
FROM calls;
