#!/usr/bin/env python3
"""edgeprobe: measure latency, loss and jitter to CDN edge endpoints you own
or are evaluating, and get a clean report. Zero dependencies.

You supply the targets (host[:port] list). edgeprobe opens plain TCP
connections, times them, and reports median/p95 latency, loss % and jitter.
It does not scan address ranges and does not fetch content.
"""
import argparse, csv, io, json, socket, statistics, sys, time


def parse_targets(text):
    targets = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        host, _, port = line.partition(":")
        targets.append((host.strip(), int(port) if port else 443))
    return targets


def summarise(samples_ms, attempts):
    ok = [s for s in samples_ms if s is not None]
    loss = round(100.0 * (attempts - len(ok)) / attempts, 1) if attempts else 100.0
    if not ok:
        return {"attempts": attempts, "ok": 0, "loss_pct": loss,
                "median_ms": None, "p95_ms": None, "jitter_ms": None}
    ok_sorted = sorted(ok)
    p95 = ok_sorted[min(len(ok_sorted) - 1, int(0.95 * len(ok_sorted)))]
    jitter = round(statistics.pstdev(ok), 2) if len(ok) > 1 else 0.0
    return {"attempts": attempts, "ok": len(ok), "loss_pct": loss,
            "median_ms": round(statistics.median(ok), 2),
            "p95_ms": round(p95, 2), "jitter_ms": jitter}


def probe(host, port, count=10, timeout=3.0):
    samples = []
    for _ in range(count):
        t0 = time.perf_counter()
        try:
            with socket.create_connection((host, port), timeout=timeout):
                samples.append((time.perf_counter() - t0) * 1000)
        except OSError:
            samples.append(None)
    return {"host": host, "port": port, **summarise(samples, count)}


def report(rows, fmt="table"):
    if fmt == "json":
        return json.dumps(rows, indent=2)
    if fmt == "csv":
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
        return buf.getvalue()
    lines = [f"{'host':<32} {'port':>5} {'median':>9} {'p95':>9} {'jitter':>8} {'loss':>6}"]
    for r in rows:
        med = f"{r['median_ms']}ms" if r["median_ms"] is not None else "-"
        p95 = f"{r['p95_ms']}ms" if r["p95_ms"] is not None else "-"
        jit = f"{r['jitter_ms']}ms" if r["jitter_ms"] is not None else "-"
        lines.append(f"{r['host']:<32} {r['port']:>5} {med:>9} {p95:>9} {jit:>8} {r['loss_pct']:>5}%")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description="CDN edge latency/loss/jitter measurement")
    p.add_argument("targets", nargs="*", help="host[:port] targets, e.g. cdn.example.com:443")
    p.add_argument("--file", help="file with one host[:port] per line")
    p.add_argument("--count", type=int, default=10, help="connections per target")
    p.add_argument("--format", choices=["table", "csv", "json"], default="table")
    a = p.parse_args(argv)
    text = "\n".join(a.targets)
    if a.file:
        text += "\n" + open(a.file).read()
    targets = parse_targets(text)
    if not targets:
        p.error("give at least one target or --file targets.txt")
    rows = [probe(h, port, a.count) for h, port in targets]
    print(report(rows, a.format))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
