import argparse
import csv
import math
import statistics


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


def load_metrics(csv_file):
    rows = []
    with open(csv_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    total = len(rows)
    oks = [r for r in rows if str(r.get("ok", "")).lower() == "true"]
    success = len(oks)
    fail = total - success
    latencies = [float(r["latency_ms"]) for r in oks if r.get("latency_ms")]

    return {
        "total": total,
        "success": success,
        "fail": fail,
        "success_rate_pct": (success / total * 100.0) if total else 0.0,
        "lat_mean": statistics.mean(latencies) if latencies else 0.0,
        "lat_p50": percentile(latencies, 50),
        "lat_p95": percentile(latencies, 95),
        "lat_max": max(latencies) if latencies else 0.0,
    }


def main():
    parser = argparse.ArgumentParser(description="Compara dois arquivos CSV de benchmark")
    parser.add_argument("--a", required=True, help="CSV do sistema A")
    parser.add_argument("--a-label", default="windows", help="Nome do sistema A")
    parser.add_argument("--b", required=True, help="CSV do sistema B")
    parser.add_argument("--b-label", default="wsl2", help="Nome do sistema B")
    args = parser.parse_args()

    a = load_metrics(args.a)
    b = load_metrics(args.b)

    print("| Metrica | {} | {} |".format(args.a_label, args.b_label))
    print("|---|---:|---:|")
    print("| Total de requisicoes | {} | {} |".format(a["total"], b["total"]))
    print("| Sucesso (%) | {:.2f} | {:.2f} |".format(a["success_rate_pct"], b["success_rate_pct"]))
    print("| Latencia media (ms) | {:.2f} | {:.2f} |".format(a["lat_mean"], b["lat_mean"]))
    print("| Latencia p50 (ms) | {:.2f} | {:.2f} |".format(a["lat_p50"], b["lat_p50"]))
    print("| Latencia p95 (ms) | {:.2f} | {:.2f} |".format(a["lat_p95"], b["lat_p95"]))
    print("| Latencia max (ms) | {:.2f} | {:.2f} |".format(a["lat_max"], b["lat_max"]))

    winner = args.a_label if a["lat_mean"] < b["lat_mean"] else args.b_label
    print("\nSistema com menor latencia media: {}".format(winner))


if __name__ == "__main__":
    main()
