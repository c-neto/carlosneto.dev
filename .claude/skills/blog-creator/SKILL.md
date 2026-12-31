---
name: blog-creator
description: Writing skill for carlosneto.dev, with the author's text conventions in written-directives.md. Use it on EVERY request that writes or edits text in this repository, including small ones like "rewrite this sentence", "add this to the post", "mention X in section Y", or "this paragraph sounds wrong". Edit mode applies the conventions to the requested passage and finishes with the humanizer skill. New-post mode runs the interview, /blog write, /blog analyze, 3 refactor rounds, and humanizer. Exam revision posts (such as CCA Revision) also follow exam-revision-directives.md. Use new-post mode when the user invokes /blog-creator or asks to create a new blog post. Also use it before any git commit in this repository, since every commit must follow Conventional Commits (see the Commits section).
---

# Blog Creator

This blog shares the author's own experience with the subjects, not generic technical guides. Every post must carry the author's personality: what they ran into, what they decided, what went wrong, and what they think.

The skill has two modes. Both follow [written-directives.md](./written-directives.md), the author's text conventions. Read it before writing or changing any text, even a single sentence.

Exam revision posts, such as the CCA Revision, also follow [exam-revision-directives.md](./exam-revision-directives.md). It sets their layout (one section per exam domain, with an animation, Key Takeaways, Exam Cue, and My Doubts, plus Extra cheatsheets), the short-paragraph style, and the animation rules. Read it in both modes whenever the post is a revision for a certification exam, new or existing. For hands-on exams taken in a terminal (CKAD, CKA, CKS, LFCS, ICA, CNPE), its "Hands-On Exams" section replaces that layout with the practical one. Each domain has a short theory guided by the exam questions, one animation, the tasks with the fastest way to do each one, and the Exam Cue.

## Edit Mode

Use this mode when the author asks to edit, rewrite, add, or remove a passage of an existing post or page. It is the default for any request that changes text and is not a new post.

1. Read [written-directives.md](./written-directives.md) in this turn, even if it was read earlier in the conversation, since the author may have changed it. For an exam revision post, read [exam-revision-directives.md](./exam-revision-directives.md) too.
2. Read the current version of the file around the passage. The author often edits files between requests, so never rely on an earlier read.
3. Change only what the author asked for. Keep the surrounding text, unless the change makes it inconsistent (for example, "my main motivation" when a second motivation is added). When the request is a rewrite or refactor of a post, or touches its introduction, also apply the opening sentence rule from Post Rules. If the introduction is not a single sentence that follows that rule, rewrite it, and move any context it held into the first section.
4. Before saving, check the new text against the hard rules at the end of [written-directives.md](./written-directives.md). Then check the language and style rules, such as no colons in the middle of a sentence, no bullets in the body, and no first person in Key Takeaways.
5. Run the `humanizer` skill on the changed passage as the last step. Use the rest of the same post as the voice sample. Pass only the passage, not the whole post, and keep its meaning and the author's wording where they asked for it. Check the result against [written-directives.md](./written-directives.md) again, since the humanizer can reintroduce what the directives forbid. If the `humanizer` skill is not available in the session, stop and tell the author instead of skipping the step.
6. Reply with the final text quoted and a short note on the choices that changed the meaning or tone. If the request is ambiguous (for example, "this sentence" without saying which one), say which passage was changed.

Do not run the interview, `/blog write`, or `/blog analyze` in this mode unless the author asks.

## New-Post Mode

The flow below exists to collect the author's material before any writing starts. Follow the steps in order. Do not skip a step, and do not start writing before the interview is done.

## Step 1: Get the Draft

Ask the author for a draft: an open text where they describe, loosely, what the post is about. Offer two options:

- Write the draft in the chat.
- Use a file from the repository.

Wait for the answer. Read the chosen file completely if the author picks one.

## Step 2: Interview the Author

Analyze the draft and identify where it reads like a generic guide instead of the author's experience. Then ask **at least 3 questions** about the author's personal experience with what they wrote. Good questions ask for:

- The real situation that led to the topic (the incident, the project, the cost problem).
- Decisions the author made, the alternatives they rejected, and why.
- What went wrong, what surprised them, or what they would do differently.
- Concrete numbers from their environment (cluster size, data volume, cost, time), only if they have them.
- Their opinion on the trade-offs.

Ask the questions as open text in the chat and wait for the answers. Ask follow-up questions when an answer opens a better story. Do not proceed until the author has answered.

The answers are the source of every first-person statement in the post. Never invent experiences, incidents, numbers, or opinions. If something is missing, ask.

For an exam revision post, also ask the questions in "Purpose and Sources" of [exam-revision-directives.md](./exam-revision-directives.md): whether the author took the exam, whether they ran labs, which domains needed a separate post, and which real exam or mock questions the post must answer.

## Step 3: Create the Post File

- Get today's date with `date +%F`. The post uses the date it was created.
- Create the file at `blog/<YEAR>/<YYYY-MM-DD>-<slug>.md`, with a short kebab-case slug.
- Diagrams, if any, go in `_static/<YEAR>/<YYYY-MM-DD>/`. Every animation follows the scheme in the "Animated diagrams" section of `blog-layout.md`: a folder of step WebPs with `steps.json`, embedded with the `animation` directive.

## Step 4: Write with /blog write

The writing must be done with the `blog-write` skill (`/blog write`). Pass it:

- The draft from Step 1 and the interview answers from Step 2, labeled as the author's own material.
- The target file path from Step 3.

The repository layout wins over `blog-write` conventions:

- Use the frontmatter from `blog-layout.md` exactly. Never add `image`, `slug`, `canonical`, `coverImage`, `ogImage`, or hero fields.
- No generated hero image and no paid image or audio calls.
- Markdown for Sphinx/MyST, not MDX.

## Step 5: Analyze with /blog analyze

Run the `blog-analyze` skill on the new file. Record the total score and the score of each category.

## Step 6: Refactor 3 Times

Do exactly 3 refactor rounds. In each round:

1. Pick the fixes from the latest analysis that raise the lowest-scoring categories.
2. Apply them to the post.
3. Run `blog-analyze` again and record the scores.

Constraints for every round:

- Keep the author's experience, opinions, and voice. Never trade them for points.
- Never add invented experience, statistics, or numbers. Statistics and technical claims need a real source, preferably official documentation.
- Keep the layout from `blog-layout.md` intact.
- Keep the opening sentence rule from Post Rules. The introduction stays a single sentence that starts directly with the subject and fits in two lines, with no second introductory paragraph, even when an analyzer suggests a different opening.
- Follow [written-directives.md](./written-directives.md). When an analyzer fix conflicts with a directive (for example, adding subsections or lists that break the explanatory prose), the directive wins.
- Some analyzer points are not worth chasing on this site: a frontmatter `slug` or `canonical`, hero images, and links added only to reach tier-1 domains. Skip those and say so.
- If a round lowers the score, revert that round's changes and try a different fix.

## Step 7: Report

Show the author:

- The path of the new post.
- A table with the scores from the first analysis and after each refactor round.
- The main changes of each round, and the analyzer suggestions that were skipped and why.
- Any claim that still needs a source or the author's confirmation.

## Commits

Every commit in this repository must follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/). This is mandatory, with no exceptions, whether the commit touches a post, a draft, a skill, a script, the CSS, or CI. Messages such as `wip`, `update`, `fix`, or `typo` alone are not allowed.

- Format the subject as `<type>(<scope>): <description>`, in English, imperative mood, lowercase, with no trailing period and at most 72 characters.
- Describe what the diff actually changes, not the work session. Read the staged diff before writing the message.
- Pick the type from the change:
  - `feat` for a new post or a new site feature (`feat(blog): add post on helm global values`).
  - `docs` for changes to the text of a post or page (`docs(fzf): rewrite terminal search problem section`).
  - `fix` for broken links, commands, code, typos, or wrong facts (`fix(fzf): fix FZF_CTRL_R_OPTS variable name`).
  - `style` for formatting and layout with no change in meaning, including CSS (`style(kubestronaut): quote thanks note`).
  - `refactor` for reorganizing or merging posts or code without changing behavior.
  - `chore` for renames, moves, deletions, drafts, skills, and tooling (`chore(otel): rename post to otel-foundation`).
  - `ci` for GitHub Actions workflows, and `build` for the Sphinx build, dependencies, and the Docker image.
- Use the post's short slug as the scope (`fzf`, `kubestronaut`, `otel`). Use `blog` when the commit touches several posts, and the area name (`site`, `skills`, `scripts`) for files that are not posts.
- Split unrelated changes into separate commits instead of describing several changes in one subject. If one commit must cover several things, use the most significant type and summarize the rest in the body.
- Add a body only when the subject is not enough, separated from the subject by a blank line.
