---
tags: observability, prometheus, metrics, certification, exam-revision
date: "2026-12-26"
author: Carlos Neto
title: "PCA Exam Revision: Prometheus Certified Associate"
card: "All PCA domains, including the PromQL you can't bluff your way through."
description: "My revision notes for the Prometheus Certified Associate (PCA) exam, one section per domain, from the pull model and PromQL to exporters and Alertmanager, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Prometheus Certified Associate (PCA) exam, one section per domain, from the pull model and PromQL to exporters and Alertmanager, with exam cues for each domain."
og:title: "PCA Exam Revision: Prometheus Certified Associate"
og:description: "My revision notes for the Prometheus Certified Associate (PCA) exam, one section per domain, from the pull model and PromQL to exporters and Alertmanager, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/26*

---

# PCA Exam Revision: Prometheus Certified Associate

This blog post covers my revision for the Prometheus Certified Associate (PCA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(pca-observability)=
## Observability Concepts (18%)

> *Metrics Tell You Something Is Wrong, Logs and Traces Tell You Where*

Observability is being able to understand a system's internal state from the data it emits. Its three signals are **metrics**, numbers aggregated over time, **logs**, records of individual events, and **traces**, the path of one request across services. A metric shows that errors went up, a log has the error message, and a trace points to the service that failed. Prometheus covers metrics, the cheapest signal to store and the one alerts are usually built on.

An application usually exposes its metrics on the HTTP endpoint `/metrics`, and the Prometheus server pulls them periodically. This action is called a _scrape_. A [service-level batch job](https://prometheus.io/docs/practices/pushing/), one not tied to any single machine, can end before a scrape, so it pushes its metrics to a long-lived intermediary, the [Pushgateway](#pca-instrumentation), which exposes `/metrics` for the Prometheus server to scrape.

An [SLI](https://sre.google/sre-book/service-level-objectives/) is a measurement of service quality, such as the share of successful requests or the share answered in under 300 ms. An SLO is the internal target for it, such as 95% over 30 days. An SLA is the contract with customers, with a penalty if missed, and is usually looser, such as 90% over 30 days. The gap between 100% and the SLO is the error budget, the margin the team has for failures.

Prometheus isn't good for exact counting, such as billing. It reads each value only at scrape time, so a crash loses whatever was counted since the last scrape, as the counters in [Instrumentation and Exporters](#pca-instrumentation) show. When you need 100% accuracy, the [documentation](https://prometheus.io/docs/introduction/overview/#when-does-it-not-fit) says to use another system.

Logs and traces stay with other tools, such as Loki, OpenSearch, and Jaeger, and [OpenTelemetry](/blog/2026/2026-12-19-otca-revision.md) standardizes how all three signals are produced.

**Draw It For Me**

```{animation} /_static/2026/2026-12-26/pca-revision-observability/
Animated diagram that goes through the three observability signals, how metrics are collected, and how service level targets are set. A metric shows errors went up, a log has the message, and a trace points to the failed service. The Prometheus server pulls metrics from the application over HTTP. This is called a scrape. A target that stops answering shows up as up == 0. A backup job pushes to the Pushgateway, and the value stays there after the job ends. The value stays until someone deletes it, with an HTTP DELETE or in the web UI. The SLI is measured, the SLO is the internal target, and the SLA is the contract with a penalty. The error budget is the gap between 100% and the SLO. A restart loses what was counted since the last scrape, so Prometheus isn't for billing. Logs and traces stay with other tools, and OpenTelemetry standardizes all three signals.
```

**Key Takeaways**

- Metrics, logs, and traces are the three signals, and Prometheus covers metrics.
- Prometheus pulls, so a target that stops answering shows up as `up == 0`.
- Service-level batch jobs push to the Pushgateway, which keeps a value until it's deleted, or lost in a restart without persistence.
- An SLI is measured, an SLO is the internal target, and an SLA is the contract, usually looser than the SLO.
- Prometheus isn't for exact per-event data such as billing.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Prometheus model | Pull over HTTP, so the server controls the load |
| Target health | The `up` metric, 1 or 0 |
| Service-level batch jobs | Push to the Pushgateway |
| Machine-level batch jobs | node_exporter textfile collector, not the Pushgateway |
| Pushgateway values | Kept until deleted. A restart without `--persistence.file` loses them |
| SLI, SLO, SLA | The measurement, the internal target, the contract with a penalty |
| Error budget | 100% minus the SLO |
| "Prometheus is good for billing" | False. The data isn't complete enough for 100% accuracy |
| Logs and traces in Prometheus | Not supported. Only metrics |
:::

**My Doubts**

> **How does a pushed metric get deleted from the Pushgateway?**
> *Someone has to delete it, since it has no TTL. Send an HTTP `DELETE` to the URL the job pushed to, such as `/metrics/job/backup`, or click Delete Group in its web UI.*

(pca-fundamentals)=
## Prometheus Fundamentals (20%)

> *The Server Scrapes, Stores, and Evaluates Rules on a Fixed Interval*

**Prometheus** is a monitoring system and time series database that scrapes metrics over HTTP, stores them locally, queries them with [PromQL](#pca-promql), and evaluates [alerting rules](#pca-alerting). The server has a retrieval component that scrapes, a TSDB that stores, and an HTTP server on port 9090 for the UI and API. Each server is standalone, so it keeps working when other systems fail. Alerts go to the separate [Alertmanager](#pca-alerting).

A [metric](https://prometheus.io/docs/concepts/data_model/) has a name and a set of labels. The name is itself a label, the reserved `__name__`, so `http_requests_total{status="200"} 42` is the same as `{__name__="http_requests_total", status="200"} 42`.

Each combination of label values is its own series, so `status="200"` and `status="500"` are stored apart. [Cardinality](https://prometheus.io/docs/practices/instrumentation/) is the number of series a metric creates. Five methods and ten status codes make at most 50 series, while a label with user IDs grows without limit. High cardinality uses a lot of memory and is usually a code smell, so keep values like user IDs in logs.

A sample is a float64 with a millisecond timestamp. Each scrape also adds a `job` label, from the configuration, and an `instance` label, by default the target's `host:port`.

Let's see a configuration in practice.

```{code-block} yaml
:caption: [/etc/prometheus/prometheus.yml](https://github.com/prometheus/prometheus/blob/main/documentation/examples/prometheus.yml)

global:
  scrape_interval: 15s                 # 1m by default
  evaluation_interval: 15s             # how often rules run, 1m by default
  scrape_timeout: 10s                  # the default

rule_files:
  - rules/*.yml                        # relative to this file's folder

alerting:
  alertmanagers:
    - static_configs:
        - targets: ["alertmanager:9093"]

scrape_configs:
  - job_name: node                     # becomes the job label
    metrics_path: /metrics             # the default
    static_configs:
      - targets: ["node1:9100", "node2:9100"]   # each becomes an instance label
  - job_name: kubernetes-pods
    kubernetes_sd_configs:
      - role: pod                      # also node, service, endpoints, endpointslice, ingress
    relabel_configs:                   # before the scrape, on targets
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep                   # only the annotated pods
        regex: "true"
      - source_labels: [__meta_kubernetes_namespace]
        target_label: namespace        # copy it to a normal label
    metric_relabel_configs:            # after the scrape, on samples
      - source_labels: [__name__]
        regex: go_gc_.*
        action: drop                   # drop these metrics
      - source_labels: [__name__]
        regex: requests_total          # rename a metric
        target_label: __name__
        replacement: http_requests_total

remote_write:
  - url: http://mimir:9009/api/v1/push # long-term storage elsewhere
```

A job gets its targets in two main ways. With [`static_configs`](https://prometheus.io/docs/prometheus/latest/configuration/configuration/#static_config), you write each address yourself, as the `node` job does. With service discovery, Prometheus asks a platform such as Kubernetes, AWS EC2, Consul, or DNS for the targets and keeps the list up to date. The `kubernetes-pods` job uses the Kubernetes one, [`kubernetes_sd_configs`](https://prometheus.io/docs/prometheus/latest/configuration/configuration/#kubernetes_sd_config) ([official example](https://github.com/prometheus/prometheus/blob/main/documentation/examples/prometheus-kubernetes.yml)).

With the targets found, two blocks customize what Prometheus keeps. [`relabel_configs`](https://prometheus.io/docs/prometheus/latest/configuration/configuration/#relabel_config) changes the target's metadata before the scrape, when Prometheus only has what service discovery reported. Each discovery adds its own `__meta_` labels, such as [`__meta_kubernetes_namespace` or `__meta_kubernetes_pod_name`](https://prometheus.io/docs/prometheus/latest/configuration/configuration/#pod) from `kubernetes_sd_configs`, while `static_configs` adds none of them.

[`metric_relabel_configs`](https://prometheus.io/docs/prometheus/latest/configuration/configuration/#metric_relabel_configs) runs after the scrape, on the metrics the target returned, before they're stored. It's one of the ways to drop metrics and save storage, as with the `go_gc_` ones, and it can rename one by writing to `__name__`, here `requests_total` to `http_requests_total`.

Except for `__name__`, labels starting with `__` are temporary. Prometheus drops them after `relabel_configs`, so they never reach the TSDB. To store one with the metrics, copy it to a normal label, as the example does with `__meta_kubernetes_namespace`.

The local [TSDB](https://prometheus.io/docs/prometheus/latest/storage/) keeps 15 days by default, writes a WAL, and groups samples into two-hour blocks that are later compacted into larger ones. It lives on one node and isn't clustered. Two common ways to go beyond that node are [federation](https://prometheus.io/docs/prometheus/latest/federation/) and [`remote_write`](https://prometheus.io/docs/prometheus/latest/configuration/configuration/#remote_write). In federation, one server scrapes selected series from the `/federate` endpoint of another. With `remote_write`, a server pushes its samples to an external system over HTTP.

Complementary tools add long-term storage and centralized queries across multiple Prometheus instances, including in multi-tenant environments, and `remote_write` is one way to feed them. [Thanos](https://thanos.io/tip/thanos/getting-started.md/) and [Mimir](https://grafana.com/docs/mimir/latest/) are the main ones, and other tools take similar approaches.

Both accept `remote_write`, Thanos through its Receive component, but they aren't the same. Mimir needs your data sent to it, while Thanos can also read it from your servers. Say you run three servers. With Mimir, all three push every sample to its cluster, and you query only Mimir. With the Thanos sidecar, each server keeps its recent data, history can go to object storage, and Thanos asks all three when you query.

**Draw It For Me**

```{animation} /_static/2026/2026-12-26/pca-revision-fundamentals/
Animated diagram of the Prometheus server, its data model, its configuration file, and its storage. Prometheus scrapes, stores, answers queries, and evaluates rules. Alerts go to Alertmanager. A metric has a name and labels, and the name is itself a label called __name__. Each combination of label values is a series, and cardinality is how many a metric creates. A sample is a float64 with a millisecond timestamp, and every scrape adds job and instance. By default, scrapes and rule evaluations run every 1m, and a scrape times out after 10s. static_configs lists addresses by hand, and service discovery asks a platform for them. relabel_configs keeps only the annotated pods and copies a __meta_ label to namespace. metric_relabel_configs drops the go_gc_ metrics and renames requests_total. The TSDB writes a WAL, builds two-hour blocks, compacts them, and keeps 15 days. Federation scrapes selected series from another server, and remote_write pushes samples out. With Mimir, the three servers push every sample to its cluster, and you query only Mimir. With the Thanos sidecar, each server keeps its recent data, and Thanos asks all three.
```

**Key Takeaways**

- A metric has a name and a set of labels, and the name is the `__name__` label.
- Each combination of label values is its own series. High cardinality uses a lot of memory and is usually a code smell.
- Targets come from `static_configs` or from service discovery.
- Every scrape adds `job` and `instance` labels.
- `relabel_configs` changes target metadata before the scrape, and `metric_relabel_configs` changes scraped metrics after it.
- Labels starting with `__`, except `__name__`, are temporary, so copy the ones you want to store.
- Local storage keeps 15 days on a single node. Federation pulls selected series from other servers, and `remote_write` pushes samples out.
- Thanos and Mimir add long-term storage and global queries. Mimir needs the data sent to it, while a Thanos sidecar reads it from your servers.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Default `scrape_interval` | 1m |
| Default `evaluation_interval` | 1m |
| Default `scrape_timeout` | 10s |
| Default `metrics_path` | `/metrics` |
| Ways to find targets | `static_configs` or service discovery |
| Labels added on scrape | `job` and `instance` |
| Metric name as a label | `__name__` |
| High cardinality | Labels with unbounded values, such as user IDs |
| Recommended cardinality | Below 10 per metric, with only a handful of metrics above that |
| Relabel targets | `relabel_configs`, before the scrape |
| Drop metrics after scrape | `metric_relabel_configs` |
| Rename a metric | Write the new name to `__name__` |
| Relabel actions | `replace` (default), `keep`, `drop`, `keepequal`, `dropequal`, `labelmap`, `labeldrop`, `labelkeep`, `hashmod`, `lowercase`, `uppercase` |
| Default retention | 15 days, `--storage.tsdb.retention.time` |
| TSDB block size | Two hours, compacted later |
| Long-term storage and global queries | Thanos or Mimir |
| Thanos components that ingest | Sidecar (uploads blocks) or Receive (`remote_write`) |
| Aggregate many Prometheus servers | Federation, from `/federate` |
| Scraped labels win over target labels | `honor_labels: true` |
| Reload configuration | `SIGHUP` or `POST /-/reload` with `--web.enable-lifecycle` |
| Validate configuration | `promtool check config prometheus.yml` |
:::

**My Doubts**

> **Does `action: keep` stop a `__meta_` label from being removed?**
> *No, `keep` decides whether the target stays, and the label is removed after relabeling either way. To save its value, copy it to a normal label with `replace`.*

> **What's the difference between `relabel_configs` and `metric_relabel_configs`?**
> *`relabel_configs` runs before the scrape and picks the targets. `metric_relabel_configs` runs after it and picks which samples get stored.*

> **Are there other ways to set targets besides `static_configs` and service discovery?**
> *No, the docs list only those two. For a source with no built-in support, `file_sd_configs` or `http_sd_configs` feed your own list to service discovery.*

> **If Thanos and Mimir both use `remote_write`, are they the same thing?**
> *No. Mimir needs your data sent to it, while Thanos can also read it from your Prometheus servers through a sidecar, without `remote_write`.*

(pca-instrumentation)=
## Instrumentation and Exporters (16%)

> *Client Libraries Instrument Your Code, and Exporters Translate Everyone Else's*

Instrumentation is adding metrics to an application so Prometheus can scrape them. [Client libraries](https://prometheus.io/docs/instrumenting/clientlibs/) for Go, Java, Python, and others create metrics in your code and expose them on `/metrics`. For software you can't change, such as Linux or MySQL, an **exporter** runs next to it, reads its state, and exposes it in the Prometheus format.

The [node_exporter](https://github.com/prometheus/node_exporter) (9100) exposes host metrics such as CPU, memory, and disk. The [blackbox_exporter](https://github.com/prometheus/blackbox_exporter) (9115) is a separate service, not part of Prometheus, that probes endpoints over HTTP, TCP, ICMP, DNS, or gRPC whenever Prometheus scrapes its [`/probe`](https://prometheus.io/docs/guides/multi-target-exporter/) endpoint. The [Pushgateway](https://github.com/prometheus/pushgateway) (9091) receives metrics pushed by service-level batch jobs.

[Naming](https://prometheus.io/docs/practices/naming/) uses snake_case, base units, and the `_total` suffix for counters, so a latency metric is `http_request_duration_seconds` even when requests take milliseconds.

There are four [metric types](https://prometheus.io/docs/concepts/metric_types/). A [counter](https://prometheus.io/docs/concepts/metric_types/#counter) is a total that only goes up, such as requests served, while a [gauge](https://prometheus.io/docs/concepts/metric_types/#gauge) goes up and down, such as memory in use. [Histograms](https://prometheus.io/docs/concepts/metric_types/#histogram) count observations such as latencies or sizes into buckets, and [summaries](https://prometheus.io/docs/concepts/metric_types/#summary) can calculate quantiles of those observations in the client. Let's see each one in detail, starting with the counter, the main type for understanding Prometheus and how it collects data.

---

**[» Counter](https://prometheus.io/docs/concepts/metric_types/#counter)**: its value only goes up. It can still reset to zero when the application restarts, which is called a **counter reset**. Keeping the count across restarts isn't the application's responsibility. Prometheus has functions that understand these resets.

Those functions are `rate()`, `irate()`, and `increase()`, and [PromQL](#pca-promql) shows how they differ. Each one compares a sample with the one before it. When the value drops, it takes that as a reset and counts the new value as growth, because the counter started again from zero. Let's see `rate()` and `irate()` through a restart.

```{animation} /_static/2026/2026-12-26/pca-revision-rate-irate/
A chart of a counter scraped every 15 seconds next to a chart of per-second results. Prometheus scrapes this counter every 15 s, and the app restarts before the 11th scrape. rate() divides the growth of the four samples in the window by the 45 s between them. In the next window the counter jumps at the end, and rate() averages it over the window. 15 is lower than 430, so Prometheus reads a reset and counts the 15 as growth. The last window starts with a big jump, and it raises the whole average. irate() reads only the last two samples of each window. irate() shows the late spike of the 2nd minute and misses the early jump of the 4th.
```

The reset logic has blind spots. Requests counted between the last scrape and the restart are lost, and if the counter passes its old value before the next scrape, Prometheus sees no drop. [`resets()`](https://prometheus.io/docs/prometheus/latest/querying/functions/#resets) counts the resets.

In Python, the official [prometheus_client](https://github.com/prometheus/client_python) keeps the counter in the application's memory and serves it on `/metrics`.

```{code-block} python
:caption: [app.py](https://github.com/prometheus/client_python/blob/master/docs/content/instrumenting/counter.md)

import time

from prometheus_client import Counter, start_http_server

REQUESTS = Counter(
    "http_requests",                     # exposed as http_requests_total
    "HTTP requests",
    ["status"],                          # one series per status
)

start_http_server(8000)                  # serves /metrics on port 8000
while True:                              # stands in for incoming requests
    REQUESTS.labels(status="200").inc()  # no dec() here, it only goes up
    time.sleep(1)
```

---

**[» Gauge](https://prometheus.io/docs/concepts/metric_types/#gauge)**: its current value, such as a temperature or the number of requests in progress, means something on its own, so you graph it or alert on it directly. For change over time, use [`delta()`](https://prometheus.io/docs/prometheus/latest/querying/functions/#delta) or [`deriv()`](https://prometheus.io/docs/prometheus/latest/querying/functions/#deriv), since `rate()` is only for counters.

Let's see a gauge in practice.

```{code-block} python
:caption: [app.py](https://github.com/prometheus/client_python/blob/master/docs/content/instrumenting/gauge.md)

from prometheus_client import Gauge

IN_PROGRESS = Gauge("http_requests_in_progress", "Requests being handled")

IN_PROGRESS.inc()                        # a request arrives
IN_PROGRESS.dec()                        # it finishes
IN_PROGRESS.set(3)                       # or write the current value
```

---

**[» Histogram](https://prometheus.io/docs/concepts/metric_types/#histogram)**: it puts each observation, such as a request's duration, into buckets like `le="0.5"`, and keeps the `_sum` and `_count` of all of them. The buckets and `_count` are counters, so `rate()` works on them and [`histogram_quantile()`](https://prometheus.io/docs/prometheus/latest/querying/functions/#histogram_quantile) can estimate percentiles.

Histograms are important for [SLIs, SLOs, and SLAs](#pca-observability), since a bucket at the target, such as `le="0.3"`, gives an accurate share of requests answered within 300 ms.

Let's see how the application records a histogram.

```{code-block} python
:caption: [app.py](https://github.com/prometheus/client_python/blob/master/docs/content/instrumenting/histogram.md)

from prometheus_client import Histogram

LATENCY = Histogram(
    "http_request_duration_seconds",
    "Duration of HTTP requests.",
    buckets=[0.1, 0.3, 0.5],             # optional, defaults go from 5 ms to 10 s
)

LATENCY.observe(0.25)                    # one request that took 250 ms


@LATENCY.time()                          # or let the client time every call
def handle_request():
    ...
```

After that single `observe(0.25)`, `/metrics` shows these series.

```prometheus
# HELP http_request_duration_seconds Duration of HTTP requests.
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{le="0.1"} 0.0      # 0.25 is above 0.1
http_request_duration_seconds_bucket{le="0.3"} 1.0      # counted here
http_request_duration_seconds_bucket{le="0.5"} 1.0      # and in every bigger bucket
http_request_duration_seconds_bucket{le="+Inf"} 1.0     # added for you, equals _count
http_request_duration_seconds_count 1.0                 # total observations
http_request_duration_seconds_sum 0.25                  # total seconds observed
# a _created timestamp series is left out here
```

These [classic histogram](https://prometheus.io/docs/concepts/metric_types/#histogram) buckets are cumulative, unlike OTLP buckets, which count each bucket on its own, as in my [OTCA revision](/blog/2026/2026-12-19-otca-revision.md).

---

**[» Summary](https://prometheus.io/docs/concepts/metric_types/#summary)**: as with a histogram, your code only calls `observe()`, and the library exports `_sum` and `_count` for you. Some libraries, such as [Go's](https://pkg.go.dev/github.com/prometheus/client_golang/prometheus#Summary), also compute the quantiles you ask for over a sliding time window and export each one as a `{quantile="0.95"}` series.

A summary fits when you need an average, or an accurate quantile of a single instance, without choosing buckets. Its quantiles can't be combined across instances, so [a histogram is the usual choice](https://prometheus.io/docs/practices/histograms/).

The Python client [computes no quantiles](https://prometheus.github.io/client_python/instrumenting/summary/), so its summary is only a count and a sum.

```{code-block} python
:caption: [app.py](https://github.com/prometheus/client_python/blob/master/docs/content/instrumenting/summary.md)

from prometheus_client import Summary

RPC = Summary("rpc_duration_seconds", "Duration of RPC calls.")

RPC.observe(0.25)                        # one call that took 250 ms
```

After that one call, `/metrics` shows these series.

```prometheus
# HELP rpc_duration_seconds Duration of RPC calls.
# TYPE rpc_duration_seconds summary
rpc_duration_seconds_count 1.0     # total observations
rpc_duration_seconds_sum 0.25      # total seconds observed
# average = rate(rpc_duration_seconds_sum[5m]) / rate(rpc_duration_seconds_count[5m])
# a _created timestamp series is left out here
```

**Draw It For Me**

```{animation} /_static/2026/2026-12-26/pca-revision-instrumentation/
Animated diagram of how applications and exporters expose metrics, followed by the four metric types. A client library instruments your code, and an exporter translates software you can't change. node_exporter is on 9100, blackbox_exporter on 9115, and the Pushgateway on 9091. Names use snake_case and base units, and counters end in _total. The four metric types are counter, gauge, histogram, and summary. A counter only goes up, and a drop between samples is read as a reset. A gauge goes up and down with inc, dec, and set. One observe(0.25) updates _sum, _count, and every bucket at or above the value. A bucket at the target, such as le="0.3", tells how many requests were within 300 ms. A summary exports _sum and _count, and quantiles only if the client computes them. Histogram buckets add up across instances, while summary quantiles can't be combined.
```

**Key Takeaways**

- Client libraries instrument your code, and exporters expose metrics for software you can't change.
- Names use snake_case and base units, and counters end in `_total`.
- The counter, the main type, only goes up until a restart. `rate()`, `irate()`, and `increase()` handle that reset, so the application doesn't keep the count.
- Over a `[1m]` window, `rate()` averages the growth across all the samples, while `irate()` reads only the last two.
- A gauge goes up and down, so its current value can be graphed or alerted on directly.
- One histogram `observe()` updates `_sum`, `_count`, and every bucket at or above the value, so buckets are cumulative and `+Inf` equals `_count`.
- A bucket at the target value makes a histogram useful for SLIs, SLOs, and SLAs.
- A summary fits averages or the quantiles of one instance, and aggregating quantiles needs a histogram. The Python client's summary has no quantiles.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Metric types | Counter, gauge, histogram, summary |
| Counter reset | Any drop between samples. `rate`, `irate`, and `increase` handle it |
| Count the resets | `resets()` |
| Value that goes down | Gauge |
| Histogram series | `_bucket{le}`, `_sum`, `_count` |
| One `observe()` on a histogram | `_sum`, `_count`, and every bucket with `le` at or above the value |
| Summary series | `_sum`, `_count`, and `{quantile}` if the client computes it (Python's doesn't) |
| Summary use case | An average, or an accurate quantile of one instance, without buckets |
| Average from a histogram or summary | `rate(x_sum[5m]) / rate(x_count[5m])` |
| `le="+Inf"` bucket | Equals `_count` |
| Bucket counts | Cumulative |
| Quantiles calculated in the client | Summary |
| Aggregate quantiles across instances | Histogram, not summary |
| Latency SLO | Histogram with a bucket at the target, such as `le="0.3"` |
| Counter suffix | `_total` |
| Units | Base units, `_seconds` and `_bytes` |
| Expose metrics from Python | `prometheus_client` and `start_http_server()` |
| Host metrics | node_exporter, 9100 |
| Probe an endpoint | blackbox_exporter, 9115, scraped on `/probe` |
| Exposition metadata lines | `# HELP` and `# TYPE` |
:::

**My Doubts**

> **Is it my application's job to keep a counter's value across restarts?**
> *No, the client library keeps it in memory, so a restart sets it to zero. `rate()`, `irate()`, and `increase()` handle that when you query.*

> **Do I compute the percentiles and export one metric for each?**
> *No, with a summary the library computes the quantiles you list, although Python's doesn't. With a histogram, `histogram_quantile()` computes them when you query.*

> **What is a summary for?**
> *An average, or an accurate quantile of one instance, without choosing buckets. To aggregate quantiles across instances, use a histogram.*

> **Do I export `_sum` and `_count` myself?**
> *No, you create one `Summary` and call `observe()`, and the library exports both.*

> **Is the Blackbox Exporter part of Prometheus?**
> *No, it's a separate service on port 9115. Prometheus scrapes its `/probe` endpoint and passes the target to check as a parameter.*

(pca-promql)=
## PromQL (28%)

> *rate Turns Counters into Speeds, and sum Drops the Metric Name*

[PromQL](https://prometheus.io/docs/prometheus/latest/querying/basics/) is Prometheus's query language, used in the UI, in Grafana, and in [alerting](#pca-alerting) and recording rules. It works with four types. An **instant vector** has one sample per series at a moment, a **range vector** has a window of samples per series, a **scalar** is a single number without labels, and a **string** is currently unused. A graph accepts only instant vectors and scalars.

Selectors pick series by name and labels, with `=`, `!=`, `=~` (regex), and `!~`. `offset 1h` after a selector reads its data from one hour earlier. A range in brackets after a selector, such as `[1m]`, returns every sample of the last minute, a range vector. A graph needs one value per series at each point, so a function has to turn that list into one number. Let's see them with a counter scraped every 15s.

```promql
# exact match, only the series of the api job
http_requests_total{job="api"}

# every status except 200
http_requests_total{status!="200"}

# regex match on the whole value, only GET or POST
http_requests_total{method=~"GET|POST"}

# regex exclusion, every status that isn't 2xx
http_requests_total{status!~"2.."}

# four samples per series (100, 130, 160, 190), so the Graph tab returns an error
http_requests_total[1m]

# one value per series, 2 requests per second, so it can be graphed
rate(http_requests_total[1m])
```

The [`@` modifier](https://prometheus.io/docs/prometheus/latest/querying/basics/#-modifier) reads the value at an exact moment, written as a Unix timestamp in seconds. It goes right after the selector, so `sum(x @ t)` works and `sum(x) @ t` fails.

```promql
# the sample closest to 1609746000 (2021-01-04 07:40:00 UTC) in the 5 minutes
# up to it, the default lookback. 07:39:45 counts, 07:40:15 doesn't
http_requests_total @ 1609746000

# the 5-minute rate at that same moment
rate(http_requests_total[5m] @ 1609746000)

# five minutes before that moment
http_requests_total @ 1609746000 offset 5m

# the value at the end of the graph's time range, the same on every step
http_requests_total @ end()
```

Always apply `rate()` first and aggregate after. If you sum raw counters first, for example in a recording rule, one restart makes the total drop, Prometheus reads that as a reset of the whole sum, and the rate spikes.

`irate()` looks at only two samples, so it reacts fast but misses a spike that happens before them. Its range just limits how far back it searches for the two. Keep it out of alerts, since a brief dip can restart the [`for`](#pca-alerting) timer.

`increase()` is `rate()` multiplied by the seconds in the range, meant for people to read, so store `rate()` in recording rules. `rate()` and `increase()` also extrapolate to the window edges, so `increase()` can return a decimal for whole requests.

| Function | Returns | When to use it |
| --- | --- | --- |
| [`rate()`](https://prometheus.io/docs/prometheus/latest/querying/functions/#rate) | Per-second average over the range | Alerts, recording rules, slow counters |
| [`irate()`](https://prometheus.io/docs/prometheus/latest/querying/functions/#irate) | Per-second rate from the last two samples | Graphs of fast, volatile counters |
| [`increase()`](https://prometheus.io/docs/prometheus/latest/querying/functions/#increase) | Total growth over the range | "How many errors in the last hour?" |
| [`delta()`](https://prometheus.io/docs/prometheus/latest/querying/functions/#delta) | Change of a gauge over the range | "How much did the temperature change in 2h?" |

Let's see the queries the exam asks about in practice.

```promql
# instant vector with a regex matcher, every 5xx series of the api job
http_requests_total{job="api", status=~"5.."}

# per-second rate of each series, counters only
rate(http_requests_total[5m])

# one result per status, every other label is gone
sum by (status) (rate(http_requests_total[5m]))

# drops instance and keeps the rest
sum without (instance) (rate(http_requests_total[5m]))

# error ratio, 5xx over all requests
sum(rate(http_requests_total{status=~"5.."}[5m]))
  / sum(rate(http_requests_total[5m]))

# p95 latency from a histogram, le must survive the sum
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))

# many-to-one match, copies the version label from build_info
rate(errors_total[5m]) / on(instance) group_left(version) build_info

# filesystems predicted to be full within four hours
predict_linear(node_filesystem_free_bytes[6h], 4 * 3600) < 0

# returns 1 when no series matches
absent(up{job="api"})
```

Binary operators between two vectors match series with identical labels. `on()` and `ignoring()` choose the labels to match, and `group_left` or `group_right` allow many-to-one matches, pointing to the side with more series. Comparisons such as `> 0.05` filter the result, and adding `bool` makes them return 0 or 1 instead. Aggregations include `sum`, `avg`, `min`, `max`, `count`, `topk`, `bottomk`, and `quantile`.

**Once you aggregate a metric, it becomes a value and stops being a metric.** The result is an [instant vector](https://prometheus.io/docs/prometheus/latest/querying/operators/#aggregation-operators) without the metric name and with only the labels you kept. `rate()` and arithmetic drop the name too. The exceptions are `topk` and `bottomk`, which return the original series, and plain comparisons, which also keep the name.

```prometheus
# a metric, with a name
http_requests_total{status="200"} 940
http_requests_total{status="500"} 12

# sum by (status) (http_requests_total), an instant vector without a name
{status="200"} 940
{status="500"} 12

# sum(http_requests_total), still an instant vector, with no labels left
{} 952

# scalar(sum(http_requests_total)), only now a scalar
952
```

Only [`scalar()`](https://prometheus.io/docs/prometheus/latest/querying/functions/#scalar) turns a one-element vector into a scalar. Without a name you can't select that result later, and a range such as `[1h]` only works after a selector, which is where subqueries and recording rules come in.

A [subquery](https://prometheus.io/docs/prometheus/latest/querying/basics/#subquery) runs an instant query again and again over a window and returns a range vector, which lets functions such as `max_over_time()` work on another expression's result. In `[1h:1m]`, `1h` is the window and `1m` is the step, so the inner query runs 60 times.

```promql
# highest total request rate seen in the last hour, one point per minute
max_over_time(sum(rate(http_requests_total[5m]))[1h:1m])

# same window, stepping at the global evaluation_interval
max_over_time(sum(rate(http_requests_total[5m]))[1h:])

# fails without the colon, a plain range only works after a selector
# max_over_time(sum(rate(http_requests_total[5m]))[1h])
```

Let's see a subquery run step by step.

```{animation} /_static/2026/2026-12-26/pca-revision-subquery/
A chart of a counter with a sliding one minute window next to a list of results. The inner rate() reads 1 min of samples, and [2m:10s] asks for it every 10 s over 2 min. At each of the 12 steps, rate() runs over the minute before it and returns one value. The 12 values are a range vector, so max_over_time() can return the highest one.
```

[Recording rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/) give a result a name again. Prometheus runs the expression every evaluation interval and stores the output as a new metric, so dashboards read a ready series, and `[1h]` works on it without a subquery. Names follow [`level:metric:operations`](https://prometheus.io/docs/practices/rules/), such as `job:http_requests:rate5m`.

```{code-block} yaml
:caption: [/etc/prometheus/rules/recording.yml](https://github.com/prometheus/prometheus/blob/main/rules/fixtures/rules.yaml)

groups:
  - name: api-recording
    rules:
      - record: job:http_requests:rate5m                     # the new metric name
        expr: sum by (job) (rate(http_requests_total[5m]))   # rate first, then sum
```

**Draw It For Me**

```{animation} /_static/2026/2026-12-26/pca-revision-promql/
Animated diagram of PromQL, from its data types and selectors to aggregation, subqueries, and recording rules. PromQL has four data types, and a graph accepts only instant vectors and scalars. Selectors match labels exactly or by regex, with =, !=, =~, and !~. A range such as [1m] returns four samples per series, and rate() turns them into one value. @ reads the newest sample up to that timestamp, looking back at most 5 minutes by default. Take rate() before sum(), or one restart looks like a reset of the whole total. rate() is for alerts, irate() for volatile graphs, increase() for totals, delta() for gauges. The exam asks for error ratios, percentiles, forecasts, and missing series. on() chooses the labels to match, and group_left allows many-to-one matches. sum() returns an instant vector without the name, and only scalar() makes a scalar. In [1h:1m] the window is 1h and the step is 1m, so the inner query runs 60 times. A recording rule stores the result as a new metric, named level:metric:operations.
```

**Key Takeaways**

- Instant vectors are graphed, and range vectors go through a function first.
- `rate()` is for alerts, `irate()` for volatile graphs, `increase()` for totals, and `delta()` for gauges.
- Take `rate()` first and aggregate after.
- Aggregated data is a value and no longer a metric. `sum` and `avg` return an instant vector without the name, not a scalar.
- `@` reads a value at a timestamp, and a subquery runs an expression at every step to build a range vector.
- `histogram_quantile` needs the `le` label kept in the aggregation.
- Recording rules save a result as a new metric, named `level:metric:operations`.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Data types | Instant vector, range vector, scalar, string |
| Regex matchers | `=~` and `!~`, fully anchored |
| Graph a range vector directly | Not possible. Wrap it in a function |
| `rate` versus `irate` | Average over the range versus the last two samples |
| `irate` | Graphs of fast counters, not alerts |
| `increase` | `rate` times the seconds in the range |
| `delta` | Change of a gauge over the range |
| `rate` on a gauge | Wrong. Use `delta` or `deriv` |
| `rate` and `sum` order | `rate` first, then `sum` |
| Result of `sum` or `avg` | A value, no longer a metric (instant vector without the name, not a scalar) |
| Vector to scalar | `scalar()`, one element only |
| `by` versus `without` | Keep the listed labels versus drop them |
| Percentile from a histogram | `histogram_quantile(0.95, sum by (le) (rate(..._bucket[5m])))` |
| Many-to-one join | `on()` with `group_left` |
| Series doesn't exist | `absent()` |
| Forecast a gauge | `predict_linear()` |
| Look back in time | `offset 1h`, relative to the query time |
| Value at a timestamp | `metric @ <unix_timestamp>` |
| `sum(x) @ t` | Invalid. `@` follows the selector, `sum(x @ t)` |
| Subquery | `<expr>[1h:1m]`, step defaults to `evaluation_interval` |
| Top N series | `topk(5, ...)`, keeps the metric name |
| Recording rule naming | `level:metric:operations` |
:::

**My Doubts**

> **Is the 5-minute lookback the same as `offset 5m`?**
> *No, `offset 5m` reads the data from 5 minutes earlier. The lookback moves nothing and only limits how old the newest sample can be.*

(pca-alerting)=
## Alerting and Dashboarding (18%)

> *Prometheus Decides When to Fire, and Alertmanager Decides Who Hears It*

Alerting is split in two. Prometheus evaluates [alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) on every evaluation interval and sends firing alerts to the [Alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/), which groups, deduplicates, silences, and routes them to receivers such as email, Slack, or PagerDuty. Alertmanager doesn't query metrics.

An alerting rule works like a **special metric**. Prometheus evaluates `expr` like any query, and each series it returns becomes an alert. For every pending or firing one, it also stores a series named [`ALERTS`](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/#inspecting-alerts-during-runtime) with value 1, which you can query and graph like any other metric. In the rule file, it looks like the recording rules in [PromQL](#pca-promql), with `alert` instead of `record`, and it can use a recorded metric to keep its `expr` short and cheap.

An alert is `inactive` while its expression returns nothing, `pending` while it returns something for less than `for`, and `firing` after that. The `for` clause avoids alerts for short spikes, and if the expression stops returning during the wait, the count starts over. `keep_firing_for` does the reverse and holds a firing alert for a while after the condition clears.

```{code-block} yaml
:caption: [/etc/prometheus/rules/api.yml](https://github.com/prometheus/prometheus/blob/main/docs/configuration/alerting_rules.md)

groups:
  - name: api
    rules:
      - alert: HighErrorRate             # becomes the alertname label
        expr: |                          # each series returned is one alert
          sum by (job) (rate(http_requests_total{status=~"5.."}[5m]))
            / sum by (job) (rate(http_requests_total[5m])) > 0.05
        for: 10m                         # pending for 10 minutes before firing
        labels:
          severity: critical             # used by Alertmanager routes
        annotations:
          summary: "Error rate above 5% on {{ $labels.job }}"   # needs the by (job)
```

```prometheus
# the series Prometheus stores while that alert fires
ALERTS{alertname="HighErrorRate", alertstate="firing", job="api", severity="critical"} 1
```

The Alertmanager configuration is a routing tree. Every alert enters at the root and goes to the first child route that matches its labels, unless `continue` tells it to try the next ones. `group_by` merges similar alerts into one notification, `group_wait` (30s by default) holds the first one, `group_interval` (5m) spaces the updates, and `repeat_interval` (4h) resends.

**Inhibition** mutes alerts while another one fires, such as every service alert while the whole cluster is down. A **silence** mutes alerts that match labels for a set time, created in the UI or with `amtool`. Several Alertmanagers form a cluster that deduplicates notifications, and each Prometheus [sends to all of them](https://github.com/prometheus/alertmanager#high-availability), with no load balancer in between.

The Prometheus UI's expression browser is for ad hoc queries. For dashboards, [Grafana](https://grafana.com/docs/grafana/latest/datasources/prometheus/) is the standard, with Prometheus as a data source and PromQL in each panel.

**Draw It For Me**

```{animation} /_static/2026/2026-12-26/pca-revision-alerting/
Animated diagram of alerting and dashboards, from the rule in Prometheus to the receivers behind Alertmanager. Prometheus evaluates alerting rules and sends firing alerts to Alertmanager, which notifies. Each series the expr returns becomes an alert, also stored as ALERTS with value 1. An alert goes from inactive to pending to firing, and for sets how long pending lasts. A range such as [5m] is how much data one evaluation reads. for is how long the result must hold. Every alert enters at the root and goes to the first child route that matches its labels. group_by merges alerts, and three timers decide when the notifications go out. Inhibition mutes alerts while another one fires, and a silence mutes them for a set time. Each Prometheus sends to every Alertmanager, and the cluster deduplicates the notifications. The expression browser is for ad hoc queries, and Grafana is the tool for dashboards.
```

**Key Takeaways**

- Prometheus evaluates rules, and Alertmanager notifies.
- Each series an alerting rule's `expr` returns becomes an alert, also stored as `ALERTS` with value 1.
- Alerts go from `inactive` to `pending` to `firing`. `for` sets how long the result must hold, while a range such as `[5m]` sets how much data each evaluation reads.
- `group_by` merges alerts, and the timers control when notifications go out.
- Inhibition mutes alerts while another fires, and silences mute them for a set time.
- Grafana is the dashboard tool, with Prometheus as a data source.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Who evaluates alert rules | Prometheus |
| Rule types | Recording and alerting |
| Recording rule | A new metric, computed and stored on each interval |
| `for: 2m` versus `[2m]` | How long the condition must hold versus the data each evaluation reads |
| Who sends notifications | Alertmanager |
| Alert states | `inactive`, `pending`, `firing` |
| Alerts as a metric | `ALERTS{alertname, alertstate}`, value 1 |
| Avoid alerting on spikes | `for` |
| Keep firing after the condition clears | `keep_firing_for` |
| `group_wait` | 30s by default, waits before the first notification |
| `group_interval` | 5m by default, between updates of a group |
| `repeat_interval` | 4h by default, resends a firing alert |
| Mute alerts while another fires | Inhibition (`inhibit_rules`) |
| Mute alerts for maintenance | Silence |
| Alertmanager port | 9093 |
| Alertmanager CLI | `amtool` |
| Alertmanager HA | Several instances in a cluster, deduplicating |
| "Put a load balancer in front of Alertmanagers" | False. Prometheus lists all of them |
| Check rule files | `promtool check rules rules.yml` |
| Dashboards | Grafana, with Prometheus as a data source |
:::

**My Doubts**

> **Is a Prometheus rule a metric?**
> *No, a rule is a PromQL expression that runs on every evaluation interval. What it produces is a metric, a new one for a recording rule and `ALERTS` for an alerting rule.*

> **What is the difference between `for: 2m` and a `[2m]` range in the expression?**
> *`[2m]` is how much data each evaluation reads. `for: 2m` is how long the expression must keep returning a result, evaluation after evaluation, before the alert fires.*

> **Does a recording rule create a new metric or just an alias?**
> *A new metric, stored like any scraped one. Querying it doesn't run the expression again.*

(pca-ports)=
## Extra: Prometheus Ports Cheatsheet

The default ports the exam asks about:

| Port | What listens |
| --- | --- |
| 9090 | Prometheus server |
| 9093 | Alertmanager |
| 9094 | Alertmanager cluster |
| 9091 | Pushgateway |
| 9100 | node_exporter |
| 9115 | blackbox_exporter |

## References

- [Prometheus Certified Associate (PCA) (Linux Foundation)](https://training.linuxfoundation.org/certification/prometheus-certified-associate/)
- [Prep Course Prometheus Certified Associate (PCA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Prometheus-Certified-Associate-PCA-Certification/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Overview (Prometheus)](https://prometheus.io/docs/introduction/overview/)
- [Data Model (Prometheus)](https://prometheus.io/docs/concepts/data_model/)
- [Metric Types (Prometheus)](https://prometheus.io/docs/concepts/metric_types/)
- [Configuration (Prometheus)](https://prometheus.io/docs/prometheus/latest/configuration/configuration/)
- [Storage (Prometheus)](https://prometheus.io/docs/prometheus/latest/storage/)
- [Querying Basics (Prometheus)](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [Operators (Prometheus)](https://prometheus.io/docs/prometheus/latest/querying/operators/)
- [Query Functions (Prometheus)](https://prometheus.io/docs/prometheus/latest/querying/functions/)
- [Recording Rules (Prometheus)](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/)
- [Recording Rule Naming (Prometheus)](https://prometheus.io/docs/practices/rules/)
- [Instrumentation Best Practices (Prometheus)](https://prometheus.io/docs/practices/instrumentation/)
- [When to Use the Pushgateway (Prometheus)](https://prometheus.io/docs/practices/pushing/)
- [Metric and Label Naming (Prometheus)](https://prometheus.io/docs/practices/naming/)
- [Alerting Rules (Prometheus)](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [Alertmanager Configuration (Prometheus)](https://prometheus.io/docs/alerting/latest/configuration/)
- [Alertmanager High Availability (GitHub)](https://github.com/prometheus/alertmanager#high-availability)
- [Getting Started (Thanos)](https://thanos.io/tip/thanos/getting-started.md/)
- [Announcing Grafana Mimir (Grafana Labs)](https://grafana.com/blog/2022/03/30/announcing-grafana-mimir/)
- [Service Level Objectives (Google SRE Book)](https://sre.google/sre-book/service-level-objectives/)

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "PCA Exam Revision: Prometheus Certified Associate",
      "description": "My revision notes for the Prometheus Certified Associate (PCA) exam, one section per domain, from the pull model and PromQL to exporters and Alertmanager, with exam cues for each domain.",
      "datePublished": "2026-12-26",
      "image": "https://carlosneto.dev/_static/2026/2026-12-26/pca-revision-rate-irate/step-7.webp",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-26-pca-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-26-pca-revision/",
      "keywords": ["Prometheus", "PCA", "Prometheus Certified Associate", "PromQL", "Certification"],
      "author": {"@id": "https://carlosneto.dev/#person"}
    },
    {
      "@type": "Person",
      "@id": "https://carlosneto.dev/#person",
      "name": "Carlos Neto",
      "url": "https://carlosneto.dev/",
      "sameAs": ["https://www.linkedin.com/in/c-neto/", "https://github.com/c-neto"]
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://carlosneto.dev/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": "https://carlosneto.dev/blog/"},
        {"@type": "ListItem", "position": 3, "name": "PCA Exam Revision: Prometheus Certified Associate"}
      ]
    }
  ]
}
</script>
```
