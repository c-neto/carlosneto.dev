---
tags: prometheus, metrics, certification, exam-revision
date: "2026-12-27"
category: Observability
author: Carlos Neto
title: "PCA Revision: The Prometheus Certified Associate Exam, Domain by Domain"
description: "My revision notes for the Prometheus Certified Associate (PCA) exam, one section per domain, from the pull model and PromQL to exporters and Alertmanager, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Prometheus Certified Associate (PCA) exam, one section per domain, from the pull model and PromQL to exporters and Alertmanager, with exam cues for each domain."
og:title: "PCA Revision: The Prometheus Certified Associate Exam, Domain by Domain"
og:description: "My revision notes for the Prometheus Certified Associate (PCA) exam, one section per domain, from the pull model and PromQL to exporters and Alertmanager, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/27*

---

# PCA Revision: The Prometheus Certified Associate Exam, Domain by Domain

This blog post covers my revision for the Prometheus Certified Associate (PCA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(pca-observability)=
## Observability Concepts (18%)

> *Metrics Tell You Something Is Wrong, Logs and Traces Tell You Where*

Observability is being able to understand a system's internal state from the data it emits. Its three signals are **metrics**, numbers aggregated over time, **logs**, records of individual events, and **traces**, the path of one request across services. Prometheus covers metrics, the cheapest signal to store and the one alerts are built on.

Metrics reach a backend by **pull**, where the server scrapes each target, or **push**, where the target sends them. Prometheus pulls, so it knows when a target is down (`up == 0`) and controls the load. Short-lived batch jobs that end before a scrape push to the [Pushgateway](#pca-instrumentation) instead.

An [SLI](https://sre.google/sre-book/service-level-objectives/) is a measurement of service quality, such as the ratio of successful requests. An SLO is the internal target for it, such as 99.9% over 30 days, and an SLA is the contract with customers, with a penalty when it's missed. The error budget is what the SLO leaves, 0.1% in that example.

Prometheus isn't meant for exact per-event data, such as billing, because it samples at intervals and drops what happens between scrapes. Logs and traces stay with other tools, such as Loki, OpenSearch, and Jaeger, and [OpenTelemetry](/blog/2026/2026-12-19-otca-revision.md) standardizes how all three are produced.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Metrics, logs, and traces are the three signals, and Prometheus covers metrics.
- Prometheus pulls, so a target that stops answering shows up as `up == 0`.
- Short-lived jobs push to the Pushgateway.
- An SLI is measured, an SLO is the internal target, and an SLA is the contract.
- Prometheus isn't for exact per-event data such as billing.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Prometheus model | Pull, over HTTP |
| Target health | The `up` metric, 1 or 0 |
| Batch jobs | Push to the Pushgateway |
| SLI, SLO, SLA | The measurement, the internal target, the contract with a penalty |
| Error budget | 100% minus the SLO |
| "Prometheus is good for billing" | False. It samples, so it isn't 100% accurate |
| Logs and traces in Prometheus | Not supported. Only metrics |

**My Doubts**

<TODO>

(pca-fundamentals)=
## Prometheus Fundamentals (20%)

> *The Server Scrapes, Stores, and Evaluates Rules on a Fixed Interval*

**Prometheus** is a monitoring system and time series database that scrapes metrics over HTTP, stores them locally, queries them with PromQL, and evaluates alerting rules. The server has a retrieval component that scrapes, a TSDB that stores, and an HTTP server on port 9090 for the UI and API. Alerts go to the separate **Alertmanager**.

Every series is a metric name plus a set of labels, and each sample is a float64 value with a millisecond timestamp. The name is itself the `__name__` label. Each scrape adds a `job` label, from the configuration, and an `instance` label, the target's `host:port`.

Let's see a configuration in practice.

```yaml
global:
  scrape_interval: 15s                 # 1m by default
  evaluation_interval: 15s             # how often rules run, 1m by default
  scrape_timeout: 10s                  # the default

rule_files:
  - rules/*.yml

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
      - role: pod                      # also node, service, endpoints, ingress
    relabel_configs:                   # before the scrape, on targets
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep
        regex: "true"
    metric_relabel_configs:            # after the scrape, on samples
      - source_labels: [__name__]
        regex: go_gc_.*
        action: drop

remote_write:
  - url: http://mimir:9009/api/v1/push # long-term storage elsewhere
```

[Service discovery](https://prometheus.io/docs/prometheus/latest/configuration/configuration/) finds targets in Kubernetes, AWS EC2, Consul, DNS, or files. Labels starting with `__meta_` exist only during relabeling and are dropped after it, along with every label starting with `__`. `relabel_configs` changes targets before the scrape, and `metric_relabel_configs` changes samples after it.

The local [TSDB](https://prometheus.io/docs/prometheus/latest/storage/) keeps 15 days by default, writes a WAL, and compacts data into two-hour blocks. It isn't clustered, so long-term and global views go to remote storage through `remote_write`, such as Thanos, Cortex, or Mimir, or to a higher Prometheus through federation.

**Draw It For Me**

<TODO>

**Key Takeaways**

- A series is a metric name plus labels, and a sample is a float64 with a timestamp.
- Every scrape adds `job` and `instance` labels.
- `relabel_configs` works on targets before the scrape, and `metric_relabel_configs` on samples after it.
- Labels starting with `__` are dropped after relabeling.
- Local storage keeps 15 days, and long-term storage goes through `remote_write`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Default `scrape_interval` | 1m |
| Default `evaluation_interval` | 1m |
| Default `scrape_timeout` | 10s |
| Default `metrics_path` | `/metrics` |
| Labels added on scrape | `job` and `instance` |
| Metric name as a label | `__name__` |
| Relabel targets | `relabel_configs`, before the scrape |
| Drop metrics after scrape | `metric_relabel_configs` |
| Relabel actions | `keep`, `drop`, `replace` (default), `labelmap`, `labeldrop`, `labelkeep`, `hashmod` |
| Default retention | 15 days, `--storage.tsdb.retention.time` |
| TSDB block size | Two hours, compacted later |
| Long-term storage | `remote_write` to Thanos, Cortex, or Mimir |
| Aggregate many Prometheus servers | Federation, from `/federate` |
| Keep target labels on conflict | `honor_labels: true` |
| Reload configuration | `SIGHUP` or `POST /-/reload` with `--web.enable-lifecycle` |
| Validate configuration | `promtool check config prometheus.yml` |

**My Doubts**

<TODO>

(pca-promql)=
## PromQL (28%)

> *rate Turns Counters into Speeds, and Aggregations Remove Labels*

[PromQL](https://prometheus.io/docs/prometheus/latest/querying/basics/) is Prometheus's query language, used in the UI, in Grafana, and in alerting and recording rules. It works with four types. An **instant vector** has one sample per series at a moment, a **range vector** has a window of samples per series, a **scalar** is a single number, and a **string** is rarely used.

Selectors pick series by name and labels, with `=`, `!=`, `=~` (regex), and `!~`. A range in brackets, `[5m]`, turns an instant vector into a range vector, and `offset 1h` shifts the query back in time. Graphs need instant vectors, so a range vector goes through a function first.

Counters only go up, so their raw value means little. `rate()` gives the per-second average over the range and handles counter resets, `irate()` uses only the last two samples, and `increase()` gives the total growth over the range. Gauges use `delta()` and `deriv()` instead.

Let's see the queries the exam asks about in practice.

```promql
http_requests_total{job="api", status=~"5.."}                          # instant vector, regex matcher
rate(http_requests_total[5m])                                          # per-second rate, counters only
sum by (status) (rate(http_requests_total[5m]))                        # keeps only the status label
sum without (instance) (rate(http_requests_total[5m]))                 # drops instance, keeps the rest
sum(rate(http_requests_total{status=~"5.."}[5m]))
  / sum(rate(http_requests_total[5m]))                                 # error ratio
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))  # p95 latency
rate(errors_total[5m]) / on(instance) group_left(version) build_info   # many-to-one, copies version
predict_linear(node_filesystem_free_bytes[6h], 4 * 3600) < 0           # disk full in four hours
absent(up{job="api"})                                                  # 1 when the series doesn't exist
```

Binary operators between two vectors match series with identical labels. `on()` and `ignoring()` choose the labels to match, and `group_left` or `group_right` allow many-to-one matches. Aggregations include `sum`, `avg`, `min`, `max`, `count`, `topk`, `bottomk`, and `quantile`.

[Recording rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/) precompute expensive queries into new series, named `level:metric:operations`, such as `job:http_requests:rate5m`.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Instant vectors are graphed, and range vectors go through a function first.
- `rate()` is for counters and handles resets, and `delta()` and `deriv()` are for gauges.
- `by` keeps the listed labels, and `without` drops them.
- `histogram_quantile` needs the `le` label kept in the aggregation.
- Recording rules precompute queries, named `level:metric:operations`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Data types | Instant vector, range vector, scalar, string |
| Regex matchers | `=~` and `!~`, fully anchored |
| Graph a range vector directly | Not possible. Wrap it in a function |
| `rate` versus `irate` | Average over the range versus the last two samples |
| `increase` | Total growth over the range |
| `rate` on a gauge | Wrong. Use `delta` or `deriv` |
| Counter reset | `rate` and `increase` handle it |
| `by` versus `without` | Keep the listed labels versus drop them |
| Percentile from a histogram | `histogram_quantile(0.95, sum by (le) (rate(..._bucket[5m])))` |
| Many-to-one join | `on()` with `group_left` |
| Series doesn't exist | `absent()` |
| Forecast a gauge | `predict_linear()` |
| Look back in time | `offset 1h` |
| Subquery | `<expr>[1h:1m]` |
| Top N series | `topk(5, ...)` |
| Recording rule naming | `level:metric:operations` |

**My Doubts**

<TODO>

(pca-instrumentation)=
## Instrumentation and Exporters (16%)

> *Client Libraries Instrument Your Code, and Exporters Translate Everyone Else's*

Instrumentation is adding metrics to an application so Prometheus can scrape them. [Client libraries](https://prometheus.io/docs/instrumenting/clientlibs/) for Go, Java, Python, and others create metrics in your code and expose them on `/metrics`. For software you can't change, such as Linux or MySQL, an **exporter** reads its state and exposes it in the Prometheus format.

There are four [metric types](https://prometheus.io/docs/concepts/metric_types/). A **counter** only goes up and resets on restart, a **gauge** goes up and down, a **histogram** counts observations in buckets, and a **summary** calculates quantiles in the client. Histograms aggregate across instances and summaries don't, so histograms are the usual choice.

Let's see the exposition format of a histogram in practice.

```text
# HELP http_request_duration_seconds Duration of HTTP requests.
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{le="0.1"} 240      # cumulative, requests up to 0.1s
http_request_duration_seconds_bucket{le="0.5"} 290      # includes the 240 above
http_request_duration_seconds_bucket{le="+Inf"} 300     # always equals _count
http_request_duration_seconds_sum 42.7                  # total seconds observed
http_request_duration_seconds_count 300                 # total observations
```

Prometheus buckets are cumulative, unlike OTLP buckets, which count each bucket on its own, as in my [OTCA revision](/blog/2026/2026-12-19-otca-revision.md). [Naming](https://prometheus.io/docs/practices/naming/) uses snake_case, base units such as seconds and bytes, and the `_total` suffix for counters.

Common exporters are the **node_exporter** (9100) for host metrics, the **blackbox_exporter** (9115) for probing endpoints over HTTP, TCP, ICMP, or DNS, and the **Pushgateway** (9091) for batch jobs. Labels with unbounded values, such as user IDs, create one series per value and blow up memory.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Client libraries instrument your code, and exporters expose metrics for software you can't change.
- Counters only go up, gauges go both ways, and histograms and summaries track distributions.
- Histogram buckets are cumulative, and `+Inf` equals `_count`.
- Histograms aggregate across instances, and summaries don't.
- Names use base units and `_total` for counters.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Metric types | Counter, gauge, histogram, summary |
| Value that goes down | Gauge |
| Histogram series | `_bucket{le}`, `_sum`, `_count` |
| `le="+Inf"` bucket | Equals `_count` |
| Bucket counts | Cumulative |
| Quantiles calculated in the client | Summary |
| Aggregate quantiles across instances | Histogram, not summary |
| Counter suffix | `_total` |
| Units | Base units, `_seconds` and `_bytes` |
| Host metrics | node_exporter, 9100 |
| Probe an endpoint | blackbox_exporter, 9115 |
| Batch jobs | Pushgateway, 9091 |
| High cardinality | Labels with unbounded values, such as user IDs |
| Exposition metadata lines | `# HELP` and `# TYPE` |

**My Doubts**

<TODO>

(pca-alerting)=
## Alerting and Dashboarding (18%)

> *Prometheus Decides When to Fire, and Alertmanager Decides Who Hears It*

Alerting is split in two. Prometheus evaluates [alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) on every evaluation interval and sends firing alerts to the [Alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/), which groups, deduplicates, silences, and routes them to receivers such as email, Slack, or PagerDuty.

An alert is `inactive` while its expression returns nothing, `pending` while it returns something for less than `for`, and `firing` after that. The `for` clause avoids alerts for short spikes.

```yaml
groups:
  - name: api
    rules:
      - alert: HighErrorRate
        expr: sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.05
        for: 10m                         # pending for 10 minutes before firing
        labels:
          severity: critical             # used by Alertmanager routes
        annotations:
          summary: "Error rate above 5% on {{ $labels.job }}"
```

The Alertmanager configuration is a routing tree. Each route matches labels and sends to a receiver, and `group_by` merges similar alerts into one notification. `group_wait` (30s by default) waits for more alerts before the first notification, `group_interval` (5m) waits before sending new alerts in a group, and `repeat_interval` (4h) resends ones still firing.

**Inhibition** mutes alerts while another one fires, such as every service alert while the whole cluster is down. A **silence** mutes alerts that match labels for a set time, created in the UI or with `amtool`. Several Alertmanagers form a cluster that deduplicates notifications.

For dashboards, the Prometheus UI's expression browser is for ad hoc queries, and [Grafana](https://grafana.com/docs/grafana/latest/datasources/prometheus/) is the standard, with Prometheus as a data source and PromQL in each panel.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Prometheus evaluates rules, and Alertmanager notifies.
- Alerts go from `inactive` to `pending` to `firing`, and `for` sets how long they stay pending.
- `group_by` merges alerts, and the timers control when notifications go out.
- Inhibition mutes alerts while another fires, and silences mute them for a set time.
- Grafana is the dashboard tool, with Prometheus as a data source.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Who evaluates alert rules | Prometheus |
| Who sends notifications | Alertmanager |
| Alert states | `inactive`, `pending`, `firing` |
| Avoid alerting on spikes | `for` |
| `group_wait` | 30s by default, waits before the first notification |
| `group_interval` | 5m by default, between updates of a group |
| `repeat_interval` | 4h by default, resends a firing alert |
| Mute alerts while another fires | Inhibition (`inhibit_rules`) |
| Mute alerts for maintenance | Silence |
| Alertmanager port | 9093 |
| Alertmanager CLI | `amtool` |
| Alertmanager HA | Several instances in a cluster, deduplicating |
| Check rule files | `promtool check rules rules.yml` |
| Dashboards | Grafana, with Prometheus as a data source |

**My Doubts**

<TODO>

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
- [Query Functions (Prometheus)](https://prometheus.io/docs/prometheus/latest/querying/functions/)
- [Recording Rules (Prometheus)](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/)
- [Metric and Label Naming (Prometheus)](https://prometheus.io/docs/practices/naming/)
- [Alerting Rules (Prometheus)](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [Alertmanager Configuration (Prometheus)](https://prometheus.io/docs/alerting/latest/configuration/)
- [Service Level Objectives (Google SRE Book)](https://sre.google/sre-book/service-level-objectives/)

---

> *I'm Carlos Neto, and this blog is where I share my experiences and open source contributions. More about me on [my home page](/index.md). If you have questions or a different approach, contact me on [LinkedIn](https://www.linkedin.com/in/c-neto/).*

---

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "PCA Revision: The Prometheus Certified Associate Exam, Domain by Domain",
      "description": "My revision notes for the Prometheus Certified Associate (PCA) exam, one section per domain, from the pull model and PromQL to exporters and Alertmanager, with exam cues for each domain.",
      "datePublished": "2026-12-27",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-27-pca-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-27-pca-revision/",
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
        {"@type": "ListItem", "position": 3, "name": "PCA Revision: The Prometheus Certified Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
