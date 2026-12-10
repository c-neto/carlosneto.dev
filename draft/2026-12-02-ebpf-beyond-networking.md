---
tags: ebpf
date: "2026-12-02"
category: Linux
author: Carlos Neto
title: "eBPF Beyond Networking: Tracing Process Starts with Rust and Aya"
description: "A small eBPF program in Rust with Aya that hooks into a scheduler tracepoint and prints every program started on the machine, built and run step by step in Docker."
myst:
  html_meta:
    description: "A small eBPF program in Rust with Aya that hooks into a scheduler tracepoint and prints every program started on the machine, built and run step by step in Docker."
og:title: "eBPF Beyond Networking: Tracing Process Starts with Rust and Aya"
og:description: "A small eBPF program in Rust with Aya that hooks into a scheduler tracepoint and prints every program started on the machine, built and run step by step in Docker."
---

*__Publication Date:__ 2026/12/02*

---

# eBPF Beyond Networking: Tracing Process Starts with Rust and Aya

This blog post covers a small eBPF program in Rust with Aya that hooks into a scheduler event instead of the network, ending with a tracer, built and run in Docker, that prints every program started on the machine.

## An Example Outside the Network

After studying the concepts in [eBPF: From Packet Filter to Kernel Superpower](/blog/2026/2026-12-02-ebpf-from-packet-filter-to-kernel.md), I wanted a real, less abstract sense of how eBPF works. Most of what I read came from Cilium, so almost every example was about packets. For this one I picked a hook that has nothing to do with the network, to show that eBPF is not only a networking tool, and kept the program as simple as I could. It prints the name of every program that starts on the machine.

Most eBPF programs are written in C, but I used Rust with [Aya](https://aya-rs.dev/book/) because it is a more modern option and easier to read. The project follows the Aya template, with two crates. One holds the program that runs in the kernel, and the other holds the user-space loader that hands it to the kernel and reads what it sends back.

<img src="/_static/2026/2026-12-02/ebpf-exec-tracer-flow.svg" alt="Diagram of the exec tracer. In the kernel, a process calls exec, which fires the sched_process_exec tracepoint. The tracepoint runs the trace_exec eBPF program, which writes the process name into the EVENTS ring buffer map. In user space, the exec-tracer loader reads the ring buffer with next and prints lines such as process started: ls. Before that, the loader calls load, which runs the verifier, and attach, which connects the program to the tracepoint" loading="lazy">

## The Program That Runs in the Kernel

```{code-block} rust
:caption: exec-tracer-ebpf/src/main.rs
#![no_std]
#![no_main]

use aya_ebpf::{
    helpers::bpf_get_current_comm,
    macros::{map, tracepoint},
    maps::RingBuf,
    programs::TracePointContext,
};

#[map]
static EVENTS: RingBuf = RingBuf::with_byte_size(4096, 0);

#[tracepoint]
pub fn trace_exec(_ctx: TracePointContext) -> u32 {
    if let Ok(comm) = bpf_get_current_comm() {
        let _ = EVENTS.output(&comm, 0);
    }
    0
}

#[cfg(not(test))]
#[panic_handler]
fn panic(_info: &core::panic::PanicInfo) -> ! {
    loop {}
}
```

A **tracepoint** is a fixed point the kernel exposes for [event tracing](https://docs.kernel.org/trace/events.html), and it is the hook in this example. This program attaches to `sched_process_exec`, which the scheduler fires every time a process runs a new program with `exec`. The `#[tracepoint]` macro only marks the function as a tracepoint program. The loader picks the exact event when it attaches the program.

Inside the function, `bpf_get_current_comm` returns the name of the current task. According to the [BPF helpers manual](https://man7.org/linux/man-pages/man7/bpf-helpers.7.html), that is the executable name without its path, and the buffer always ends with a NUL byte. Aya returns it as a 16-byte array. When this tracepoint fires, the current task has already switched to the new program, so the name is `ls` or `uname`, not the shell that started them.

The name goes to `EVENTS`, a [ring buffer map](https://www.kernel.org/doc/html/latest/bpf/ringbuf.html) that the kernel and the loader share. Aya's [`RingBuf` documentation](https://docs.rs/aya/latest/aya/maps/ring_buf/struct.RingBuf.html) describes it as the preferred way to send per-event data from eBPF programs to user space since Linux 5.8. `output` copies the 16 bytes into the buffer and fails when the buffer is full. The program ignores that failure, since losing an event is acceptable for this example.

## The Loader in User Space

```{code-block} rust
:caption: exec-tracer/src/main.rs
use std::{thread, time::Duration};

use aya::{maps::RingBuf, programs::TracePoint};

fn main() -> anyhow::Result<()> {
    let mut ebpf = aya::Ebpf::load(aya::include_bytes_aligned!(concat!(
        env!("OUT_DIR"),
        "/exec-tracer"
    )))?;

    let program: &mut TracePoint = ebpf.program_mut("trace_exec").unwrap().try_into()?;
    program.load()?;
    program.attach("sched", "sched_process_exec")?;

    let mut events = RingBuf::try_from(ebpf.map_mut("EVENTS").unwrap())?;
    loop {
        while let Some(event) = events.next() {
            let name = event.split(|&byte| byte == 0).next().unwrap_or_default();
            println!("process started: {}", String::from_utf8_lossy(name));
        }
        thread::sleep(Duration::from_millis(100));
    }
}
```

`program.load()` hands the bytecode to the kernel, and that is when the verifier checks it. If the verifier rejects the program, Aya returns its log in the error. `attach("sched", "sched_process_exec")` connects the program to the tracepoint by its category and name, which Aya looks up in tracefs, the file system where the kernel lists its trace events.

The loop drains the ring buffer every 100 milliseconds. Each event is the 16-byte name, so the code cuts it at the first NUL byte before printing it. Polling with a sleep keeps the example free of an async runtime, although the `RingBuf` documentation also shows how to wait on the buffer with Tokio.

## Building and Running It in Docker

I ran everything on a Mac with Rancher Desktop, whose Docker engine runs in a Linux 6.18 virtual machine on ARM64. The eBPF program runs in that VM's kernel, so a container is enough to build and test it.

The workspace has the two crates, and only the loader is a default member, because the loader's build script builds the eBPF crate.

```{code-block} toml
:caption: Cargo.toml
[workspace]
resolver = "2"
members = ["exec-tracer", "exec-tracer-ebpf"]
default-members = ["exec-tracer"]
```

The eBPF crate names its binary `exec-tracer`, which is the file name the loader embeds from `OUT_DIR`.

```{code-block} toml
:caption: exec-tracer-ebpf/Cargo.toml
[package]
name = "exec-tracer-ebpf"
version = "0.1.0"
edition = "2024"

[dependencies]
aya-ebpf = "0.3.0"

[[bin]]
name = "exec-tracer"
path = "src/main.rs"
```

The loader depends on `aya` at runtime and on `aya-build` at build time.

```{code-block} toml
:caption: exec-tracer/Cargo.toml
[package]
name = "exec-tracer"
version = "0.1.0"
edition = "2024"

[dependencies]
aya = "0.16.0"
anyhow = "1"

[build-dependencies]
aya-build = "0.2.1"
anyhow = "1"
```

The build script calls `aya_build::build_ebpf`, which runs `cargo build` for the eBPF crate with the nightly toolchain and the BPF target, then copies the compiled object to `OUT_DIR`. That is where `include_bytes_aligned!` in the loader finds it.

```{code-block} rust
:caption: exec-tracer/build.rs
fn main() -> anyhow::Result<()> {
    aya_build::build_ebpf(
        [aya_build::Package {
            name: "exec-tracer-ebpf",
            root_dir: concat!(env!("CARGO_MANIFEST_DIR"), "/../exec-tracer-ebpf"),
            ..Default::default()
        }],
        aya_build::Toolchain::default(),
    )
}
```

The image needs the nightly toolchain with `rust-src`, which the build uses to compile `core` for the BPF target, and `bpf-linker`. The Dockerfile downloads the prebuilt `bpf-linker` for the machine's architecture, the installation method the [bpf-linker README](https://github.com/aya-rs/bpf-linker) recommends.

```{code-block} docker
:caption: Dockerfile
FROM rust:1-bookworm

RUN apt-get update && apt-get install -y --no-install-recommends zstd \
 && rm -rf /var/lib/apt/lists/*
RUN rustup toolchain install nightly --component rust-src --profile minimal
RUN curl -sSfLO https://github.com/aya-rs/bpf-linker/releases/latest/download/bpf-linker-$(uname -m)-unknown-linux-musl.tar.zst \
 && tar -xpf bpf-linker-*.tar.zst -C /usr/local/bin \
 && rm bpf-linker-*.tar.zst

WORKDIR /work
COPY . .
RUN cargo build --release
```

The container needs `--privileged` to load the program, and Aya needs tracefs mounted to look up the tracepoint, which is why the command mounts it before starting the loader. These are the errors I hit before getting there, and what fixed each one.

| Step | Error | Fix |
| --- | --- | --- |
| `cargo install bpf-linker` | `could not find llvm-config` | Download the prebuilt `bpf-linker` from its releases |
| `docker run` without `--privileged` | `failed to create map EVENTS`, `Operation not permitted` | Run the container with `--privileged` |
| Loader without tracefs mounted | `tracefs not found` | Run `mount -t tracefs nodev /sys/kernel/tracing` before the loader |

```bash
docker build -t exec-tracer .
docker run -d --name exec-tracer --privileged exec-tracer \
  sh -c 'mount -t tracefs nodev /sys/kernel/tracing && ./target/release/exec-tracer'
```

With the tracer running, I started a few programs in the container and read its logs.

```bash
docker exec exec-tracer ls /
docker exec exec-tracer uname -r
docker exec exec-tracer cat /etc/os-release
docker logs exec-tracer
```

```text
process started: runc
process started: 6
process started: ls
process started: runc
process started: 6
process started: wget
process started: runc
process started: 6
process started: uname
process started: runc
process started: 6
process started: runc
process started: 6
process started: redis-cli
process started: cat
```

The `ls`, `uname`, and `cat` lines are the commands I ran, and the rest came from elsewhere. The `runc` and `6` pairs show up around every `docker exec`, and they appear to come from runc, the runtime Docker uses to start each process. `wget` and `redis-cli` came from other containers running on the same VM. The tracepoint belongs to the kernel, not to the container, so the tracer sees every program started on the machine. [Tetragon](https://tetragon.io/) builds its security observability on the same kind of kernel-wide view.

## Key Takeaways

- eBPF programs can attach to kernel events outside the network, such as the `sched_process_exec` tracepoint that fires on every `exec`.
- With Aya, the eBPF program and its user-space loader are both written in Rust, in separate crates.
- A ring buffer map carries per-event data from the eBPF program to user space.
- `program.load()` is where the verifier checks the program, and Aya returns the verifier log when it fails.
- Building the eBPF crate needs a nightly toolchain with `rust-src` and `bpf-linker`, and the prebuilt `bpf-linker` avoids depending on a system LLVM.
- Running the loader in a container requires `--privileged` and a mounted tracefs.
- A tracepoint sees the whole kernel, so a tracer in one container also reports programs started by other containers on the same machine.

## References

- [The Aya Book (Aya)](https://aya-rs.dev/book/)
- [Event Tracing (Linux Kernel documentation)](https://docs.kernel.org/trace/events.html)
- [BPF ring buffer (Linux Kernel documentation)](https://www.kernel.org/doc/html/latest/bpf/ringbuf.html)
- [bpf-helpers(7) (Linux manual page)](https://man7.org/linux/man-pages/man7/bpf-helpers.7.html)
- [RingBuf (aya docs.rs)](https://docs.rs/aya/latest/aya/maps/ring_buf/struct.RingBuf.html)
- [TracePoint (aya docs.rs)](https://docs.rs/aya/latest/aya/programs/trace_point/struct.TracePoint.html)
- [bpf-linker (Aya)](https://github.com/aya-rs/bpf-linker)
- [Tetragon (Cilium)](https://tetragon.io/)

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
      "headline": "eBPF Beyond Networking: Tracing Process Starts with Rust and Aya",
      "description": "A small eBPF program in Rust with Aya that hooks into a scheduler tracepoint and prints every program started on the machine, built and run step by step in Docker.",
      "datePublished": "2026-12-02",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-02-ebpf-beyond-networking/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-02-ebpf-beyond-networking/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-02/ebpf-exec-tracer-flow.svg",
      "keywords": ["eBPF", "Rust", "Aya", "tracepoint", "Linux kernel"],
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
        {"@type": "ListItem", "position": 3, "name": "eBPF Beyond Networking: Tracing Process Starts with Rust and Aya"}
      ]
    }
  ]
}
</script>
```
