---
tags: ebpf, cilium, kubernetes, certification
date: "2026-12-13"
category: Linux
author: Carlos Neto
title: "eBPF: Superpowers for the Linux Kernel"
description: "What eBPF is and what it is used for, as I learned it while studying for the Cilium CCA exam, from the Verifier and its 1992 origins to the network hooks Cilium uses, ending with why it won't retire iptables and where it doesn't fit."
myst:
  html_meta:
    description: "What eBPF is and what it is used for, as I learned it while studying for the Cilium CCA exam, from the Verifier and its 1992 origins to the network hooks Cilium uses, ending with why it won't retire iptables and where it doesn't fit."
og:title: "eBPF: Superpowers for the Linux Kernel"
og:description: "What eBPF is and what it is used for, as I learned it while studying for the Cilium CCA exam, from the Verifier and its 1992 origins to the network hooks Cilium uses, ending with why it won't retire iptables and where it doesn't fit."
---

*__Publication Date:__ 2026/12/13*

---

# eBPF: Superpowers for the Linux Kernel

This blog post covers what eBPF is and what it is used for, from the Verifier to the network hooks Cilium builds on, ending with why it won't retire iptables and where it doesn't fit.

> I wrote this post studying for the [Cilium Certified Associate (CCA)](https://training.linuxfoundation.org/certification/cilium-certified-associate-cca/), where I got stuck on eBPF. Every Cilium page mentions it, so I kept asking questions, one doubt pulling the next, until it made sense.

## eBPF Runs Small Programs Inside the Kernel When Events Happen

eBPF lets you run your own small programs inside the Linux kernel, without changing the kernel's source code or loading a kernel module ([ebpf.io](https://ebpf.io/what-is-ebpf/)). It is used to see and control what happens on a machine. Cilium filters and redirects network traffic with it, bpftrace traces what processes do, Tetragon enforces security rules, and Parca finds where the CPU spends its time. It is not a network protocol and sends nothing over the network. The "Packet Filter" in its name comes from where it started, and networking is just one of its uses.

Each program waits for an event on the point where it is attached, called a hook, such as a packet arriving, an `open` system call, or a new TCP connection. When the event happens, the program runs for a moment, makes a decision, and finishes. In the animation below, three programs wait on their hooks and react when a packet arrives, a process calls `open`, and a process opens a TCP connection.

```{animation} /_static/2026/2026-12-13/ebpf-basics-hooks/
Animated diagram of eBPF programs in the Linux kernel, attached to a network hook, a syscall hook for open, and a connect hook, below the Cilium, bpftrace, and Tetragon tools in user space. A packet from the network card reaches the network hook, and the program redirects it to a pod and finishes. A process calls open, the tracing program records the call in a BPF map, and bpftrace reads it. A process opens a TCP connection, and Tetragon's program checks it against the policy.
```

You write the program in a restricted subset of C, in Rust with [Aya](https://aya-rs.dev/), or with a higher-level tool such as [bpftrace](https://bpftrace.org/). A compiler such as clang turns it into bytecode, and a loader sends it to the kernel through the [`bpf()` system call](https://man7.org/linux/man-pages/man2/bpf.2.html). The kernel checks it with the [Verifier](https://docs.kernel.org/bpf/verifier.html), the JIT compiler turns it into native machine code, and the program is attached to its hook. BPF maps let it share data with applications in user space. None of this needs a reboot.

## The Verifier Makes eBPF Safer Than a Kernel Module

The Verifier makes sure a program always finishes, can't crash the system, and only touches the memory and kernel functions it is allowed to (more details: [ebpf.io](https://ebpf.io/what-is-ebpf/)). I first thought it was a command I would run to test my program, but it runs on its own inside the `bpf()` call, and not even root can skip it. It rejects an infinite loop and accepts a bounded one, because it has to prove the program ends. It checks safety, not correctness, so a program can pass and still do the wrong thing.

A kernel module could do the same work, but it runs with full privileges and no verification, so a bug can take down the machine, and it often needs a rebuild for each kernel version. eBPF trades that freedom for safety. My own definition is that eBPF is an alternative to kernel modules for extending the kernel with small, safe programs, approved by the Verifier and triggered by kernel events. The next animation follows a program from the compiler to its hook, first with an infinite loop that the Verifier rejects and then with a bounded loop that it accepts, and then shows a kernel module skipping all of it.

```{animation} /_static/2026/2026-12-13/ebpf-basics-verifier/
Animated diagram of loading an eBPF program. In user space, clang turns the program into bytecode and a loader sends it to the kernel with bpf(). The Verifier rejects a program with an infinite loop. A program with a bounded loop passes the three checks, always finishes, memory in bounds, and allowed functions only, then the JIT compiles it and it attaches to its hook. A kernel module goes straight into the kernel with full privileges and no verification, and the kernel turns red because a bug in it can take down the machine.
```

## eBPF Outgrew Packet Filtering

BPF, the Berkeley Packet Filter, comes from a [1992 paper](https://www.tcpdump.org/papers/bpf-usenix93.pdf) by Steven McCanne and Van Jacobson and was made to filter packets for capture tools like tcpdump. That is why [ebpf.io](https://ebpf.io/what-is-ebpf/) says the name "no longer makes sense" today. According to the [bcc table of BPF features by kernel version](https://github.com/iovisor/bcc/blob/master/docs/kernel-versions.md), Linux 3.18 added the `bpf()` system call and maps at the end of 2014, and programs started dropping, modifying, and redirecting packets. Linux 4.1, in 2015, added kprobes, which can trace almost any kernel function, and tracepoints, cgroup hooks, and security hooks followed.

Today [Hubble](https://docs.cilium.io/en/stable/observability/hubble/) uses eBPF to show network flows, bpftrace traces what processes do, [Tetragon](https://tetragon.io/) and [Falco](https://falco.org/) alert on suspicious system calls (Tetragon can also kill the process), and [Parca](https://www.parca.dev/) profiles CPU usage across a server. Below, the same timeline plays out, from the 1992 packet filter to the tools that run on eBPF today.

```{animation} /_static/2026/2026-12-13/ebpf-basics-history/
Animated timeline of BPF. In 1992, BPF filters packets in the kernel, so tcpdump only receives the port 80 packets it asked for and a port 443 packet is dropped. In 2014, Linux 3.18 adds the bpf() system call and maps, and programs drop, modify, and redirect packets. In 2015, Linux 4.1 adds kprobes to trace almost any kernel function, followed by tracepoints, cgroup hooks, and security hooks. Today the same engine runs Hubble for network flows, bpftrace for tracing, Tetragon and Falco for security, and Parca for profiling.
```

## eBPF Hooks the Network Path from the Network Card to the Socket

In networking, a packet passes several eBPF hooks on its way from the network card to the application. Each one fits a different job, from dropping traffic before the kernel spends any work on it to changing where a connection goes before it leaves the socket. The animation follows an incoming packet through each hook, then a pod connecting to a Service while the socket hook swaps the destination.

```{animation} /_static/2026/2026-12-13/ebpf-basics-network-hooks/
Animated diagram of a packet path from the network card to the driver, the stack entry, IP and TCP, the socket, and the application. An incoming packet meets offloaded XDP on the network card, native XDP in the driver, and tc and generic XDP at the stack entry. Then a pod calls connect to the Service IP 10.96.0.10 port 80, and the socket hook rewrites the destination to the backend pod IP 10.0.2.15 port 8080, with no intermediate hop.
```

XDP runs first, in the network card driver, before the kernel network stack. I didn't know a driver could have a hook, but that is what "the driver supports XDP" means. Without that support, generic XDP runs later in the kernel, and some SmartNICs run it on the card itself ([Cilium BPF and XDP reference guide](https://docs.cilium.io/en/stable/reference-guides/bpf/progtypes/)). At the other end, Cilium uses a socket hook on `connect()` to swap a Service IP for a backend pod IP, assigning sockets to backends "without any intermediate hop" ([Cilium kube-proxy replacement docs](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/)). I traced the full path of a packet through Cilium in [Cilium: A Deep Dive into Packet Flow in Kubernetes](/blog/2026/2026-12-10-cilium-packet-flow.md).

| Hook | Where it runs | Typical use |
| --- | --- | --- |
| XDP, native | In the network driver, before the kernel network stack, ingress only | Dropping or redirecting packets fast, such as in DDoS mitigation |
| XDP, generic | In the kernel, later in the path, for drivers without native XDP | The same XDP programs, with lower performance |
| XDP, offload | On the network card itself, instead of the host CPU | Packet processing on SmartNICs |
| tc | In the kernel, after it builds the packet, on ingress and egress | Filtering, modifying, and redirecting traffic in both directions |
| Socket hooks | At the socket layer, close to the application, such as on `connect()` | Cilium's translation of a Service IP to a backend pod at connect time |

This also scales better than iptables. The time to check a packet against kube-proxy's iptables rules grows with the number of Services ([Kubernetes blog](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/)), while eBPF looks the state up in hash maps in near-constant time. I haven't measured this myself, so this part comes from the documentation. If kube-proxy and Services are new to you, [Back to Basics: How Kubernetes Services Work](/blog/2026/2026-12-13-kubernetes-services.md) covers them.

## eBPF Wins When Small Logic Has to Run in the Kernel

The "superpowers" in the title comes from Brendan Gregg's 2016 talk [Linux BPF Superpowers](https://www.brendangregg.com/blog/2016-03-05/linux-bpf-superpowers.html). [ebpf.io](https://ebpf.io/what-is-ebpf/) compares eBPF to JavaScript, which made the browser programmable without waiting for new browser versions. eBPF does that for the kernel. The animation below compares eBPF with the other ways to change what the kernel does and ends with where eBPF doesn't fit.

```{animation} /_static/2026/2026-12-13/ebpf-basics-alternatives/
Animated comparison of four ways to change kernel behavior. Changing the kernel source goes through a patch, upstream review, and a new kernel version, and takes years to reach most machines. A kernel module loads your code with full privileges and no verification and may break on each release. iptables checks a packet against rule after rule, so the check time grows with the rules. eBPF passes the Verifier and attaches to a hook in the running kernel, with no new kernel, module, or reboot. The last step lists where eBPF does not fit: small programs only with heavy logic in user space, loading needs CAP_BPF or CAP_SYS_ADMIN, and kprobe programs can break on newer kernels.
```

eBPF is the only one of these that adds your own logic to a running kernel and checks it before it runs. It doesn't fit everything, though. The Verifier only accepts programs of limited size and complexity, and they can only call the helpers and kfuncs their program type allows ([BPF design Q&A](https://docs.kernel.org/bpf/bpf_design_QA.html)). Heavy logic stays in user space and reads what eBPF collects in maps. Loading a program needs `CAP_BPF` or `CAP_SYS_ADMIN` when unprivileged eBPF is disabled ([kernel sysctl docs](https://docs.kernel.org/admin-guide/sysctl/kernel.html)). Programs attached to kprobes can break on newer kernels, which CO-RE (compile once, run everywhere) helps with. And the Verifier is a safety tool, not a security tool, so who can load programs still needs to be controlled.

## eBPF Won't Retire iptables, and It Doesn't Belong Everywhere

eBPF won't retire iptables. In Kubernetes 1.37, kube-proxy still uses iptables by default, and the next default planned for it is nftables, the netfilter project's [replacement for iptables](https://www.netfilter.org/projects/nftables/index.html) ([Kubernetes docs](https://kubernetes.io/docs/reference/networking/virtual-ips/)). eBPF only takes Service routing away from iptables when a CNI such as Cilium replaces kube-proxy.

Whether eBPF is better depends on the job. For Service lookups in a large cluster, an eBPF hash map lookup doesn't slow down as Services grow, while iptables checks one rule per Service. nftables solves the same problem with a verdict map, a single rule that looks the destination up in a map ([Kubernetes blog](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/)), so a faster lookup alone isn't a reason to leave netfilter. For a host firewall with a handful of rules, iptables or nftables is simpler to write and to read.

It shouldn't go everywhere it can, either. eBPF pays off when small logic has to run in the kernel the moment an event happens. Anything heavier stays in user space, and even Cilium hands HTTP-level policy to an Envoy proxy instead of doing it in eBPF ([Cilium docs](https://docs.cilium.io/en/stable/security/network/proxy/envoy/)). The same per-node Envoy handles Gateway API traffic, which I follow in [Cilium Gateway API: How an External Request Reaches a Pod](/blog/2026/2026-12-13-cilium-gateway-api.md).

Besides the Verifier's limits, the privileges, and kprobe programs breaking on newer kernels, eBPF depends on the kernel version. Cilium requires Linux 5.10 or later (4.18 on RHEL 8.10), and some of its features need newer kernels ([Cilium system requirements](https://docs.cilium.io/en/stable/operations/system_requirements/)). Debugging changes too. When Cilium replaces kube-proxy, Services live in BPF maps instead of iptables rules, so `iptables-save` no longer shows them and you check them with `cilium-dbg service list` ([Cilium docs](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/)).

## Key Takeaways

- eBPF runs small programs in the Linux kernel when an event happens on a hook, without changing the kernel source or loading a kernel module.
- The Verifier runs on every load, and not even root can skip it. It checks that a program is safe, not that it is correct.
- Compared with a kernel module, eBPF trades freedom for safety, with no reboots.
- BPF started in 1992 as a packet filter. Maps in Linux 3.18 and kprobes in Linux 4.1 turned it into an engine for networking, tracing, security, and profiling.
- In the network path, XDP runs in the driver, tc runs on ingress and egress, and socket hooks act at `connect()` time. Hash map lookups keep eBPF fast as the number of Services grows.
- eBPF fits small, event-driven logic that has to run in the kernel. Heavy logic belongs in user space, and loading programs needs privileges.
- eBPF won't retire iptables. kube-proxy still defaults to iptables, with nftables planned as its next default, and eBPF only takes over Service routing when a CNI such as Cilium replaces kube-proxy.

## References

- [What is eBPF? (eBPF.io)](https://ebpf.io/what-is-ebpf/)
- [eBPF Verifier (Linux Kernel documentation)](https://docs.kernel.org/bpf/verifier.html)
- [bpf(2) (Linux manual page)](https://man7.org/linux/man-pages/man2/bpf.2.html)
- [BPF Design Q&A (Linux Kernel documentation)](https://docs.kernel.org/bpf/bpf_design_QA.html)
- [unprivileged_bpf_disabled, sysctl kernel parameters (Linux Kernel documentation)](https://docs.kernel.org/admin-guide/sysctl/kernel.html)
- [Linux BPF Superpowers (Brendan Gregg)](https://www.brendangregg.com/blog/2016-03-05/linux-bpf-superpowers.html)
- [BPF Features by Linux Kernel Version (bcc)](https://github.com/iovisor/bcc/blob/master/docs/kernel-versions.md)
- [The BSD Packet Filter: A New Architecture for User-level Packet Capture (tcpdump.org)](https://www.tcpdump.org/papers/bpf-usenix93.pdf)
- [Program Types: BPF and XDP Reference Guide (Cilium)](https://docs.cilium.io/en/stable/reference-guides/bpf/progtypes/)
- [Kubernetes Without kube-proxy (Cilium)](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/)
- [Network Observability with Hubble (Cilium)](https://docs.cilium.io/en/stable/observability/hubble/)
- [NFTables mode for kube-proxy (Kubernetes)](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/)
- [Virtual IPs and Service Proxies (Kubernetes)](https://kubernetes.io/docs/reference/networking/virtual-ips/)
- [What is nftables? (netfilter.org)](https://www.netfilter.org/projects/nftables/index.html)
- [System Requirements (Cilium)](https://docs.cilium.io/en/stable/operations/system_requirements/)
- [Envoy (Cilium)](https://docs.cilium.io/en/stable/security/network/proxy/envoy/)
- [Cilium Certified Associate (CCA) (Linux Foundation)](https://training.linuxfoundation.org/certification/cilium-certified-associate-cca/)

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
      "headline": "eBPF: Superpowers for the Linux Kernel",
      "description": "What eBPF is and what it is used for, as I learned it while studying for the Cilium CCA exam, from the Verifier and its 1992 origins to the network hooks Cilium uses, ending with why it won't retire iptables and where it doesn't fit.",
      "datePublished": "2026-12-13",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-13-ebpf-basics/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-13-ebpf-basics/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-13/ebpf-basics-hooks/step-2.webp",
      "keywords": ["eBPF", "Cilium", "Verifier", "XDP", "Linux kernel"],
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
        {"@type": "ListItem", "position": 3, "name": "eBPF: Superpowers for the Linux Kernel"}
      ]
    }
  ]
}
</script>
```
