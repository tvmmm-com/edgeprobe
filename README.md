# edgeprobe

**Measure latency, packet loss and jitter to your CDN edge endpoints — one command, a clean report, zero dependencies.**

![CI](https://github.com/tvmmm-com/edgeprobe/actions/workflows/ci.yml/badge.svg)

```bash
python3 edgeprobe.py cdn.example.com edge-eu.example.com:443
python3 edgeprobe.py --file targets.example.txt --count 20 --format csv
python3 edgeprobe.py cdn.example.com --format json
```

```
host                              port    median       p95   jitter   loss
cdn.example.com                    443    23.4ms    31.2ms    2.1ms   0.0%
```

## What it does

- You supply the endpoints (your own CDN hostnames or edges you are
  evaluating). edgeprobe times plain TCP connection setup to each one.
- Reports median and p95 latency, jitter (standard deviation) and loss %.
- Output as a table, CSV or JSON for dashboards and CI gates.
- Pure Python standard library. It does not scan address ranges and does
  not fetch content — measurement of named endpoints only.

## 中文说明

测你自己的 CDN 边缘节点延迟、丢包和抖动，一条命令出报告（表格/CSV/
JSON）。目标由你自己给（主机名[:端口] 列表），只做 TCP 建连计时，不扫
网段、不抓内容。纯标准库零依赖。

MIT License.
