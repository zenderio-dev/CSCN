MIN_TIME = -10_000
MAX_TIME = 10_000


def main():
    call_count = int(input())
    changes = [0] * (MAX_TIME - MIN_TIME + 1)

    for _ in range(call_count):
        start, end = map(int, input().split())
        changes[start - MIN_TIME] += 1
        changes[end - MIN_TIME] -= 1

    active_calls = 0
    best_count = -1
    best_time = MIN_TIME

    for time, change in enumerate(changes, start=MIN_TIME):
        active_calls += change
        if active_calls > best_count:
            best_count = active_calls
            best_time = time

    print(best_time)


if __name__ == "__main__":
    main()
