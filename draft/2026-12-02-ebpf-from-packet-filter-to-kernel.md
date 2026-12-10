---
tags: ebpf, cilium, kubernetes, certification
date: "2026-12-02"
category: Linux
author: Carlos Neto
title: "eBPF: From Packet Filter to Kernel Superpower"
description: "What I learned about eBPF while studying for the Cilium CCA exam, from kernel hooks and the verifier to its 1992 origins and the points where it acts in the network path."
myst:
  html_meta:
    description: "What I learned about eBPF while studying for the Cilium CCA exam, from kernel hooks and the verifier to its 1992 origins and the points where it acts in the network path."
og:title: "eBPF: From Packet Filter to Kernel Superpower"
og:description: "What I learned about eBPF while studying for the Cilium CCA exam, from kernel hooks and the verifier to its 1992 origins and the points where it acts in the network path."
---

*__Publication Date:__ 2026/12/02*

---

# eBPF: From Packet Filter to Kernel Superpower

This blog post covers the questions I asked about eBPF while studying for the Cilium CCA exam, from the verifier to the hooks in the network path, ending with my own one-sentence definition of eBPF.

## Small Programs Hooked to Kernel Events

While studying for the [Cilium Certified Associate (CCA)](https://training.linuxfoundation.org/certification/cilium-certified-associate-cca/), I got stuck on eBPF. Every Cilium page mentions it, and I wanted to understand what it really is instead of nodding along. So I kept asking questions, one doubt pulling the next. This post follows that conversation, with my questions and the answers that made it click.

My first question was the obvious one. "eBPF programs run in the kernel? How?" They do, but not in the way we usually picture a program. A web server runs all the time in user space and asks the kernel for things. eBPF works the other way around. You write a small piece of code and tell the kernel to run it every time a given event happens.

That event can be a packet arriving at the network card, an `open` system call, or a TCP connection being opened. The program sits idle, the event happens, the program runs for a very short time, makes a decision, and finishes. The points where it attaches are called hooks.

The analogy that worked for me is an email rule, such as "if a message from this sender arrives, move it to folder X". You don't run a whole program inside the mail server. You only attach a small rule to an event.

## The Verifier Decides What Runs

"Can I run any program there?" No, and that is the whole point. Before loading a program, the kernel passes it through the verifier. According to [ebpf.io](https://ebpf.io/what-is-ebpf/), the verifier makes sure the program always runs to completion, does not crash or harm the system, and only accesses memory and kernel functions it is allowed to. That rules out a database or an arbitrary script. eBPF programs hold small, specific logic, such as filtering, counting, redirecting, or recording events.

I thought the verifier was a command I would run to test my program. It isn't. The verifier is part of the kernel itself and runs on its own when you try to load a program. It also does not check whether your program does what you want. It only guarantees that the program won't break the kernel. An infinite loop is rejected. A bounded loop is accepted, because what matters is proving that the program always ends.

My next question was whether the verifier can be skipped. It can't, not even as root. Every eBPF program goes through it, and there is no flag to bypass it. Anyone who wants to run code in the kernel without any checks has only one path, which is writing a kernel module.

eBPF programs are usually written in a restricted subset of C, but Rust (with [Aya](https://aya-rs.dev/)) and higher-level tools such as [bpftrace](https://bpftrace.org/) also work. A compiler such as clang turns the program into eBPF bytecode, and you hand that bytecode to the kernel, which runs the verifier automatically. If the program passes, the JIT compiler translates the bytecode into native machine instructions for performance, and the program is attached to its hook. To talk to the outside world, it uses BPF maps, data structures shared with applications in user space. All of this happens without a reboot, so you can load, update, and remove programs at any time.

To see these pieces working on a hook outside the network, I wrote a small tracer in Rust in [eBPF Beyond Networking: Tracing Process Starts with Rust and Aya](/blog/2026/2026-12-02-ebpf-beyond-networking.md).

## Why Not Write a Kernel Module?

My first reaction to the comparison with kernel modules was that it was nonsense. Modules are already there, loaded by the system, so why compare? It turned out I was mixing two different comparisons.

I was comparing eBPF with ready-made modules like netfilter, which powers iptables. The comparison that matters is how I put new logic of my own inside the kernel.

In theory, I could write a kernel module that does everything Cilium does. The price is high. A module runs with full privileges and without any verification, so any bug can take down the whole machine, and [ebpf.io](https://ebpf.io/what-is-ebpf/) lists the risk of corrupting the kernel "due to lack of security boundaries". A module also often needs to be rebuilt for each kernel version. Picture maintaining that on thousands of servers running different distributions.

eBPF trades freedom for safety. You accept the verifier's rules, and in return you don't crash the kernel, you don't need a build per kernel version, and you don't need a reboot. This was the part that changed how I see the tool. The verifier brings safety, and the kernel hooks open room for performance gains, because the logic runs where the event happens without a round trip to user space.

At the end of this part, I arrived at my own definition. **eBPF** is an alternative to kernel modules that lets you extend the kernel with specific, safe programs, approved by the verifier and triggered by kernel events.

## From a tcpdump Filter to a General-Purpose Engine

eBPF stands for extended Berkeley Packet Filter, but [ebpf.io](https://ebpf.io/what-is-ebpf/) says the acronym "no longer makes sense" and treats eBPF as a standalone term, since it does much more than filter packets. The name stayed for historical reasons.

I asked whether it was born to route traffic. Not quite. It was born to filter, which sounds like the same thing but isn't. Filtering is choosing which packets pass or which ones you want to see. Routing is deciding where each packet goes.

It wasn't born as a firewall either. The original BPF, described by Steven McCanne and Van Jacobson in a [paper dated December 1992](https://www.tcpdump.org/papers/bpf-usenix93.pdf), was made for packet capture in tools like tcpdump. You said "show me only the packets on port 80", and the kernel copied only those to the tool, discarding the rest as early as possible. It was meant for watching traffic, not blocking it.

Here I made a connection I liked. BPF was born to plug in tools that observe traffic, and that is exactly the line [Hubble](https://docs.cilium.io/en/stable/observability/hubble/), Cilium's observability layer, follows today when it uses eBPF to show network flows.

eBPF only started making decisions with the extended version. According to the [bcc table of BPF features by kernel version](https://github.com/iovisor/bcc/blob/master/docs/kernel-versions.md), the `bpf()` system call and maps arrived in Linux 3.18, released at the end of 2014. From there, eBPF stopped only observing and started acting, dropping, modifying, and redirecting packets, and also making routing decisions.

It also left networking early. Linux 4.1, in 2015, let eBPF programs attach to kprobes, which can trace almost any kernel function, not only packets. Tracepoints, cgroup hooks, and later security hooks followed. That is why eBPF shows up today far from networking. With bpftrace, you can see in real time which files a process opens, or how long each disk read takes, without touching the application. [Tetragon](https://tetragon.io/) and [Falco](https://falco.org/) watch system calls, so if a container tries to read `/etc/shadow` or opens a suspicious shell, they can alert or kill the process on the spot. Profilers like [Parca](https://www.parca.dev/) show where the CPU spends its time across every application on a server, with low overhead.

## Where eBPF Hooks into the Network Path

On the network side, eBPF acts at different points along the packet's path.

<img src="/_static/2026/2026-12-02/ebpf-network-hooks.svg" alt="Diagram of a received packet going from the network card to the driver, the network stack entry, IP and TCP, the socket, and the application. Offloaded XDP runs on the network card, native XDP runs in the driver, generic XDP and tc run at the network stack entry, with tc also on egress, and socket hooks such as connect run at the socket layer, where Cilium translates Service IPs" loading="lazy">

The earliest one is XDP, inside the network card driver, before the kernel's network stack. It is a good fit for dropping or redirecting packets very fast, such as in DDoS mitigation. That raised another question for me. Does a driver even have a hook? It does, and that is exactly what "the driver supports XDP" means. The driver gained a point that calls the eBPF program before handing the packet to the kernel. Without that support, the kernel offers generic XDP, which runs the same program a bit later in the path. Some network cards, the SmartNICs, can even run the program on the card itself, which the [Cilium BPF and XDP reference guide](https://docs.cilium.io/en/stable/reference-guides/bpf/progtypes/) calls offloaded XDP.

Without XDP, the next point is tc (traffic control), where the kernel has already built the packet and the program can run on both ingress and egress. Higher up, close to the application, are the socket hooks, such as the one on `connect()`. Cilium uses it in a clever trick. When a pod connects to a Service IP, eBPF swaps the destination for the IP of a real backend pod right at connect time. The [Cilium kube-proxy replacement docs](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/) describe this as assigning sockets to service backends directly, "without any intermediate hop".

| Hook | Where it runs | Typical use |
| --- | --- | --- |
| XDP, native | In the network driver, before the kernel network stack, ingress only | Dropping or redirecting packets fast, such as in DDoS mitigation |
| XDP, generic | In the kernel, later in the path, for drivers without native XDP | The same XDP programs, with lower performance |
| XDP, offload | On the network card itself, instead of the host CPU | Packet processing on SmartNICs |
| tc | In the kernel, after it builds the packet, on ingress and egress | Filtering, modifying, and redirecting traffic in both directions |
| Socket hooks | At the socket layer, close to the application, such as on `connect()` | Cilium's translation of a Service IP to a backend pod at connect time |

My next question was why this is better than iptables. The answer is structure. As the [Kubernetes blog post on the nftables mode for kube-proxy](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/) explains, the time the kernel takes to check a packet against kube-proxy's iptables rules grows with the number of Services. eBPF keeps that state in hash maps, with near-constant lookup time. With few rules, the two look similar. At scale, the difference shows. I haven't measured this in a cluster of mine, so this part is what I learned from the documentation.

From a packet filter for capture tools, eBPF became the safe, dynamic way to program the kernel itself, behind projects like Cilium, Hubble, Tetragon, Falco, and Parca. If you also got stuck on eBPF, my tip is to do what I did and keep asking, one doubt pulling the next.

## Key Takeaways

- eBPF programs are small pieces of code that the kernel runs when an event happens on a hook, such as a packet arriving or a system call.
- The verifier is part of the kernel, runs on every load, and rejects programs that might not finish or might access invalid memory. Not even root can skip it.
- The verifier checks safety, not correctness. A program can pass and still do the wrong thing.
- Compared with a kernel module, eBPF trades freedom for safety, with no per-kernel-version builds and no reboots.
- The original BPF from 1992 was built to filter packets for capture tools, not to route or block traffic.
- Linux 3.18 brought the `bpf()` system call and maps, and Linux 4.1 let eBPF attach to kprobes, which took it beyond networking.
- In the network path, XDP runs in the driver before the network stack, tc runs on ingress and egress, and socket hooks act at `connect()` time.
- Hash map lookups keep eBPF fast as rules grow, while iptables rule checks grow with the number of Services.

## References

- [What is eBPF? (eBPF.io)](https://ebpf.io/what-is-ebpf/)
- [eBPF verifier (Linux Kernel documentation)](https://docs.kernel.org/bpf/verifier.html)
- [BPF Features by Linux Kernel Version (bcc)](https://github.com/iovisor/bcc/blob/master/docs/kernel-versions.md)
- [The BSD Packet Filter: A New Architecture for User-level Packet Capture (tcpdump.org)](https://www.tcpdump.org/papers/bpf-usenix93.pdf)
- [Program Types: BPF and XDP Reference Guide (Cilium)](https://docs.cilium.io/en/stable/reference-guides/bpf/progtypes/)
- [Kubernetes Without kube-proxy (Cilium)](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/)
- [Network Observability with Hubble (Cilium)](https://docs.cilium.io/en/stable/observability/hubble/)
- [NFTables mode for kube-proxy (Kubernetes)](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/)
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
      "headline": "eBPF: From Packet Filter to Kernel Superpower",
      "description": "What I learned about eBPF while studying for the Cilium CCA exam, from kernel hooks and the verifier to its 1992 origins and the points where it acts in the network path.",
      "datePublished": "2026-12-02",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-02-ebpf-from-packet-filter-to-kernel/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-02-ebpf-from-packet-filter-to-kernel/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-02/ebpf-network-hooks.svg",
      "keywords": ["eBPF", "Cilium", "verifier", "XDP", "Linux kernel"],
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
        {"@type": "ListItem", "position": 3, "name": "eBPF: From Packet Filter to Kernel Superpower"}
      ]
    }
  ]
}
</script>
```
