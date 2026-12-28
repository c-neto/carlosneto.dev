# Exam Revision Directives

Conventions for exam revision posts, such as [CCA Revision](/blog/2026/2026-12-18-cca-revision.md), the reference implementation. Part of the `blog-creator` skill. They add to [written-directives.md](./written-directives.md) and [blog-layout.md](./blog-layout.md). Where they differ, these win for revision posts only.

A revision is a reminder of what the exam asks, not a full course, so keep what helps someone pass and drop the details around it.

## Purpose and Sources

The post turns the author's study notes into one English post, with one section per exam domain. Its content comes from three places, and all three must show up in it.

- The author's notes, usually a folder under `draft/`, merged and translated.
- Real exam reports, such as the questions a friend saw on the exam, and the author's mock exams. Every one of those questions must be answered somewhere in the post, in the prose, an Exam Cue, or My Doubts.
- What the author missed in the mocks, such as CLI commands and ports. These go in the Extra cheatsheets.

Before writing, ask the author whether they took the exam yet, whether they only read or also ran labs, and which domains needed a separate post. Never write that the author passed, took, or practiced anything they didn't confirm.

## Post Layout

The post follows [blog-layout.md](./blog-layout.md) for the frontmatter, the References, the footer, and the JSON-LD, with these differences.

0. The tags end with `certification, exam-revision`, after the exam's main technology.

1. The title follows `<EXAM> Exam Revision: <Full Exam Name>`.
2. The introduction is the usual single sentence. It says this is the author's revision for the exam, with a short summary of every domain, its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers from the author's study. For example, "This blog post covers my revision for the Cilium Certified Associate (CCA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied."
3. The table of contents that the build inserts after the introduction (see [blog-layout.md](./blog-layout.md)). It lists every H2 with its full heading text, so the Extra sections come last because they are the last H2s. Do not write the list by hand.
4. One H2 per exam domain, each with an anchor (`(cca-ebpf)=`) and the domain's exam weight before the colon, so the generated table of contents shows the weights too.
5. The Extra cheatsheet sections.
6. `## References`, with no post-wide `## Key Takeaways`. Each domain has its own.

The table of contents and the per-domain Key Takeaways are the only bullet lists in the body, as an approved exception to the no-bullets rule.

### Domain order follows the reading, not the exam

Order the domains so each one builds on the ones before it, for example eBPF, then Architecture, then Installation, before Network Policy and Observability. Don't order by exam weight or by the official domain number. Those show in the table of contents and in each animation's kicker.

When a section mentions something covered later, add a short link to it, such as "Hubble Relay ... covered in [Network Observability](#cca-network-observability)".

### Domain section blocks

Every domain section has the same blocks, in this order.

1. The prose, with its code blocks and tables.
2. `**Draw It For Me**`, followed by the `animation` directive.
3. `**Key Takeaways**`, a short bullet list based on the animation and the section. No first person. Rewrite it whenever the section changes.
4. `:::{dropdown} Exam Cue`, a collapsed block holding a two-column table, `| Exam cue | What to remember |`, closed with `:::`.
5. `**My Doubts**`, the author's questions and their answers.

These are bold labels, not headings. The H2 is `<Domain name> (<weight>%): <conclusion>`, such as `## eBPF (10%): Small Programs Run Inside the Kernel When Events Happen`, with the domain named as the exam names it, its official exam weight in parentheses, and the conclusion following "Name sections by their conclusion" in [written-directives.md](./written-directives.md), for example `## Network Policy: Only Cilium's Own Policies Reach L7`.

### Extra sections

Reference material that isn't a domain, such as commands, ports, or annotations, goes in `## Extra: <Tool> <Topic> Cheatsheet` sections after the domains. Write "Cheatsheet" as one word. They have no prose besides a one-line lead-in before a block, and no animation, Key Takeaways, Exam Cue, or My Doubts.

Commands go in code blocks, one per line, with a short comment at the end of each line. Ports and annotations go in tables. When something in a cheatsheet only matters to one domain, move it into that domain (identity labels belong in Network Policy).

## Writing the Domain Prose

### Short paragraphs

Keep every paragraph to at most 4 rendered lines on desktop, about 480 characters, and aim for 3. When a topic doesn't fit, split it into two paragraphs instead of cutting what matters.

Cut every sentence that adds nothing for the exam. That includes filler ("which changed constantly"), staged phrases ("you see, what makes it worth choosing is"), version trivia ("opt-in since 1.20"), and paragraphs that don't connect to the ones around them. Drop details that need a long explanation and aren't on the exam (the CCA post dropped BIG TCP).

### The first paragraph says what it is and what it is for

Open every domain with a plain answer to "what is it and what is it for", strictly that, then its advantage and why the exam's subject uses it. Start with "X is ...", not with what X lets you do, its history, or "it's optional". For example, "eBPF is a Linux kernel technology that lets you run custom programs in kernel space when an event hits a hook, such as a system call or a packet arriving."

A feature claim has to say why it matters. "Cilium uses eBPF" isn't enough, so say what that buys the reader, such as filtering by identity instead of IP, which keeps policies fast at scale.

Name nothing before it is introduced. If a component appears before its own section, say what it is in a few words and link the section.

### High level over exact

Explain low-level material at a high level, in little text, and leave the details to a table or a link. For example, eBPF helpers get one short sentence about what they are for, then a small table.

Explain a flow by its concrete hops in one direction, such as a packet leaving the pod's `eth0` through the veth pair to `lxc`, then `cilium_vxlan`, then the node's `eth0`. Leave NAT and other mechanics out unless the exam asks for them.

When a domain needed a separate post to make sense, link that post inside the domain's section ("I needed a whole post for this domain, [title](...)"), not in the introduction.

### Names, bold, and links

A paragraph about a component starts with its name in bold, then what it is in the cluster and what it is for, as in "**cilium-agent** is a DaemonSet (named `cilium`) that watches the kube-apiserver ...". Later mentions use backticks, not bold.

Mode names, such as IPAM modes and routing modes, are bold at first mention and link to their own documentation page.

Link the first mention of every resource kind (NetworkPolicy, CiliumNetworkPolicy, CiliumClusterwideNetworkPolicy), every specific term (veth pair, a syscall such as `openat`, a macro such as `SEC()`), and every Helm value. Helm values link to the project's Helm reference page, such as https://docs.cilium.io/en/stable/helm-reference/ for Cilium.

The Architecture domain names the main components, then says in one paragraph that optional ones exist, what each is for, and which section covers it.

### Code blocks carry the explanation

When a configuration explains a concept better than prose, introduce it in one sentence ("Let's see a CiliumNetworkPolicy in practice.") and put the explanation in the block. Don't add a paragraph after it that walks through the lines.

Write comments at the end of the line, short and aligned in one column. Show alternatives as commented-out lines with their own comment, such as the other entities under `fromEntities`. In resources that split roles, comment what each one defines, such as listeners and TLS in a Gateway and hostnames and paths in an HTTPRoute.

Prefer one complete example over two partial ones. The CCA post uses a single CiliumNetworkPolicy with allow, L7, deny, DNS, and FQDN rules instead of a CNP and a CCNP.

### Tables

Keep tables small, about five rows, with only the items that relate to the exam, plus a link to the full list. Put one item per line in a cell (`<br>` between them), and link each item to its documentation. A sentence that introduces a table goes before the table.

## Hands-On Exams

The CKAD, CKA, CKS, LFCS, ICA, and CNPE are taken in a terminal, so their revision follows this format instead of the domain blocks and the prose style above. It is the format for every practical exam. Each domain has a short theory first and then the tasks, so the reader understands the pieces before solving with them.

The [CNPE Revision](/blog/2027/2027-01-10-cnpe-revision.md) is the reference implementation, built from mock questions. The [CKAD](/blog/2026/2026-12-22-ckad-revision.md), [CKA](/blog/2026/2026-12-23-cka-revision.md), and [CKS](/blog/2026/2026-12-24-cks-revision.md) Revisions show it with imperative commands, and the [ICA Revision](/blog/2026/2026-12-27-ica-revision.md) with documentation examples. These four have finished animations, and the CNPE doesn't yet. The LFCS Revision still has the older layout, without the theory, so don't copy its structure.

### Layout

1. The introduction sentence says the post covers the author's revision, organized by domain, with the theory that each task depends on, an animated diagram of it, the tasks the exam asks solved with the fastest command or documentation example, and a cheat sheet of exam cues for each domain. It doesn't mention key takeaways.
2. Right after it goes one quote line with the posts it depends on. The build places the table of contents after it. Don't expand the line into a paragraph of recommendations. Keep this text in every Kubernetes exam.

   ```markdown
   > _This post assumes the aliases and Vim techniques described in [Vim for Kubernetes Certification Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-15-vim-kubernetes-exams.md) and [Workstation Setup for Kubernetes Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md)._
   ```

3. One H2 per domain, with the anchor, the weight, and the conclusion in an italic quote line under it. No exam introduction and no author history in the first domain. Short first-person notes tied to a domain or a task stay, such as a task that cost time.
4. Each domain has these blocks, in this order, and no Key Takeaways or My Doubts. A doubt the author really asked goes into the prose or the Exam Cue, never into a block.

   ```markdown
   (<exam>-<domain>)=
   ## <Domain name> (<weight>%)

   > *<Conclusion of the Domain in Title Case>*

   <What the domain is about, in one short paragraph.>

   **[<Resource or concept>](<documentation>)**: it <what it does and what it is for>.

   **Draw It For Me**

   <the animation, or <TODO> until it exists>

   **» Task: <what the question asks, in the author's own words>**

   <The steps, then the YAML and the commands, then the check.>

   :::{dropdown} Exam Cue
   | Exam cue | What to remember |
   | --- | --- |
   :::
   ```

5. The tasks come from real or mock exam questions. Practice exam text (such as killer.sh) is paid and copyrighted, so paraphrase the task and use your own names (shop, web, api), never the question text, names, or solutions.
6. One `## Extra: <Exam> ... Cheatsheet` section with the commands that save time in every question and a table of the kinds that have no `create` command, or of the page to open for each task, with the documentation link to copy from. The LFCS has no such section.
7. Domains that depend on another practical post link to it instead of repeating it (the CKA links the CKAD for Deployments, Helm, and NetworkPolicy, and the CKS links the CKA for the upgrade).

### From the Questions to the Post

Start from the questions, not from the curriculum. Read all of them, merge the ones that need the same solution into one task, and write down what each task needs the reader to know. That list is the theory of the domain. A topic that no question asks stays out of the body, even when the curriculum has it, and at most gets a row in the Extra section with a link to the post that covers it.

### Theory Before the Tasks

The theory is the foundation for the tasks of that domain, so it explains everything they need and nothing they don't. Write it in practical language, saying what each thing is for ("it decides where a request goes") and how the parts connect, in short paragraphs. Use the KodeKloud course and the official documentation as sources, and trust the documentation when they disagree.

Each resource, mode, or concept opens its own paragraph with a bold linked label and a colon. Two that only make sense together, such as Role and RoleBinding, share one. Tools, such as Helm, Trivy, or Gatekeeper, are plain links, without bold, even when they open the paragraph. Every term has a link to the documentation, and a default is stated as one.

Between the theory and the first task goes one `**Draw It For Me**` animation per domain, which explains the theory and not the tasks. It follows the [Draw It For Me](#draw-it-for-me) rules, with the same resource names, namespaces, and ports as the tasks. The animations are the last step and only start when the author asks. Until then, write `<TODO>` under the label.

At the end, compare the theory with the tasks and remove what appears in both. The "what" and the "why" stay in the theory, and the "how" stays in the task. The Exam Cue can repeat a fact, since it's the cheat sheet.

### Tasks

The tasks have only the solution. The prose before the code is one or two short paragraphs with what the code doesn't show, such as which page to open, which example to copy, by its name or step number, which file to paste it into, which fields have no flag, what to change or delete, and the mistake the question sets up. Name what the page leaves out, such as a `metadata` that was cut. A sentence that says what a resource is belongs in the theory.

Prefer, in this order, the imperative command (`kubectl create`, `set`, `label`, `expose`), a generated YAML (`--dry-run=client -o yaml`) edited in Vim, `kubectl edit` on the live object, a similar kind with the `kind` changed (a Deployment into a DaemonSet), and a documentation page to copy. Avoid `kubectl patch` with JSON, since nobody memorizes it in the exam. Use `kubectl edit` or the documentation example instead. Tools without imperative commands, such as Istio or Tekton, start from the documentation example.

When there is no imperative command, say so and name the shortcut, with the link to the exact page or anchor and the fields to edit. Copy-from-docs YAML stays in the post only when the edits are non-trivial, and it is the complete file after the edits, with comments at the end of the line. The commands after it start with the `kubectl apply` of that file.

Give the command that checks the result right after the one that changes it (`aa-status`, `etcdutl snapshot status`, `kubectl get hpa`, `grep Seccomp /proc/1/status`). Include the failure path the exam uses, such as a manifest edit that takes the kube-apiserver down, and how to see it.

Never state a command, flag, path, or version without being sure it exists. Check each documentation link, since pages move.

### Moving an Older Post to This Format

Move the text and leave the solutions alone. The definitions scattered in the tasks go to the theory of the domain, and what stays in each task is the steps. Commands, YAML, Exam Cue tables, and the author's first-person notes don't change, so compare the code blocks and the tables with the previous version at the end. Update the introduction sentence and the description in all the places that repeat it.

### Code blocks

In `bash` blocks, put the comment on its own line above the command, never at the end of the line, with a blank line between each comment and command pair. Write the comment as what the command does or what to edit. A command that needs several lines keeps one comment above the whole command. In YAML blocks the comments stay at the end of the line, aligned.

### Exam Cue

Rows pair the task with the command or shortcut that solves it, plus the defaults and paths the exam asks about.

## Exam Cue

The Exam Cue is the cheat sheet of each domain and should be generous. Each row pairs a cue the exam uses with what to remember, in a few words. State defaults explicitly, since the exam asks about them, and verify each one. Quote a statement the exam may present as true when it's false, and answer "False." with the reason.

## My Doubts

My Doubts holds the questions the author really asked while studying, including the ones asked in the chat while editing the post (for example, how Hubble shows HTTPS traffic). Never invent a doubt.

Add each doubt to the domain's My Doubts as soon as the author asks it in the chat, without being told to, in the domain it belongs to. Questions that only request a link or an edit are not doubts.

Each question and its answer form one blockquote, with the question in bold and the answer in italics on the next line:

```markdown
> **Does the verifier forbid every loop?**
> *Only unbounded ones. A loop with a limit is allowed.*
```

Keep answers to one or two short sentences, and leave a blank line between blockquotes.

## Draw It For Me

Every domain section has one animation, and Extra sections have none. It follows the "Animated diagrams" scheme in [blog-layout.md](./blog-layout.md).

The animation covers everything the section explains, in the same order. Each paragraph, code example, and main exam cue becomes a step, and the steps use the same names and values as the text, such as the same namespace, pod names, ports, and IPs. Use the documentation IP ranges (192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24) for external addresses.

The kicker reads `Domain N · <Name> · NN%`, with the official number and weight. Each caption is one or two short sentences, about 110 characters at most, with no colon in the middle and no dashes.

Arrows never cross boxes or labels, and text never overflows its box. Before publishing, look at the last frame of every step and fix what overlaps.

The alt text is one sentence about the layout followed by the step captions, in order.

Whenever a text change affects what an animation shows, update the animation in the same request, and remove step files left over when the step count drops.

## Technical Accuracy

Don't apply what the author says without checking it. Analyze each statement, verify it against the official documentation, and say so when it's wrong or imprecise before writing it. The author asked for this explicitly.

Once the content settles, review the whole post for technical errors and wrong claims, fix them, and update the animations that show them.

## Rejected Formats

The author tried these and didn't want them.

- Flash cards for each paragraph.
- A post-wide Key Takeaways section.
- Domain order by exam weight.
- Prose explanations of a configuration under its code block.
- Two partial examples of the same resource where one complete example fits.
