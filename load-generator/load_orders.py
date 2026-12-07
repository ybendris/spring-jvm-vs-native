import concurrent.futures
import json
import os
import random
import time
import urllib.error
import urllib.request

JVM_URL = os.getenv("JVM_URL", "http://application-jvm:8080/api/orders")
NATIVE_URL = os.getenv("NATIVE_URL", "http://application-native:8080/api/orders")
DURATION_SECONDS = int(os.getenv("DURATION_SECONDS", "60"))
CONCURRENCY = int(os.getenv("CONCURRENCY", "10"))

CATALOG = [
    ("LAPTOP-PRO-15", 1499.99),
    ("MECHANICAL-KEYB", 129.50),
    ("USB-C-DOCK", 89.90),
    ("ERGONOMIC-MOUSE", 69.00),
    ("MONITOR-27-4K", 399.00),
]


def build_payload(seq: int) -> bytes:
    items = []
    for sku, price in random.sample(CATALOG, k=random.randint(1, 3)):
        items.append(
            {
                "sku": sku,
                "quantity": random.randint(1, 4),
                "unitPrice": price,
            }
        )
    body = {
        "customerEmail": f"client-{seq % 200}@demo.local",
        "items": items,
    }
    return json.dumps(body).encode("utf-8")


def send_order(url: str, seq: int) -> tuple[bool, float]:
    req = urllib.request.Request(
        url,
        data=build_payload(seq),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            resp.read()
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            return (200 <= resp.status < 300), elapsed_ms
    except (urllib.error.URLError, TimeoutError):
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return False, elapsed_ms


def run_target(name: str, url: str, duration_s: int, concurrency: int) -> dict:
    deadline = time.monotonic() + duration_s
    ok = 0
    ko = 0
    total_ms = 0.0

    def worker(worker_id: int) -> tuple[int, int, float]:
        w_ok = 0
        w_ko = 0
        w_ms = 0.0
        local_seq = worker_id * 100000
        while time.monotonic() < deadline:
            local_seq += 1
            success, elapsed = send_order(url, local_seq)
            if success:
                w_ok += 1
            else:
                w_ko += 1
            w_ms += elapsed
        return w_ok, w_ko, w_ms

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [pool.submit(worker, i) for i in range(concurrency)]
        for fut in concurrent.futures.as_completed(futures):
            w_ok, w_ko, w_ms = fut.result()
            ok += w_ok
            ko += w_ko
            total_ms += w_ms

    total = ok + ko
    avg_ms = (total_ms / total) if total else 0.0
    rps = total / duration_s if duration_s > 0 else 0.0
    return {
        "name": name,
        "ok": ok,
        "ko": ko,
        "rps": rps,
        "avg_ms": avg_ms,
    }


def main() -> None:
    print(
        f"Démarrage du scénario e-commerce ({DURATION_SECONDS}s, {CONCURRENCY} threads par cible)..."
    )
    print(f" - JVM   : {JVM_URL}")
    print(f" - Native: {NATIVE_URL}")

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        f_jvm = pool.submit(
            run_target, "application-jvm", JVM_URL, DURATION_SECONDS, CONCURRENCY
        )
        f_native = pool.submit(
            run_target, "application-native", NATIVE_URL, DURATION_SECONDS, CONCURRENCY
        )
        results = [f_jvm.result(), f_native.result()]

    print("\n=== Résumé de la charge ===")
    for res in results:
        print(
            f"{res['name']:20s} | OK={res['ok']:6d} | KO={res['ko']:4d} | "
            f"{res['rps']:7.1f} req/s | latence moy={res['avg_ms']:6.2f} ms"
        )


if __name__ == "__main__":
    main()
