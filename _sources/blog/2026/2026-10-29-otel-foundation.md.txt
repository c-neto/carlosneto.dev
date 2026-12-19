---
tags: opentelemetry, prometheus, fluent-bit, cncf
date: "2026-10-29"
category: Observability
author: Carlos Neto
title: "OpenTelemetry: A Framework for Decoupling Your Observability"
description: "What OpenTelemetry is and the problem it solves, without the jargon. It standardizes how applications produce, name, and send telemetry, so you can change tools without changing code."
myst:
  html_meta:
    description: "What OpenTelemetry is and the problem it solves, without the jargon. It standardizes how applications produce, name, and send telemetry, so you can change tools without changing code."
og:title: "OpenTelemetry: A Framework for Decoupling Your Observability"
og:description: "What OpenTelemetry is and the problem it solves, without the jargon. It standardizes how applications produce, name, and send telemetry, so you can change tools without changing code."
---

*__Publication Date:__ 2026/10/29*

---

# OpenTelemetry: A Framework for Decoupling Your Observability

This post is my take on what OpenTelemetry is and the problem it solves, explained directly and in my own words.

```{toc}
```

## Not Another Tool, Just a Standard

OpenTelemetry is an observability framework that standardizes how telemetry is instrumented and collected, so you don't depend on the tools and formats of a specific vendor and can integrate with different backends, such as Prometheus, Jaeger, Grafana Mimir, and Datadog.

OpenTelemetry doesn't store data, draw dashboards, or fire alerts, and those jobs stay with the tools you already use. It defines the rules for how data leaves your application and reaches those tools, so any of them can sit on the other end.

## More Than an Interface

In the source code, OpenTelemetry defines the interfaces your application calls to produce telemetry, and that alone removes much of the vendor lock-in. Your code depends on the OpenTelemetry API instead of a vendor library, so changing vendors means changing what sits behind that API, usually just the SDK configuration, while the code stays the same. SQLAlchemy works the same way in Python. Your code talks to SQLAlchemy, and moving from PostgreSQL to MySQL means changing the driver and the connection settings, not the queries. OpenTelemetry goes further, because a common interface alone doesn't make observability standard. It also defines how the data is named and how it travels.

The first standard is how the code produces data. Your application calls the OpenTelemetry API to record a request or count a payment, with the same concepts whether it's written in Python, Java, or Go. Behind that API, the SDK is the engine that decides what to do with the data. Often you don't even write those calls, since there are [ready-made instrumentations](https://opentelemetry.io/docs/concepts/instrumentation/libraries/) for frameworks like FastAPI and Spring Boot, and [agents that instrument an application at runtime](https://opentelemetry.io/docs/zero-code/) without touching its code.

The second is how the data is named. OpenTelemetry has [naming conventions](https://opentelemetry.io/docs/concepts/semantic-conventions/) for common information, so an HTTP request, a database call, or the name of a service is described the same way in every application. A query or a dashboard built for one team's service works for another team's service too, as long as both follow the same version of the conventions.

The third is how the data travels. [OTLP](https://opentelemetry.io/docs/specs/otlp/) is the protocol OpenTelemetry defines for sending telemetry, and Prometheus, Jaeger, Datadog, and most other tools know how to receive it, each one for the signals it handles, such as metrics in Prometheus and traces in Jaeger. Some of them, like Prometheus, need the [OTLP receiver turned on](https://prometheus.io/docs/guides/opentelemetry/) first. The application doesn't need to speak each tool's language, only OTLP.

The [KodeKloud OTCA course](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-Core-Concepts/Standards-and-Specification/page) compares this to USB. Before a common connector, every device needed its own cable, and OpenTelemetry is that common connector for observability data.

```{animation} /_static/2026/2026-10-29/otel-foundation-standards/
Animated diagram of the three standards in OpenTelemetry. The checkout service in Python, payments in Java, and shipping in Go all produce data through the same OTel API. Semantic conventions give their data the same attribute names, such as service.name and http.request.method. OTLP carries the data from all three, and each tool receives the signals it handles, with metrics going to Prometheus, traces to Jaeger, and both to Datadog
```

## Change the Destination, Not the Code

Without OpenTelemetry, each service carries the library of a specific vendor. If fifty services are instrumented with the Datadog library and the company decides to move to another tool, all fifty have to be changed, tested, and deployed again. That's vendor lock-in, and that cost alone can keep a team on a tool it no longer wants.

With OpenTelemetry, the code only speaks the standard, and where the data goes is configuration. Pointing to another tool means changing the address, the credentials, and sometimes a few settings the new tool expects, all in environment variables or a configuration file, and the application code stays the same.

```{animation} /_static/2026/2026-10-29/otel-foundation-destination/
Animated diagram of OpenTelemetry removing vendor lock-in. The application code calls the OTel API, with no vendor library, and the OTel SDK sends OTLP to the backend its configuration points to, starting with Prometheus. Moving to Datadog changes only the endpoint and credentials in the SDK configuration, and the code stays unchanged. Grafana Mimir and New Relic work the same way, because each of them receives OTLP
```

In larger setups, that configuration usually lives in the [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/), an optional service that sits between the applications and the tools. Every application sends its data to the Collector, and the Collector decides what to filter, what to change, and where to forward it. Changing tools, or sending the same data to two of them during a migration, becomes a change in one file.

The Collector is also highly customizable, and it doesn't fix the direction the data takes on the way to a backend. It can [export telemetry to a Kafka topic](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/exporter/kafkaexporter/README.md), and another Collector can [consume it from that topic](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/receiver/kafkareceiver/README.md) and forward it. There's also an [exporter for RabbitMQ](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/exporter/rabbitmqexporter/README.md), still in alpha, although the contrib distribution has no receiver that reads telemetry back from a RabbitMQ queue. The service only speaks OTLP, so whether the data goes straight to a backend, through a queue, or through a chain of Collectors is a pipeline decision that the service never sees.

```{animation} /_static/2026/2026-10-29/otel-foundation-collector/
Animated diagram of the optional OpenTelemetry Collector. The Payments service in Python, Orders in Java, and Gateway in Go send OTLP to the same Collector, which filters by metadata, changes attributes, samples traces, and routes the data to Prometheus as set in collector.yaml. During a migration, adding Datadog to the exporters sends the same data to both backends while the services stay unchanged. The Collector can also export to a Kafka topic, from which a second Collector forwards the data, and the services never see that path
```

I show this in practice in [Vendor Lock-Out: A Hands-On OpenTelemetry Example](/blog/2026/2026-11-18-otel-python-instrumentation.md). A Python service sends its metrics to Prometheus and then to Datadog, and the only thing that changes between the two is the Collector configuration.

## When It's Worth the Trouble

OpenTelemetry pays off when there are many services, written in different languages and owned by different teams, or when the same data has to reach more than one tool. It also doesn't force you to throw away what already works. A log pipeline built on Fluent Bit or Logstash, such as a [Fluent Bit DaemonSet collecting Kubernetes logs](/blog/2025/2025-06-22-kubernetes-logs-simplified.md), can keep running, and Fluent Bit itself [can receive and send OTLP](https://docs.fluentbit.io/manual/data-pipeline/outputs/opentelemetry).

That comes at a cost. There are new concepts to learn, each service needs its SDK or agent configured, and a Collector, if you use one, is one more service to deploy, scale, and monitor.

## Key Takeaways

- OpenTelemetry standardizes how applications produce, name, and send telemetry, and it doesn't store, display, or alert on data.
- The standard goes beyond an interface for the code. It includes naming conventions and OTLP, the protocol that carries the data.
- Prometheus, Jaeger, Datadog, and most observability tools can receive OTLP, each for the signals it handles.
- With the code speaking the standard, changing tools means changing configuration, not the source code.
- The Collector is optional and keeps that configuration in one place, which turns a migration into a change in one file.
- The Collector doesn't fix the path the data takes, and it can pass telemetry through a queue such as Kafka before it reaches a backend.
- The benefits grow with the number of services, languages, teams, and tools, and so does the operational cost.

## References

- [What is OpenTelemetry? (OpenTelemetry)](https://opentelemetry.io/docs/what-is-opentelemetry/)
- [Components (OpenTelemetry)](https://opentelemetry.io/docs/concepts/components/)
- [Semantic Conventions (OpenTelemetry)](https://opentelemetry.io/docs/concepts/semantic-conventions/)
- [OTLP Specification (OpenTelemetry)](https://opentelemetry.io/docs/specs/otlp/)
- [Instrumentation libraries (OpenTelemetry)](https://opentelemetry.io/docs/concepts/instrumentation/libraries/)
- [Zero-code instrumentation (OpenTelemetry)](https://opentelemetry.io/docs/zero-code/)
- [OpenTelemetry Collector (OpenTelemetry)](https://opentelemetry.io/docs/collector/)
- [Kafka Exporter (OpenTelemetry Collector Contrib)](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/exporter/kafkaexporter/README.md)
- [Kafka Receiver (OpenTelemetry Collector Contrib)](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/receiver/kafkareceiver/README.md)
- [RabbitMQ Exporter (OpenTelemetry Collector Contrib)](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/exporter/rabbitmqexporter/README.md)
- [Using Prometheus as your OpenTelemetry backend (Prometheus)](https://prometheus.io/docs/guides/opentelemetry/)
- [OpenTelemetry output plugin (Fluent Bit)](https://docs.fluentbit.io/manual/data-pipeline/outputs/opentelemetry)
- [Standards and Specification (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/OpenTelemetry-Core-Concepts/Standards-and-Specification/page)
- [OpenTelemetry Certified Associate prep course (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/index)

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
      "headline": "OpenTelemetry: A Framework for Decoupling Your Observability",
      "description": "What OpenTelemetry is and the problem it solves, without the jargon. It standardizes how applications produce, name, and send telemetry, so you can change tools without changing code.",
      "datePublished": "2026-10-29",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-10-29-otel-foundation/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-10-29-otel-foundation/",
      "image": "https://carlosneto.dev/_static/2026/2026-10-29/otel-foundation-destination/step-4.webp",
      "keywords": ["OpenTelemetry", "OTLP", "vendor lock-in", "semantic conventions", "OpenTelemetry Collector"],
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
        {"@type": "ListItem", "position": 3, "name": "OpenTelemetry: A Framework for Decoupling Your Observability"}
      ]
    }
  ]
}
</script>
```
