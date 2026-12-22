"""Сравнение на локальном API и отдельной тестовой базе с подготовленными продажами."""
import csv
from datetime import datetime, timezone
from statistics import mean
from time import perf_counter, sleep

import httpx


def series(client, mode, size):
    ids, times = [], []
    start = datetime.now(timezone.utc)
    for _ in range(size):
        before = perf_counter()
        response = client.post(f"/kpi/recalculate/{mode}/2026-01")
        times.append((perf_counter() - before) * 1000)
        response.raise_for_status()
        ids.append(response.json()["task_id"])

    prefix = "/tasks/" if mode == "celery" else "/kpi/recalculate/background/"
    deadline = perf_counter() + 120
    finishes = []
    for task_id in ids:
        while perf_counter() < deadline:
            data = client.get(prefix + task_id).raise_for_status().json()
            if data["status"] in ("SUCCESS", "completed"):
                result = data.get("result", data)
                finishes.append(datetime.fromisoformat(result["finished_at"]))
                break
            if data["status"] in ("FAILURE", "failed"):
                raise RuntimeError(data)
            sleep(0.005)
        else:
            raise TimeoutError(task_id)
    return round(mean(times), 4), round((max(finishes) - start).total_seconds() * 1000, 4)


def main():
    modes = ["celery", "background"]
    with httpx.Client(base_url="http://127.0.0.1:17862", trust_env=False) as client:
        for mode in modes:
            series(client, mode, 1)
        with open("measurements.csv", "x", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(["size", "run", "mode", "mean_response_ms", "batch_ms"])
            for size in (1, 10, 50):
                for run in range(1, 11):
                    for mode in modes:
                        writer.writerow([size, run, mode, *series(client, mode, size)])
                        output.flush()
                    modes.reverse()


if __name__ == "__main__":
    main()
