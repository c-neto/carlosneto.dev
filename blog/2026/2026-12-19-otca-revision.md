---
tags: opentelemetry, cncf, certification, exam-revision
date: "2026-12-19"
category: Observability
author: Carlos Neto
title: "OTCA Revision: The OpenTelemetry Certified Associate Exam, Domain by Domain"
description: "My revision notes for the OpenTelemetry Certified Associate (OTCA) exam, which I passed with 87%, one section per domain, from observability fundamentals to the Collector, with exam cues and the questions I asked."
myst:
  html_meta:
    description: "My revision notes for the OpenTelemetry Certified Associate (OTCA) exam, which I passed with 87%, one section per domain, from observability fundamentals to the Collector, with exam cues and the questions I asked."
og:title: "OTCA Revision: The OpenTelemetry Certified Associate Exam, Domain by Domain"
og:description: "My revision notes for the OpenTelemetry Certified Associate (OTCA) exam, which I passed with 87%, one section per domain, from observability fundamentals to the Collector, with exam cues and the questions I asked."
---

*__Publication Date:__ 2026/12/19*

---

# OTCA Revision: The OpenTelemetry Certified Associate Exam, Domain by Domain

This blog post covers my revision for the OpenTelemetry Certified Associate (OTCA) exam, then a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(otca-fundamentals)=
## Fundamentals of Observability (18%)

> *OpenTelemetry Standardizes Telemetry but Stores None of It*

OpenTelemetry is a vendor-neutral framework to generate, collect, and export telemetry, made of an API, an SDK, the [Collector](#otca-collector), the [OTLP](https://opentelemetry.io/docs/specs/otlp/) protocol, and [semantic conventions](https://opentelemetry.io/docs/concepts/semantic-conventions/). It isn't a backend, so it stores and shows nothing. You instrument once and change backends by changing the exporter, which avoids vendor lock-in.

Understanding what OpenTelemetry is, which problem it solves, how it solves it, and what the alternatives are was the hardest part for me, and it took a whole post, [OpenTelemetry: A Framework for Decoupling Your Observability](/blog/2026/2026-10-29-otel-foundation.md).

The [signals](https://opentelemetry.io/docs/concepts/signals/) are traces, metrics, and logs. A trace is the path of one request, made of spans, a metric is a number aggregated over time, and a log is the record of an event. [Baggage](https://opentelemetry.io/docs/concepts/signals/baggage/) carries key-value context between services. The trace ID and span ID written into each signal correlate them.

Logs and metrics are different shapes of data, and using one for the job of the other gets expensive, as I saw in [Stop Extracting Metrics from OpenSearch Logs](/blog/2026/2026-11-03-stop-extracting-metrics-from-opensearch-logs.md).

A **[resource](https://opentelemetry.io/docs/concepts/resources/)** describes who produced the data, such as `service.name`, the host, the pod, the namespace, or the cloud, and it applies to every signal from that source. Semantic conventions standardize attribute names, such as `http.response.status_code`, so one query or dashboard works for every source.

Attribute names change over time, as `http.status_code` became `http.response.status_code`, and a dashboard that looks for the old name stays empty while data keeps arriving. A [schema](https://opentelemetry.io/docs/specs/otel/schemas/) is a versioned changelog in YAML, and the `schema_url` in the resource points to it, so the data knows which version it follows.

Let's see a schema file in practice.

```yaml
file_format: 1.1.0                                   # a tool reads the same major and a minor up to its own
schema_url: https://example.com/schemas/1.2.0        # schema family plus MAJOR.MINOR.PATCH
versions:
  1.2.0:                                             # what changed from 1.1.0 to 1.2.0
    all:                                             # runs first, and only has rename_attributes
      changes:
        - rename_attributes:
            attribute_map:
              http.status_code: http.response.status_code
    spans:                                           # also resources, span_events, metrics, and logs
      changes:
        - rename_attributes:
            attribute_map:
              peer.service: service.peer.name
            apply_to_spans: ["checkout"]             # limits the rule, which otherwise applies to every span
    metrics:
      changes:
        - split:                                     # metrics only, one metric becomes several
            apply_to_metric: system.paging.operations
            by_attribute: direction
            metrics_from_attribute:
              system.paging.operations.in: in
              system.paging.operations.out: out
        - rename_metrics:                            # rename_events works the same way for events
            container.cpu.usage.total: container.cpu.time
  1.1.0:                                             # every older version stays, migrate one at a time
```

The translation can run in the Collector, with the [schema processor](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/schemaprocessor/README.md) and a target version, or in the backend's query layer. Migrate one version at a time, and run a `split` before renaming the attribute it uses. Patch versions are always safe, minor versions add compatible changes, and major versions can break.

**[Cardinality](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Metrics-Data-Model/Cardinality/page)** is the number of unique attribute combinations in a metric. Attributes such as `user_id` or `request_id` create one series per value, which drives up cost and slows queries.

Two methods guide what to measure. RED, for rate, errors, and duration, is for services, and the `spanmetrics` connector builds it from traces. USE, for utilization, saturation, and errors, is for resources, from receivers such as `hostmetrics` and `kubeletstats`. An [SLI](https://sre.google/sre-book/service-level-objectives/) is the measurement, an SLO is the internal target for it, and an SLA is the contract with a penalty, usually looser than the SLO.

These are the backends that come up on the exam.

| Signal | Typical backends |
| --- | --- |
| Traces | [Jaeger](https://www.jaegertracing.io/)<br>[Grafana Tempo](https://grafana.com/oss/tempo/) |
| Metrics | [Prometheus](https://prometheus.io/) |
| Logs | [OpenSearch](https://opensearch.org/)<br>[Elasticsearch](https://www.elastic.co/elasticsearch)<br>[Grafana Loki](https://grafana.com/oss/loki/) |
| All three, as a UI | [Grafana](https://grafana.com/oss/grafana/) |

**Draw It For Me**

```{animation} /_static/2026/2026-12-19/otca-revision-fundamentals/
Animated revision of the Fundamentals of Observability domain, with two services on the left, the OpenTelemetry pieces in the middle, the backends on the right, and a box with what to remember below. OpenTelemetry is an API, an SDK, the Collector, OTLP, and semantic conventions. It stores nothing. Services send traces, metrics, and logs, and the same trace ID and span ID correlate them. The resource says who produced the data, and it applies to every signal from that source. Semantic conventions give attributes the same names in every service, so one query fits all. When a name changes between versions, a dashboard that looks for the old name stays empty. The schema_url points to a versioned changelog of renames, and the Collector can translate them. A tool reads the same major and a minor up to its own. Patch versions are always safe. Attributes such as user_id create one series per value, so high cardinality drives up cost. RED measures services and spanmetrics builds it from traces. USE measures resources. Moving to another backend only changes the exporter. The instrumentation in the code stays.
```

**Key Takeaways**

- OpenTelemetry is an API, an SDK, the Collector, OTLP, and semantic conventions. It isn't a backend.
- Traces, metrics, and logs are correlated by the trace ID and span ID written into them.
- The resource says who produced the data, and semantic conventions give attributes the same names everywhere.
- A schema records renames between versions, so the Collector or the backend can translate old names.
- High-cardinality attributes, such as user IDs, multiply the series of a metric.
- RED is for services, USE is for resources, and an SLO is the internal target on an SLI.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| "OpenTelemetry stores and visualizes telemetry" | False. It generates, collects, and exports. Storage and dashboards stay with the backend |
| Changing backends | Only the exporter changes. The instrumentation stays the same |
| What correlates the signals | The trace ID and span ID |
| Resource | Who produced the data, such as `service.name`, host, pod, and namespace |
| Semantic conventions versus schema | Conventions standardize names. A schema tracks how names change between versions |
| Schema compatibility | Same major, and a file minor up to the tool's. File 1.1 with tool 1.3 works, file 1.3 with tool 1.1 doesn't, and another major doesn't |
| `all` section | Runs before the other sections and only has `rename_attributes` |
| `split` | Metrics only. Run it before renaming the attribute it uses |
| `apply_to_spans`, `apply_to_metrics`, `apply_to_events` | Limit a rule. Without them, it applies to everything in its section |
| Where translation runs | The Collector's schema processor, or the backend's query layer |
| High cardinality | A cost and performance problem, from attributes such as `user_id` |
| RED versus USE | RED (rate, errors, duration) for services. USE (utilization, saturation, errors) for resources |
| RED from traces | The `spanmetrics` connector |
| SLI, SLO, SLA | SLI measures, SLO is the internal target, SLA is the contract with a penalty |
| Jaeger | Traces only |

**My Doubts**

> **Is Jaeger used for logs?**
> *No. Jaeger stores and shows only traces. Logs go to OpenSearch, Elasticsearch, or Loki. The Collector sends each signal to its own backend, with traces to Jaeger, logs to OpenSearch, and metrics to Prometheus, in the same configuration.*

> **Is there a single UI that correlates a trace with its logs?**
> *Yes. Grafana reads traces from Jaeger or Tempo and logs from Loki, OpenSearch, or Elasticsearch, and links them by trace ID, from a trace to the logs of that request and back. Full platforms such as Datadog, New Relic, and Elastic APM do the same.*

> **I can store logs in OpenSearch in any format and query them. What does the OpenTelemetry structure add?**
> *It isn't required. It's a convenience as the environment grows. The fields have the same names in every source (body, severity, timestamp, resource), so one query works for all of them, and a trace ID in the same format lets you correlate with traces. With only Nginx and one application, and queries already working, the gain is small.*

> **What changes if I move to another backend?**
> *Only the exporter, in the Collector or in the SDK. The counters, histograms, and spans in the code stay the same.*

> **Why do schemas exist?**
> *Because a dashboard looks for the old attribute name, finds nothing, and stays empty even though the data is arriving. The schema records what changed in each version, and the Collector can translate it.*

(otca-api-sdk)=
## The OpenTelemetry API and SDK (46%)

> *Libraries Call the API, and the Application's SDK Exports*

The [OpenTelemetry API](https://opentelemetry.io/docs/specs/otel/overview/#api) defines the interfaces your code calls to create spans, metrics, and logs, and the SDK implements them with providers, processors, exporters, samplers, and the resource. Without an SDK, the API is a no-op and nothing is exported. Libraries depend only on the API and the application configures the SDK, so a library never decides where its telemetry goes.

Each signal follows the same hierarchy of objects, not functions. A provider creates a tracer, meter, or logger, which creates spans, instruments, or log records. An exporter is an SDK object, configured in code or by [environment variables](https://opentelemetry.io/docs/specs/otel/configuration/sdk-environment-variables/), while in the Collector it's a YAML section. I showed this split in [Vendor Lock-Out: A Hands-On OpenTelemetry Example](/blog/2026/2026-11-18-otel-python-instrumentation.md), where the code only imports the API.

**TracerProvider** is the entry point of the tracing SDK and the factory of tracers, holding the resource, span processors, exporters, and sampler. Let's see one in Python.

```python
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.sampling import ParentBasedTraceIdRatio
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

provider = TracerProvider(
    resource=Resource.create({"service.name": "checkout"}),       # who produced the data
    sampler=ParentBasedTraceIdRatio(0.25),                         # head sampling, follows the parent's decision
)
provider.add_span_processor(BatchSpanProcessor(                    # batch for production
    OTLPSpanExporter(endpoint="collector:4317", insecure=True)))   # SimpleSpanProcessor exports one span at a time
trace.set_tracer_provider(provider)                                # done by the application, never by a library

tracer = trace.get_tracer("checkout")                              # libraries only ask for a tracer
with tracer.start_as_current_span("charge", kind=trace.SpanKind.SERVER) as span:
    span.set_attribute("payment.method", "card")                   # describes the span
    span.add_event("fraud check done")                             # something at one instant, with a timestamp
    span.set_status(trace.StatusCode.ERROR, "card declined")       # UNSET by default, OK only set by the application

provider.force_flush()                                             # before shutdown, so the last batch leaves
provider.shutdown()
```

A trace ID has 16 bytes (32 hex characters) and a span ID has 8 bytes (16 hex). The span context carries both, plus the trace flags and trace state. The [span kind](https://opentelemetry.io/docs/concepts/signals/traces/#span-kind) is INTERNAL, SERVER, CLIENT, PRODUCER, or CONSUMER, and the status is UNSET, OK, or ERROR. An event marks something at one instant, and a [span link](https://opentelemetry.io/docs/concepts/signals/traces/#span-links) connects spans from different traces.

**[Propagation](https://opentelemetry.io/docs/concepts/context-propagation/)** carries that context between services, with `inject` on the way out and `extract` on the way in. The default is [W3C Trace Context](https://www.w3.org/TR/trace-context/), with the `traceparent` and `tracestate` headers, plus the `baggage` header. Several formats, such as W3C and B3, combine in a composite propagator, set with `OTEL_PROPAGATORS`. Baggage doesn't become a span attribute by itself, so you copy it.

```text
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
             │  │                                │                └ flags, 01 = sampled
             │  │                                └ parent span ID, 8 bytes
             │  └ trace ID, 16 bytes
             └ version
```

[Instrumentation](https://opentelemetry.io/docs/concepts/instrumentation/) comes in three kinds. With **manual** instrumentation you write the spans, with **library-based** you turn on what a library such as Flask or requests already has, and with **[zero-code](https://opentelemetry.io/docs/zero-code/)** an agent instruments the application with no code changes, through monkey patching, bytecode, or eBPF. Java uses `-javaagent`, and Python uses `opentelemetry-bootstrap` and `opentelemetry-instrument`.

The SDK only does head sampling, which decides when a trace starts. Its [samplers](https://opentelemetry.io/docs/specs/otel/trace/sdk/#built-in-samplers) are AlwaysOn, AlwaysOff, TraceIdRatioBased, and ParentBased, which follows the parent's decision, and the default is `parentbased_always_on`. Tail sampling, which decides after seeing the whole trace, only exists in the [Collector](#otca-collector).

[Metric instruments](https://opentelemetry.io/docs/specs/otel/metrics/api/) are synchronous, called in your code, or asynchronous, read by a callback at collection time. The synchronous ones are the Counter (only goes up), UpDownCounter, and Histogram. The asynchronous ones are the ObservableCounter, ObservableUpDownCounter, and ObservableGauge. A **View** changes an instrument's aggregation, attributes, or name, a **MetricReader** collects, and a **MetricExporter** sends.

Temporality is cumulative, counting since the start, or delta, counting since the last collection. A histogram with N explicit boundaries has N+1 buckets, and OTLP bucket counts are per bucket, not cumulative. [Exemplars](https://opentelemetry.io/docs/specs/otel/metrics/data-model/#exemplars) link a metric point to a trace. Metrics are pulled, with a Prometheus exporter exposing `/metrics`, or pushed over OTLP.

```python
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.metrics.view import View, ExplicitBucketHistogramAggregation
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter

provider = MeterProvider(
    metric_readers=[PeriodicExportingMetricReader(OTLPMetricExporter())],     # pushes every 60s by default
    views=[View(instrument_name="checkout.duration",
                aggregation=ExplicitBucketHistogramAggregation([0, 100, 500]))],  # 3 boundaries, 4 buckets
)
meter = provider.get_meter("checkout")
orders = meter.create_counter("checkout.orders")                    # only goes up
in_flight = meter.create_up_down_counter("checkout.in_flight")      # goes up and down
duration = meter.create_histogram("checkout.duration", unit="ms")
duration.record(87, {"payment.method": "card"})                     # lands in the (0, 100] bucket
```

OpenTelemetry doesn't replace your logging library. A [bridge](https://opentelemetry.io/docs/specs/otel/glossary/#log-appender--bridge), also called an appender, such as Python's `LoggingHandler`, turns its records into OpenTelemetry log records. The [Logs API](https://opentelemetry.io/docs/specs/otel/logs/api/) is meant for those bridges, from `LoggerProvider` to `Logger` (only the name is required) to `emit`, where every field is optional.

The SDK adds Simple and Batch log record processors and exporters. A [log record](https://opentelemetry.io/docs/specs/otel/logs/data-model/) carries a timestamp, observed timestamp, severity text and number, body, attributes, trace ID, span ID, trace flags, resource, and scope. It only gets a trace ID and span ID when a tracer is configured and a span is active. Otherwise they come out as zeros.

**Draw It For Me**

```{animation} /_static/2026/2026-12-19/otca-revision-api-sdk/
Animated revision of the OpenTelemetry API and SDK domain, with the checkout process on the left, the next service in the middle, the Collector on the right, and a box with what to remember below. Libraries call only the API. Without an SDK the API is a no-op and nothing leaves the process. The application sets up a TracerProvider with the resource, sampler, processor, and exporter. A span has a 16-byte trace ID, an 8-byte span ID, a kind, a status, events, and links. inject writes traceparent on the way out, and the next service extracts it to continue the trace. Instrumentation is manual, library-based, or zero-code, with more coverage and less control. The SDK only samples at the head, parentbased_always_on by default. Tail sampling is in the Collector. Counters only go up, UpDownCounters go both ways, and observable instruments use a callback. Three histogram boundaries make four buckets, and OTLP counts each bucket on its own. A bridge turns log lines into records, and they only get a trace ID when a span is active. The SDK exports over OTLP to the Collector, configured in code or by environment variables.
```

**Key Takeaways**

- Libraries call the API, and the application configures the SDK. Without an SDK, the API is a no-op.
- A provider creates tracers, meters, and loggers, and the SDK adds processors, exporters, samplers, and the resource.
- W3C Trace Context propagates the context in the `traceparent` header, and baggage never becomes an attribute by itself.
- The SDK only does head sampling, with `parentbased_always_on` by default. Tail sampling lives in the Collector.
- Counters only go up, UpDownCounters go both ways, and asynchronous instruments are read by callbacks.
- A log record gets the trace ID only when a span is active.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| API without SDK | A no-op. Nothing is exported |
| Who configures the SDK | The application. Libraries only use the API |
| Trace ID and span ID sizes | 16 bytes (32 hex) and 8 bytes (16 hex) |
| Span kinds | INTERNAL, SERVER, CLIENT, PRODUCER, CONSUMER |
| Span status | UNSET by default, OK, ERROR. Instrumentation libraries don't set OK |
| Event versus link | An event is something at one instant. A link connects spans of different traces |
| Span processors | Simple exports one by one, for debugging. Batch is for production |
| Ending the SDK | `force_flush` before `shutdown` |
| Default propagators | `tracecontext,baggage` |
| "Baggage is added to every span automatically" | False. You copy it into a span attribute |
| Several propagation formats | A composite propagator, through `OTEL_PROPAGATORS` |
| Zero-code in Java and Python | `-javaagent`. `opentelemetry-bootstrap` and `opentelemetry-instrument` |
| Default sampler | `parentbased_always_on` |
| "The SDK does tail sampling" | False. Only the Collector does |
| Counter versus UpDownCounter | A Counter only goes up. An UpDownCounter goes up and down |
| Asynchronous instruments | ObservableCounter, ObservableUpDownCounter, ObservableGauge, read by a callback |
| View | Changes aggregation, attributes, or the name of an instrument |
| Histogram buckets | N boundaries make N+1 buckets. OTLP counts are per bucket, not cumulative |
| Cumulative versus delta | Since the start versus since the last collection |
| Exemplar | Links a metric point to a trace |
| Logs API | For bridges. Only the logger name is required, and every `emit` field is optional |
| Severity numbers | TRACE 1-4, DEBUG 5-8, INFO 9-12, WARN 13-16, ERROR 17-20, FATAL 21-24 |
| Log with trace ID all zeros | No tracer configured or no active span |
| "Logs must be JSON to be OpenTelemetry logs" | False. JSON is recommended at the source, not required |

**My Doubts**

> **What is the TracerProvider?**
> *It's where the tracing SDK is configured and the factory of tracers, holding the resource, processors, exporters, and sampler. The application creates and configures one, and libraries only ask it for tracers.*

> **What's the difference between zero-code, library-based, and manual instrumentation?**
> *Manual means you write the spans. Library-based means the library, such as Flask or requests, already has instrumentation and you turn it on. Zero-code means an agent instruments everything without touching the code. From manual to zero-code, coverage grows and control shrinks.*

> **Is `MeterProvider → Meter → Instrument` a chain of functions?**
> *No. It's a hierarchy of objects. The provider creates meters, one per scope, and a meter creates instruments.*

> **Is the exporter part of the code?**
> *In the SDK, yes. It's an object, or it's configured by environment variables. In the Collector, an exporter is a YAML section.*

> **Does everything have to be JSON to be an OpenTelemetry log?**
> *No. There are three layers. The source can use any format, with JSON recommended, the data model is the abstract log record, and the transport is OTLP, usually Protobuf.*

> **If my application writes logs to a file, does the file already have the trace ID?**
> *Not by itself. The SDK attaches the trace and span IDs on the way from the SDK to the Collector, not to the line written on disk. For the file to have the ID, you add the field to the logger's format, with log correlation in Python's `logging` or the MDC in Log4j and Logback.*

> **Can the Collector find the trace ID of a plain-text log?**
> *No. It only extracts what's already written in the line. If the field wasn't written, there's nothing to take it from.*

> **Should the application send logs straight to the Collector or write them to a file?**
> *Both are valid. From the SDK to the Collector over OTLP, the SDK attaches the trace ID by itself, but if the Collector goes down, data beyond the buffer can be lost. With a file and the `filelog` receiver, the log stays on disk if the pipeline goes down, but you have to write the trace ID in the format.*

> **If I use OpenTelemetry, does `/metrics` go away?**
> *No. There are two paths. With pull, a Prometheus exporter in the SDK exposes `/metrics` and Prometheus scrapes it. With push, the SDK sends OTLP to the Collector, which delivers it to the backend.*

> **Why does the trace ID show up as zeros in the log?**
> *Because there was no configured tracer or no active span when the log was written. A `LoggingHandler` plus a `TracerProvider`, with the log written inside a span, fixes it.*

(otca-collector)=
## The OpenTelemetry Collector (26%)

> *One YAML Pipeline Sits Between Applications and Backends*

The [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) is a separate program, a binary or a container, that receives, processes, and exports telemetry, configured in one YAML file with no code. It decouples applications from backends, so changing a backend means changing an exporter, with no application redeploy. It also centralizes sampling, redaction, routing, enrichment, and credentials, and accepts OTLP, Jaeger, Zipkin, Prometheus, and more.

A pipeline is built from **receivers** (input), **processors** (changes), and **exporters** (output). A **connector** is the exporter of one pipeline and the receiver of another, and an **extension** runs outside the pipelines, such as the health check. Declaring a component doesn't activate it, and only what [`service`](https://opentelemetry.io/docs/collector/configuration/#service) lists runs.

Let's see a complete configuration.

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317                         # OTLP over gRPC
      http:
        endpoint: 0.0.0.0:4318                         # OTLP over HTTP
  otlp/legacy:                                         # a second instance of otlp, on its own port
    protocols:
      http:
        endpoint: 0.0.0.0:4319
  filelog:                                             # contrib distribution only
    include: [/var/log/nginx/access.log]
    operators:
      - type: json_parser                              # regex_parser for plain text

processors:
  memory_limiter:                                      # first, protects the whole process
    check_interval: 1s
    limit_mib: 512
  k8sattributes: {}                                    # adds pod and namespace, needs RBAC
  batch: {}                                            # last, sends after 200ms or 8192 items

exporters:
  otlp/tempo:                                          # OTLP over gRPC
    endpoint: ${env:TEMPO_ENDPOINT:-tempo:4317}        # environment variable with a default
    sending_queue:
      queue_size: 1000                                 # the default, in memory
    retry_on_failure:
      max_elapsed_time: 300s                           # the default, then the data is dropped
  otlphttp/loki:                                       # OTLP over HTTP, when gRPC is blocked
    endpoint: http://loki:3100/otlp
  prometheus:
    endpoint: 0.0.0.0:8889                             # exposes metrics to be scraped (pull)
  debug: {}                                            # prints telemetry to the Collector's logs

connectors:
  spanmetrics: {}                                      # turns spans into RED metrics

extensions:
  health_check:
    endpoint: 0.0.0.0:13133                            # localhost:13133 by default

service:
  extensions: [health_check]                           # declared above, enabled here, outside the pipelines
  pipelines:
    traces:
      receivers: [otlp, otlp/legacy]                   # fan-in
      processors: [memory_limiter, k8sattributes, batch]
      exporters: [otlp/tempo, spanmetrics]             # fan-out, with the connector as an exporter
    metrics:
      receivers: [otlp, spanmetrics]                   # the connector as a receiver
      processors: [memory_limiter, batch]
      exporters: [prometheus]
    logs:
      receivers: [otlp, filelog]
      processors: [memory_limiter, k8sattributes, batch]
      exporters: [otlphttp/loki, debug]
```

The Collector comes in [distributions](https://opentelemetry.io/docs/collector/distributions/). **Core** is minimal and stable, **contrib** has the community components, such as `filelog`, `kafka`, and `k8sattributes`, and a **custom** one is built with the [OpenTelemetry Collector Builder](https://opentelemetry.io/docs/collector/custom-collector/) (`ocb`) from a YAML manifest. Components go from development to alpha, beta, and stable, and only stable belongs in production. Feature gates turn on experimental features.

Processors run in the order of the list. The usual order is `memory_limiter`, then enrichment, then sampling, then `batch`. [`memory_limiter`](https://github.com/open-telemetry/opentelemetry-collector/blob/main/processor/memorylimiterprocessor/README.md) watches the memory of the whole process and refuses new data over its limit, and [`batch`](https://github.com/open-telemetry/opentelemetry-collector/blob/main/processor/batchprocessor/README.md) sends on timeout or size, whichever comes first. `filter` drops what matches, and `transform` changes data with OTTL.

Each exporter has its own [`sending_queue`, `retry_on_failure`, and `timeout`](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md), so one backend going down doesn't stop the others. The queue lives in memory by default and on disk with the `file_storage` extension. When the queue fills or the retries pass `max_elapsed_time`, the data is dropped, since delivery is best effort. Credentials come from environment variables or an auth extension, never from plain YAML.

**[OTTL](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/pkg/ottl/README.md)** (OpenTelemetry Transformation Language) is the rule language of `transform`, `filter`, `tail_sampling`, and the `routing` connector. Statements run in a context, such as `resource`, `scope`, `span`, `spanevent`, `metric`, `datapoint`, or `log`. In the [`transform`](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/transformprocessor/README.md) processor, `error_mode` is `ignore` by default.

```yaml
processors:
  transform:
    error_mode: ignore                                 # the default, propagate stops, silent doesn't log
    trace_statements:                                  # metric_statements and log_statements too
      - context: span
        statements:
          - set(attributes["env"], "prod") where resource.attributes["k8s.namespace.name"] == "shop"
          - delete_key(attributes, "user.email")       # redaction
  filter:
    traces:
      span:
        - attributes["http.route"] == "/health"        # drops what matches
```

**Head sampling** in the Collector is [`probabilistic_sampler`](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/probabilisticsamplerprocessor/README.md), a fixed percentage decided by a hash of the trace ID, cheap but blind to errors and latency. **Tail sampling** is [`tail_sampling`](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md), which waits `decision_wait` (30s by default) for the whole trace and applies policies such as status code, latency, and rate limiting, at the cost of memory. Combined, head sampling cuts the base volume and tail sampling keeps errors and slow traces.

Tail sampling needs every span of a trace in the same Collector. So a first, stateless layer routes by `traceID` with the [load balancing exporter](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/exporter/loadbalancingexporter/README.md) to a second layer in a StatefulSet. That exporter routes by `traceID` by default for traces and by `service` for metrics, finds targets with a `static`, `dns`, or `k8s` resolver, and gives each target its own OTLP exporter and queue.

Connectors join pipelines. [`spanmetrics`](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/connector/spanmetricsconnector/README.md) turns spans into RED metrics with exemplars, `servicegraph` builds the service map, and `routing` sends data to pipelines by OTTL conditions, where overlapping rules duplicate data. `count`, `sum`, and `forward` count, add, or pass data along.

The Collector runs as an **[agent](https://opentelemetry.io/docs/collector/deploy/agent/)**, a sidecar per pod or a DaemonSet per node, or as a **[gateway](https://opentelemetry.io/docs/collector/deploy/gateway/)**, a stateless central Deployment behind a Service. The common setup is hybrid, with agents enriching and batching and the gateway doing tail sampling, redaction, routing, and delivery. Node receivers such as `kubeletstats` go in a DaemonSet, and cluster receivers such as `k8s_cluster` and `k8sobjects` in a single replica, so nothing is collected twice.

The **[OpenTelemetry Operator](https://opentelemetry.io/docs/platforms/kubernetes/operator/)** manages two CRDs. `OpenTelemetryCollector` creates a Collector with a `mode` of `deployment` (the default), `daemonset`, `statefulset`, or `sidecar`, and `Instrumentation` defines auto-instrumentation. Its webhook needs certificates, from cert-manager by default. The Target Allocator splits Prometheus targets between Collectors so none is scraped twice.

[Injection](https://opentelemetry.io/docs/platforms/kubernetes/operator/automatic/) comes from an annotation on the pod template or the namespace, such as `instrumentation.opentelemetry.io/inject-java: "true"`, with `true`, an `Instrumentation` name, `namespace/name`, or `false`. When a pod is created, the API server calls the Operator's webhook, which adds an init container with the agent and environment variables pointing to the Collector. It supports Java, .NET, Node.js, Python, and Go.

**Draw It For Me**

```{animation} /_static/2026/2026-12-19/otca-revision-collector/
Animated revision of the OpenTelemetry Collector domain, with the sources on the left, the Collector pipeline in the middle, the backends on the right, and a box with what to remember below. The Collector sits between apps and backends as a separate program, configured in YAML with no code. Receivers take OTLP on 4317 and 4318 and files with filelog. otlp/legacy is a second instance. Processors run in list order, with memory_limiter first, enrichment next, and batch last. Each exporter has its own queue and retry, so a backend that is down doesn't stop the others. The spanmetrics connector exports from the traces pipeline and receives in the metrics one. Only what service lists runs. Extensions such as health_check stay outside the pipelines. OTTL rules in transform and filter change and drop data, with error_mode ignore by default. Tail sampling waits for the whole trace, so a load balancer sends each trace ID to one Collector. Agents run as a sidecar or DaemonSet, and a gateway Deployment behind a Service does the final work. The Operator creates Collectors from a CRD and injects agents with a webhook, set by an annotation.
```

**Key Takeaways**

- The Collector is a separate program, configured in YAML, that decouples applications from backends.
- Only the components listed in `service` run, and extensions sit outside the pipelines.
- Processors run in list order, from `memory_limiter` first to `batch` last.
- Each exporter has its own queue and retry, and data is dropped once they run out.
- Tail sampling needs every span of a trace in one Collector, routed by trace ID with the load balancing exporter.
- The Operator creates Collectors from a CRD and injects auto-instrumentation through a webhook.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| "The Collector is a library in the application" | False. It's a separate program, configured in YAML |
| Declared but not in `service` | It doesn't run |
| Extension | Outside the pipelines, enabled in `service.extensions` |
| Connector | The exporter of one pipeline and the receiver of another |
| `otlp/app` and `otlp/legacy` | Two instances of one component, each on its own port |
| Fan-in and fan-out | Many receivers into one pipeline. One pipeline into many exporters |
| Core, contrib, custom | Minimal and stable. Community components. Built with `ocb` from a manifest |
| `filelog` | Contrib distribution |
| Validate a configuration | `otelcol validate --config=config.yaml` |
| Configuration from files and variables | `${file:...}` and `${env:VAR:-default}` |
| Processor order | `memory_limiter`, enrichment, sampling, `batch` |
| `memory_limiter` | Limits the memory of the whole process and refuses new data over the limit |
| `batch` defaults | `timeout` 200ms and `send_batch_size` 8192, whichever comes first |
| `filter` | Drops what matches |
| Exporter resilience | `sending_queue`, `retry_on_failure`, and `timeout`, per exporter |
| Queue on disk | `sending_queue.storage` with the `file_storage` extension |
| Queue full or retries exhausted | The data is dropped |
| `otlp` versus `otlphttp` | gRPC on 4317. HTTP on 4318, for when gRPC is blocked |
| `prometheus` versus `prometheusremotewrite` | Exposes an endpoint to be scraped (pull). Pushes to the backend |
| `debug` exporter | Replaced `logging`. Jaeger receives OTLP, and the old `jaeger` exporter is gone |
| OTTL contexts | Traces use `span` and `spanevent`, metrics `metric` and `datapoint`, logs `log`, plus `resource` and `scope` |
| `error_mode` | `ignore` (the default in `transform`), `silent`, or `propagate` |
| Head versus tail sampling | `probabilistic_sampler` by trace ID hash. `tail_sampling` waits for the whole trace |
| `decision_wait` | 30s by default. Late spans miss the decision |
| Tail sampling at scale | Load balancing exporter by `traceID`, then a StatefulSet |
| Load balancing routing keys | `traceID` (traces default), `service` (metrics default), `resource`, `metric`, `streamID`, `attributes` |
| `spanmetrics` | RED metrics from spans, with exemplars |
| Node receivers versus cluster receivers | `kubeletstats` in a DaemonSet. `k8s_cluster` and `k8sobjects` in one replica |
| `k8sattributes` | Needs a Role or ClusterRole to read pods, namespaces, and nodes |
| Agent versus gateway | Sidecar or DaemonSet next to the app. Central Deployment behind a Service |
| Operator CRDs | `OpenTelemetryCollector` and `Instrumentation` |
| Collector `mode` | `deployment` (default), `daemonset`, `statefulset`, `sidecar` |
| Operator prerequisite | cert-manager, for the webhook certificates |
| Injection annotation | `instrumentation.opentelemetry.io/inject-<language>: "true"` on the pod template or namespace |
| Target Allocator | Splits Prometheus targets so none is scraped twice |

**My Doubts**

> **Is the Collector an agent? Do I need to write code?**
> *It's a separate program, like Fluent Bit, configured in YAML with no code. It can run as an agent, next to the application on each VM, node, or pod, or as a central gateway.*

> **The Nginx log has no trace ID. Why send it through the Collector?**
> *To unify the path and format of every source, to enrich it with host, pod, and namespace, and to transform it, parsing fields and redacting sensitive data. If Nginx writes the `traceparent` in its log, the Collector extracts it and fills the trace ID. Infrastructure logs such as Nginx only come in through the Collector, since there's no SDK there.*

> **Who parses the Nginx log?**
> *You do, in the `filelog` receiver configuration. For JSON, one operator parses it and new fields become attributes. For plain text, a regex.*

> **I could send logs to OpenSearch with Fluent Bit. What does the Collector add?**
> *For logs alone, Fluent Bit does the job. The Collector pays off when you already use OpenTelemetry for traces and metrics, with one place for the three signals, the same configuration and enrichment, and a backend change that only touches an exporter. Fluent Bit also speaks OTLP, but you map to the OpenTelemetry format by hand, while the Collector's native format is already OpenTelemetry. For the exam, the answer is the Collector.*

> **How do I name two different HTTP receivers?**
> *With a slash and a name, `otlp/app` and `otlp/legacy`, on different ports, using the full names in the pipelines. The name doesn't show up in the data, so to know the source in the backend, add an attribute with the `attributes` or `resource` processor.*

> **How do I enrich the logs?**
> *With processors in the YAML, such as `resourcedetection`, `k8sattributes`, `attributes`, and `transform`, between the receiver and the exporter. No code.*

> **Where does `extensions` go in the YAML?**
> *In two places. It's declared under the top-level `extensions:` and enabled under `service.extensions`, next to `pipelines`, not inside it.*

> **Why does sampling come before batch?**
> *To avoid wasted work, since a batch built first groups items that the sampler then drops. Order matters for the data itself with `resource` and `attributes`, which come early because a later sampler or filter can decide on those attributes.*

> **What happens if one of two backends is down?**
> *Each exporter has its own queue and retry. The failing one holds the data in its queue and retries with backoff until it passes `max_elapsed_time` or the queue fills, and the other keeps working. The default queue lives in memory and is lost on restart, and `file_storage` in `sending_queue.storage` makes it durable.*

> **Is `memory_limiter` a processor that enriches data?**
> *No. A processor is any step in the middle of the pipeline. Some change the content and others the flow. `memory_limiter` watches the memory of the whole process and, over the limit, refuses new data (backpressure) and forces garbage collection.*

> **Why does the `deployment` mode exist? Does it inject instrumentation?**
> *It injects nothing. In any mode, the Collector only receives, processes, and exports. The `deployment` mode is the central gateway, for tail sampling, redaction, routing, and the final export. The Operator injects instrumentation, through its webhook.*

> **How does injection work? Is the Operator the deployment?**
> *They're two different Deployments. The Operator is the manager and owns the webhook, and the Collector is the worker, created by the Operator from the CRD. When a pod is created, Kubernetes calls the Operator's webhook, which rewrites the manifest with an init container holding the agent and environment variables pointing to the Collector. The Operator doesn't run the application, and cert-manager provides the webhook's HTTPS certificates.*

> **What is the gateway?**
> *A central, stateless Collector, with several replicas behind a Service that balances the load. Applications, DaemonSets, and sidecars send to it, and it exports to the backend.*

> **Does `k8sattributes` need a Role?**
> *Yes. The Collector's ServiceAccount needs a Role or ClusterRole to read pods, nodes, and namespaces. Without it, telemetry goes out with no pod or namespace.*

> **Is this sampling done in the Collector to protect the backend?**
> *Yes. It cuts the volume and cost that reach the backend, with head sampling cutting blindly and tail sampling keeping errors and slow traces. The price is a Collector sized for it, in memory, CPU, and delay.*

(otca-debugging)=
## Maintaining and Debugging Observability Pipelines (10%)

> *Internal Metrics Show Where the Pipeline Breaks*

Debugging a pipeline is reading the Collector's own telemetry. Its [internal logs and metrics](https://opentelemetry.io/docs/collector/internal-telemetry/) show whether it started and where data stops, the debug exporter shows the data itself, and three extensions, `health_check`, `zpages`, and `pprof`, cover health, live state, and profiling.

The **[debug exporter](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/debugexporter/README.md)** prints the telemetry passing through a pipeline to the Collector's logs, with no backend. Its `verbosity` is `basic` (the default, a summary line), `normal`, or `detailed`, and `sampling_initial` and `sampling_thereafter` limit the volume. It only prints for the pipelines that list it, and `detailed` can leak sensitive data, so it's for tests.

The **internal logs** say what the Collector itself is doing, such as starting, loading pipelines, or failing. They go to stderr at INFO by default, set under `service.telemetry.logs`. Their `level` is independent of the debug exporter's `verbosity`, but the debug output only shows at INFO or DEBUG. Read them with `journalctl`, `docker logs`, or `kubectl logs`, and look for `Everything is ready`.

The **internal metrics** are set under `service.telemetry.metrics.readers`, not as an extension, usually as a Prometheus endpoint on port 8888. Their names follow `otelcol_<component>_<action>_<signal>`, such as `otelcol_receiver_accepted_spans`, `otelcol_processor_refused_spans` for `memory_limiter` refusals, and `otelcol_exporter_send_failed_spans`. A growing exporter queue means backpressure.

```yaml
service:
  telemetry:
    logs:
      level: warn                                      # INFO by default, and at WARN the debug exporter prints nothing
      encoding: json
    metrics:
      readers:
        - pull:
            exporter:
              prometheus:
                host: 0.0.0.0
                port: 8888                             # the old metrics.address setting is gone
  extensions: [health_check, zpages, pprof]            # each one also declared under extensions:
```

Three extensions help diagnose the Collector. **[health_check](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/extension/healthcheckextension/README.md)** (13133) answers 200 OK with a JSON status for liveness and readiness probes. **[zpages](https://github.com/open-telemetry/opentelemetry-collector/blob/main/extension/zpagesextension/README.md)** (55679) serves live pages under `/debug/`, such as `servicez`, `pipelinez`, `extensionz`, `featurez`, and `tracez`. **[pprof](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/extension/pprofextension/README.md)** (1777) is Go's profiler for CPU and memory.

All three listen on localhost by default, so in Docker or Kubernetes you set the endpoint to `0.0.0.0` and publish the port, but never to an untrusted network. In a `pprof` flame graph, the wide blocks are the hot spots. Day to day, metrics, the health check, and zPages are enough, and `pprof` is for a performance investigation.

[Scaling](https://opentelemetry.io/docs/collector/scaling/) depends on state. Stateless Collectors become identical replicas behind a load balancer. Prometheus scrapers need the Target Allocator to split targets, or every replica scrapes them all. Tail sampling needs consistent routing by trace ID to a StatefulSet. Scale only the signal that is overloaded.

The internal metrics point to the action.

| Symptom | Metric | Action |
| --- | --- | --- |
| Spans refused by `memory_limiter` | `otelcol_processor_refused_spans` | More memory or replicas, and tune `memory_limiter` |
| Exporter queue keeps growing | `otelcol_exporter_queue_size`<br>`otelcol_exporter_queue_capacity` | A larger queue, tuned timeout and retry, more replicas |
| Queue full | `otelcol_exporter_enqueue_failed_spans` | Data is being dropped, so add queue room or replicas |
| Failed sends | `otelcol_exporter_send_failed_spans` | Check the backend and the network |
| High exporter latency | Export duration | Fix or scale the backend, since scaling the Collector only adds pressure |

**Draw It For Me**

```{animation} /_static/2026/2026-12-19/otca-revision-debugging/
Animated revision of the Maintaining and Debugging Observability Pipelines domain, with the Collector and its diagnostic tools on the left, what reads them on the right, and a box with what to remember below. The debug exporter prints the data passing through a pipeline to the Collector's logs. Internal logs show what the Collector itself does, at INFO on stderr, apart from the verbosity. Internal metrics live in service.telemetry, not an extension, and Prometheus scrapes them on 8888. Spans refused by memory_limiter show up in otelcol_processor_refused_spans. Failed sends and a growing queue point to the exporter side, and a full queue drops data. health_check on 13133 answers the kubelet's liveness and readiness probes with 200 OK. zPages on 55679 shows the live state, and pprof on 1777 profiles CPU and memory. High exporter latency is the backend or network, and scaling the Collector only adds pressure.
```

**Key Takeaways**

- The debug exporter shows the data, and the internal logs show what the Collector is doing.
- Internal metrics are configured in `service.telemetry.metrics`, not as an extension, and are exposed on port 8888.
- Refused spans point to `memory_limiter`, and failed sends point to the backend or the network.
- `health_check`, `zpages`, and `pprof` are extensions, listening on 13133, 55679, and 1777.
- High exporter latency is a backend or network problem, and scaling the Collector doesn't fix it.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Debug exporter `verbosity` | `basic` (default), `normal`, `detailed` |
| Debug exporter in production | No. `detailed` can leak data and adds volume |
| Default internal log level | INFO, to stderr |
| `level` versus `verbosity` | The Collector's own logs versus how much data the debug exporter prints |
| "Internal metrics are an extension" | False. They're set in `service.telemetry.metrics`. `health_check`, `zpages`, and `pprof` are extensions |
| Internal metrics port | 8888 |
| Spans refused by memory pressure | `otelcol_processor_refused_spans` |
| Failed sends | `otelcol_exporter_send_failed_spans` |
| Queue full | `otelcol_exporter_enqueue_failed_spans` |
| Metric names in Prometheus | Counters get the `_total` suffix, such as `otelcol_receiver_accepted_spans_total` |
| `health_check` | 13133. Liveness and readiness probes |
| zPages | 55679. Live pages under `/debug/`, such as `pipelinez` and `tracez`. Not a metrics endpoint |
| `pprof` | 1777. Go's CPU and memory profiler |
| Default extension endpoints | `localhost`. Set `0.0.0.0` to reach them from outside a container |
| Debug order | Receivers, then exporter failures, then the queue and processors, then CPU and memory |
| High exporter latency | The backend or the network. Don't scale the Collector |
| Duplicated Prometheus metrics after scaling | Use the Target Allocator |
| Common configuration errors | Component not in `service`, wrong processor order, port conflicts, YAML indentation |

**My Doubts**

> **What's the difference between the debug exporter and the internal logs?**
> *The debug exporter shows the telemetry passing through, such as spans, metrics, and logs. The internal logs show what the Collector is doing, such as whether it started, loaded the pipeline, or hit errors. Each has its own setting, `verbosity` and `telemetry.logs.level`.*

> **When do I use each diagnostic tool?**
> *Metrics show where the problem is, internal logs why the Collector failed to start or send, zPages the live state, the health check whether it's alive for the orchestrator, and `pprof` a performance bottleneck.*

> **When doesn't scaling the Collector help?**
> *When the high latency is in the exporter, because the bottleneck is the backend or the network. Scaling the Collector only adds pressure and more failures, so fix or scale the backend first.*

(otca-ports)=
## Extra: OpenTelemetry Ports Cheatsheet

The default ports the exam asks about:

| Port | What listens |
| --- | --- |
| 4317 | OTLP over gRPC |
| 4318 | OTLP over HTTP (`/v1/traces`, `/v1/metrics`, `/v1/logs`) |
| 8888 | Collector internal metrics |
| 13133 | `health_check` extension |
| 55679 | `zpages` extension |
| 1777 | `pprof` extension |
| 9411 | Zipkin receiver |
| 14250<br>14268<br>6831<br>6832 | Jaeger receiver, gRPC, Thrift over HTTP, compact Thrift (UDP), binary Thrift (UDP) |
| 55678 | OpenCensus receiver |

(otca-defaults)=
## Extra: OpenTelemetry Defaults Cheatsheet

The SDK defaults, from the [environment variable specification](https://opentelemetry.io/docs/specs/otel/configuration/sdk-environment-variables/):

| Variable | Default |
| --- | --- |
| `OTEL_SERVICE_NAME` | None. It wins over `service.name` in `OTEL_RESOURCE_ATTRIBUTES` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | `http://localhost:4317` for gRPC, `http://localhost:4318` for HTTP |
| `OTEL_EXPORTER_OTLP_PROTOCOL` | `http/protobuf` recommended, though some SDKs keep `grpc` |
| `OTEL_EXPORTER_OTLP_TIMEOUT` | 10s |
| `OTEL_TRACES_SAMPLER` | `parentbased_always_on` |
| `OTEL_TRACES_SAMPLER_ARG` | The ratio for `traceidratio` samplers, such as `0.25` |
| `OTEL_PROPAGATORS` | `tracecontext,baggage` |
| `OTEL_BSP_*` (spans) | 5s delay, 30s export timeout, 2048 queue, 512 batch |
| `OTEL_BLRP_*` (logs) | 1s delay, 30s export timeout, 2048 queue, 512 batch |
| `OTEL_METRIC_EXPORT_INTERVAL` | 60s |

The Collector defaults:

| Setting | Default |
| --- | --- |
| [`batch`](https://github.com/open-telemetry/opentelemetry-collector/blob/main/processor/batchprocessor/README.md) | `timeout` 200ms, `send_batch_size` 8192 |
| [Exporter `timeout`](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md) | 5s |
| [`retry_on_failure`](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md) | `initial_interval` 5s, `max_interval` 30s, `max_elapsed_time` 300s |
| [`sending_queue`](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md) | In memory, `queue_size` 1000, `num_consumers` 10 |
| [`memory_limiter`](https://github.com/open-telemetry/opentelemetry-collector/blob/main/processor/memorylimiterprocessor/README.md) | `check_interval` has no default (1s recommended), `spike_limit_mib` 20% of `limit_mib` |
| [`tail_sampling`](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md) | `decision_wait` 30s, `num_traces` 50000 |
| [`debug` exporter](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/debugexporter/README.md) | `verbosity: basic`, `sampling_initial` 2, `sampling_thereafter` 1 |
| [Internal logs](https://opentelemetry.io/docs/collector/internal-telemetry/) | INFO, to stderr |

(otca-cli-cheatsheet)=
## Extra: OpenTelemetry CLI Cheatsheet

On the Collector host and in the cluster:

```bash
otelcol-contrib validate --config=config.yaml                  # checks the YAML before starting
otelcol-contrib --config=config.yaml --feature-gates=<gate>    # turns on an experimental feature
ocb --config=builder-config.yaml                               # builds a custom distribution
docker run -p 4317:4317 -p 4318:4318 -p 13133:13133 \
  -v ./config.yaml:/etc/otelcol-contrib/config.yaml \
  otel/opentelemetry-collector-contrib                         # contrib image, the core one has no -contrib
journalctl -u otelcol-contrib -f                               # internal logs on a host
docker logs -f <container>                                     # internal logs in Docker
kubectl logs -f deploy/<collector>                             # internal logs in Kubernetes
curl -s localhost:8888/metrics | grep otelcol_exporter         # internal metrics
curl -s localhost:13133/                                       # health check, 200 OK and a JSON status
curl -s localhost:55679/debug/pipelinez                        # zPages, the running pipelines
go tool pprof http://localhost:1777/debug/pprof/profile?seconds=30  # CPU profile

opentelemetry-bootstrap -a install                             # installs Python instrumentation libraries
opentelemetry-instrument python app.py                         # Python zero-code
java -javaagent:opentelemetry-javaagent.jar -jar app.jar       # Java zero-code
```

## References

- [OpenTelemetry Certified Associate (OTCA) (Linux Foundation)](https://training.linuxfoundation.org/certification/opentelemetry-certified-associate-otca/)
- [Prep Course OpenTelemetry Certified Associate (OTCA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Main Components of OpenTelemetry (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-Core-Concepts/Main-Components-of-OpenTelemetry/page)
- [Semantic Conventions (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-Core-Concepts/Semantic-Conventions/page)
- [Schema Fundamentals (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Transforming-Telemetry-Pipeline-Processing/Schema-Fundamentals/page)
- [Schema Translation Rules by Signal Type (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Transforming-Telemetry-Pipeline-Processing/Schema-Translation-Rules-by-Signal-Type/page)
- [Cardinality (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Metrics-Data-Model/Cardinality/page)
- [SLIs and SLOs With OpenTelemetry (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Extended-Topics/SLIs-and-SLOs-With-OpenTelemetry/page)
- [OpenTelemetry Client Architecture (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-Core-Concepts/OpenTelemetry-Client-Architecture/page)
- [Context Propagation (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Span-Anatomy-and-Context-Propagation/Context-Propagation/page)
- [OpenTelemetry Instrumentation Approaches (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Instrumentation/OpenTelemetry-Instrumentation-Approaches/page)
- [Span Sampling (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Instrumentation/Span-Sampling/page)
- [Metrics API and SDK (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Recording-Measurements/Metrics-API-and-SDK/page)
- [Aggregation and Histogram (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Metrics-Data-Model/Aggregation-and-Histogram/page)
- [Logs API (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Logs/Logs-API/page)
- [Demo Integrating Traces With Logs (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Logs/Demo-Integrating-Traces-With-Logs/page)
- [OTel Collector Anatomy (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OTel-Collector-Foundations/OTel-Collector-Anatomy/page)
- [OTel Collector Distributions (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OTel-Collector-Foundations/OTel-Collector-Distributions/page)
- [Service and Pipelines Explained (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OTel-Collector-Core-Components/Service-and-Pipelines-Explained/page)
- [OpenTelemetry Collector Processors (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OTel-Collector-Core-Components/OpenTelemetry-Collector-Processors/page)
- [OTel Col OTLP Exporter and Resiliency (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OTel-Collector-Core-Components/OTel-Col-OTLP-Exporter-and-Resiliency/page)
- [OTel Col Load Balancing Exporter (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OTel-Collector-Core-Components/OTel-Col-Load-Balancing-Exporter/page)
- [OTel Col Connectors (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OTel-Collector-Core-Components/OTel-Col-Connectors/page)
- [OTTL Basics (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Transforming-Telemetry-Pipeline-Processing/OTTL-Basics/page)
- [Tail Sampling (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/Transforming-Telemetry-Pipeline-Processing/Tail-Sampling/page)
- [OpenTelemetry Collector Deployment Modes in Kubernetes (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-in-Kubernetes/OpenTelemetry-Collector-Deployment-Modes-in-Kubernetes/page)
- [Auto Instrumentation Using the OpenTelemetry Operator (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-in-Kubernetes/Auto-Instrumentation-Using-the-OpenTelemetry-Operator/page)
- [Debug Exporter (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-Collector-Debugging-Operations-and-Scaling/Debug-Exporter/page)
- [Internal Metrics of the Collector (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-Collector-Debugging-Operations-and-Scaling/Internal-Metrics-of-the-Collector/page)
- [Scaling the OpenTelemetry Collector (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-Collector-Debugging-Operations-and-Scaling/Scaling-the-OpenTelemetry-Collector/page)
- [Signals (OpenTelemetry)](https://opentelemetry.io/docs/concepts/signals/)
- [Schemas (OpenTelemetry)](https://opentelemetry.io/docs/specs/otel/schemas/)
- [Semantic Conventions (OpenTelemetry)](https://opentelemetry.io/docs/concepts/semantic-conventions/)
- [OTLP Specification (OpenTelemetry)](https://opentelemetry.io/docs/specs/otlp/)
- [Context Propagation (OpenTelemetry)](https://opentelemetry.io/docs/concepts/context-propagation/)
- [Trace Context (W3C)](https://www.w3.org/TR/trace-context/)
- [Tracing SDK (OpenTelemetry)](https://opentelemetry.io/docs/specs/otel/trace/sdk/)
- [Metrics Data Model (OpenTelemetry)](https://opentelemetry.io/docs/specs/otel/metrics/data-model/)
- [Logs Data Model (OpenTelemetry)](https://opentelemetry.io/docs/specs/otel/logs/data-model/)
- [Environment Variable Specification (OpenTelemetry)](https://opentelemetry.io/docs/specs/otel/configuration/sdk-environment-variables/)
- [Collector Configuration (OpenTelemetry)](https://opentelemetry.io/docs/collector/configuration/)
- [Collector Internal Telemetry (OpenTelemetry)](https://opentelemetry.io/docs/collector/internal-telemetry/)
- [Scaling the Collector (OpenTelemetry)](https://opentelemetry.io/docs/collector/scaling/)
- [OpenTelemetry Operator for Kubernetes (OpenTelemetry)](https://opentelemetry.io/docs/platforms/kubernetes/operator/)
- [Exporter Helper (OpenTelemetry Collector GitHub)](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/exporterhelper/README.md)
- [Batch Processor (OpenTelemetry Collector GitHub)](https://github.com/open-telemetry/opentelemetry-collector/blob/main/processor/batchprocessor/README.md)
- [Memory Limiter Processor (OpenTelemetry Collector GitHub)](https://github.com/open-telemetry/opentelemetry-collector/blob/main/processor/memorylimiterprocessor/README.md)
- [Tail Sampling Processor (OpenTelemetry Collector Contrib GitHub)](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md)
- [Load Balancing Exporter (OpenTelemetry Collector Contrib GitHub)](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/exporter/loadbalancingexporter/README.md)
- [OTTL (OpenTelemetry Collector Contrib GitHub)](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/pkg/ottl/README.md)
- [Debug Exporter (OpenTelemetry Collector GitHub)](https://github.com/open-telemetry/opentelemetry-collector/blob/main/exporter/debugexporter/README.md)
- [Health Check Extension (OpenTelemetry Collector Contrib GitHub)](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/extension/healthcheckextension/README.md)
- [zPages Extension (OpenTelemetry Collector GitHub)](https://github.com/open-telemetry/opentelemetry-collector/blob/main/extension/zpagesextension/README.md)
- [pprof Extension (OpenTelemetry Collector Contrib GitHub)](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/extension/pprofextension/README.md)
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
      "headline": "OTCA Revision: The OpenTelemetry Certified Associate Exam, Domain by Domain",
      "description": "My revision notes for the OpenTelemetry Certified Associate (OTCA) exam, which I passed with 87%, one section per domain, from observability fundamentals to the Collector, with exam cues and the questions I asked.",
      "datePublished": "2026-12-19",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-19-otca-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-19-otca-revision/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-19/otca-revision-collector/step-1.webp",
      "keywords": ["OpenTelemetry", "OTCA", "OpenTelemetry Certified Associate", "OpenTelemetry Collector", "Observability"],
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
        {"@type": "ListItem", "position": 3, "name": "OTCA Revision: The OpenTelemetry Certified Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
