import argparse
import csv
import json
import math
import os
import statistics
import time
import urllib.error
import urllib.request
from datetime import datetime


def percentile(values, p):
    if not values:
        return 0.0
    if p <= 0:
        return float(min(values))
    if p >= 100:
        return float(max(values))

    sorted_values = sorted(values)
    k = (len(sorted_values) - 1) * (p / 100.0)
    floor_idx = math.floor(k)
    ceil_idx = math.ceil(k)

    if floor_idx == ceil_idx:
        return float(sorted_values[int(k)])

    floor_val = sorted_values[floor_idx]
    ceil_val = sorted_values[ceil_idx]
    return float(floor_val + (ceil_val - floor_val) * (k - floor_idx))


def run_benchmark(url, requests_count, timeout):
    rows = []
    latencies = []
    success = 0
    fail = 0

    bench_start = time.perf_counter()
    for i in range(1, requests_count + 1):
        start = time.perf_counter()
        status_code = 0
        request_id = ""
        error_msg = ""

        try:
            with urllib.request.urlopen(url, timeout=timeout) as response:
                status_code = response.getcode()
                body = response.read().decode("utf-8")
                payload = json.loads(body)
                request_id = str(payload.get("request_id", ""))
                ok = status_code == 200 and payload.get("status") == "ok"
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            ok = False
            error_msg = str(exc)

        latency_ms = (time.perf_counter() - start) * 1000.0

        if ok:
            success += 1
            latencies.append(latency_ms)
        else:
            fail += 1

        rows.append(
            {
                "index": i,
                "status_code": status_code,
                "ok": ok,
                "latency_ms": round(latency_ms, 3),
                "request_id": request_id,
                "error": error_msg,
                "timestamp": datetime.now().isoformat(timespec="seconds"),
            }
        )

    total_s = time.perf_counter() - bench_start
    throughput_rps = success / total_s if total_s > 0 else 0.0

    summary = {
        "total_requests": requests_count,
        "success": success,
        "fail": fail,
        "success_rate_pct": (success / requests_count * 100.0) if requests_count else 0.0,
        "total_time_s": total_s,
        "throughput_rps": throughput_rps,
        "latency_min_ms": min(latencies) if latencies else 0.0,
        "latency_mean_ms": statistics.mean(latencies) if latencies else 0.0,
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "latency_max_ms": max(latencies) if latencies else 0.0,
        "latency_stdev_ms": statistics.pstdev(latencies) if len(latencies) > 1 else 0.0,
    }

    return rows, summary


def write_csv(output_file, system_label, rows, summary):
    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)

    fieldnames = [
        "system_label",
        "index",
        "status_code",
        "ok",
        "latency_ms",
        "request_id",
        "error",
        "timestamp",
    ]

    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            row_with_label = {"system_label": system_label, **row}
            writer.writerow(row_with_label)

    summary_file = output_file.replace(".csv", "_summary.json")
    with open(summary_file, "w", encoding="utf-8") as f:
        json.dump({"system_label": system_label, **summary}, f, indent=2)

    return summary_file


def main():
    parser = argparse.ArgumentParser(description="Benchmark simples para endpoint /pedido")
    parser.add_argument("--url", default="http://127.0.0.1:8000/pedido", help="URL alvo")
    parser.add_argument("--requests", type=int, default=30, help="Numero de requisicoes")
    parser.add_argument("--timeout", type=float, default=10.0, help="Timeout por requisicao em segundos")
    parser.add_argument("--system", default="windows", help="Rotulo do sistema (ex.: windows, wsl2)")
    parser.add_argument(
        "--output",
        default="results/windows_run1.csv",
        help="Arquivo CSV de saida",
    )
    args = parser.parse_args()

    rows, summary = run_benchmark(args.url, args.requests, args.timeout)
    summary_file = write_csv(args.output, args.system, rows, summary)

    print("=== BENCHMARK FINALIZADO ===")
    print(f"Sistema: {args.system}")
    print(f"URL: {args.url}")
    print(f"Total: {summary['total_requests']}")
    print(f"Sucesso: {summary['success']} | Falha: {summary['fail']}")
    print(f"Taxa de sucesso: {summary['success_rate_pct']:.2f}%")
    print(f"Tempo total: {summary['total_time_s']:.3f}s")
    print(f"Throughput: {summary['throughput_rps']:.3f} req/s")
    print(f"Latencia media: {summary['latency_mean_ms']:.2f} ms")
    print(f"Latencia p50: {summary['latency_p50_ms']:.2f} ms")
    print(f"Latencia p95: {summary['latency_p95_ms']:.2f} ms")
    print(f"CSV: {args.output}")
    print(f"Resumo: {summary_file}")


if __name__ == "__main__":
    main()
