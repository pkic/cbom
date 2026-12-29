---
layout: default
title: Contributing
permalink: /contributing/
eyebrow: CBOM Profiles · Working Group
heading: Contributing
lede: You don't need to be a developer, and you don't need to install anything. Most participation happens on GitHub in the browser; suggesting a reference is a simple email.
---

There are a few ways to take part, depending on what you want to do. Pick whichever fits —
none of them requires editing files or using a command line.

<div class="card-grid contrib-grid">
  <div class="feature-card">
    <span class="card-kicker">Most common</span>
    <h3>Comment on the drafts</h3>
    <p>Release 1 is open for comment. To report an error or ask a question about a
       publication, a profile, an example or a tool, open an issue on GitHub. Say which
       document and section you mean.</p>
    <a class="card-cta" href="{{ site.repo.issues }}">Go to issues &#8599;</a>
  </div>
  <div class="feature-card">
    <span class="card-kicker">Open-ended</span>
    <h3>Start a discussion</h3>
    <p>For a topic that hasn't narrowed to a single decision yet, open a
       <a href="{{ site.repo.discussions }}">Discussion</a>. It can be promoted to an aspect
       issue once it's ready to converge.</p>
    <a class="card-cta" href="{{ site.repo.discussions }}">Go to discussions &#8599;</a>
  </div>
  <div class="feature-card">
    <span class="card-kicker">By email</span>
    <h3>Suggest a reference</h3>
    <p>Spotted a standard, regulation or guidance we should track? Send a short note to the
       working-group mailing list — no GitHub account needed.</p>
    <a class="card-cta" href="#suggest-a-reference">How to suggest one &#8595;</a>
  </div>
  <div class="feature-card">
    <span class="card-kicker">By email</span>
    <h3>Suggest a tool</h3>
    <p>Know software that produces, reads or checks CBOMs? Send a link to where its maintainer
       says so, and it can be added to the tooling registry.</p>
    <a class="card-cta" href="#suggest-a-tool">How to suggest one &#8595;</a>
  </div>
  <div class="feature-card">
    <span class="card-kicker">On GitHub</span>
    <h3>Add a real example</h3>
    <p>Do you know an open-source product well? Describe it, run it and measure it, starting from an
       example that already exists.</p>
    <a class="card-cta" href="{{ '/examples/' | relative_url }}#own">How to add one &#8594;</a>
  </div>
</div>

## Discuss the methodology

The Release 1 publications record the decisions the working group has taken so far. New work
starts from them. To take part:

- **Catch up.** Read the [Release 1 publications]({{ '/' | relative_url }}#publications), and
  look at the open [issues]({{ site.repo.issues }}) and [Discussions]({{ site.repo.discussions }})
  to see what is being worked on now. Open one and read from the top: the first post states
  the question, and the comments are the conversation so far.
- **Weigh in.** Scroll to the bottom of any issue or discussion, type in the comment box, and
  click the green button. To signal quick agreement without writing, use a reaction emoji.
- **Raise a new point.** For a comment on a publication or a defect in a profile, example or
  tool, open the [Issues]({{ site.repo.issues }}) tab, click **New issue** and choose the
  *Comment on the drafts* or *Defect* template. For an idea that is not yet a concrete
  proposal, open [Discussions]({{ site.repo.discussions }}) and click **New discussion**. If you
  are unsure, start a Discussion: it can become an issue later.

We keep **deliberation** (issues and discussions), **decisions** (records in `/decisions`), and
the **artifact** (the spec text, changed by pull request) deliberately separate, and we work by
lazy consensus. The full lifecycle is in [CONTRIBUTING.md]({{ site.repo.url }}/blob/main/CONTRIBUTING.md).

## Suggest a reference

The [reference register]({{ '/references/' | relative_url }}) is curated by the working group.
**You don't edit it directly** — instead, send the details to the CBOM mailing list and a
maintainer will review the suggestion and fold it in.

<div class="callout">
  <strong>Email:</strong> <a href="mailto:cbom@lists.pkic.org?subject=CBOM%20reference%20suggestion&amp;body=Document%20title%20%26%20number%2Fversion%3A%0APublisher%20%2F%20organisation%3A%0APublication%20date%3A%0ALink%20to%20the%20primary%20source%3A%0AWhy%20it%20matters%20for%20CBOM%20work%20(and%20does%20it%20name%20a%20format%3F)%3A%0A">cbom@lists.pkic.org</a>
  <span class="muted"> — subject line “CBOM reference suggestion”.</span>
</div>

To make the suggestion easy to add, please include:

- The document's **title** and its number or version (e.g. *BSI TR-03183-2 v2.1.0*)
- The **publisher or organisation**
- The **publication date**
- A **link** to the primary source (the publisher's own page, not a mirror or vendor summary)
- One or two lines on **why it matters** for CBOM work — and, importantly, whether it requires
  a cryptographic inventory and whether it **names a format**

<p class="toolbar">
  <a class="btn btn-ghost" href="mailto:cbom@lists.pkic.org?subject=CBOM%20reference%20suggestion&amp;body=Document%20title%20%26%20number%2Fversion%3A%0APublisher%20%2F%20organisation%3A%0APublication%20date%3A%0ALink%20to%20the%20primary%20source%3A%0AWhy%20it%20matters%20for%20CBOM%20work%20(and%20does%20it%20name%20a%20format%3F)%3A%0A">Email a reference suggestion &#8599;</a>
  <a class="btn btn-ghost" href="{{ '/references/' | relative_url }}">See the register</a>
</p>

<p class="muted">
  Prefer GitHub? You can also open an issue on the
  <a href="{{ site.repo.issues }}">repository</a> with the same details — whichever is easier
  for you.
</p>

## Suggest a tool

The [tooling registry]({{ '/tooling/' | relative_url }}) lists software that works with CBOMs. As
with references, **you don't edit it directly**: send the details to the mailing list and a
maintainer will add it. Suggestions for your own organisation's tools are welcome, and are held to
the same rule as any other.

<div class="callout">
  <strong>Email:</strong> <a href="mailto:cbom@lists.pkic.org?subject=CBOM%20tool%20suggestion&amp;body=Tool%20name%3A%0AMaintainer%3A%0ALink%20to%20the%20repository%20or%20product%20page%3A%0ALink%20to%20where%20the%20maintainer%20states%20CBOM%20support%3A%0AWhat%20it%20does%20with%20a%20CBOM%20(generate%2C%20consume%2C%20validate%2C%20convert%2C%20analyse)%3A%0AFormats%20and%20versions%3A%0AOpen%20source%20or%20commercial%3A%0A">cbom@lists.pkic.org</a>
  <span class="muted"> — subject line “CBOM tool suggestion”.</span>
</div>

Please include:

- The tool's **name** and **maintainer**
- A link to its **repository or product page**
- A link to **where the maintainer states CBOM support** — this is what gets a tool listed. A press
  release or a third-party article is a good lead, but the statement has to come from the
  maintainer's own material
- **What it does with a CBOM** — generate, consume, validate, convert or analyse — and the
  **formats and versions** it names
- Whether it is **open source** (and under which licence) or **commercial**

A listing is not an endorsement and is not a conformance result: the working group does not test
the tools it lists.

## Come to a meeting

The [Meetings]({{ '/meetings/' | relative_url }}) page lists what is coming up and what the group
has already worked through. An upcoming meeting carries its agenda, so you can see whether a
topic you care about is being taken before you decide to attend; a past one carries the recording
where one was made, and the [slides]({{ '/presentations/' | relative_url }}) presented, which you
can download.

Meetings are open to working group members — see the [working group page]({{ site.wg.url }}) for
how to join. Nothing on this page other than this section needs a meeting: the aspects, the
discussions and the reference suggestions all work asynchronously, and that is where most of the
work happens.

## Edit the specification (optional, later)

When there is draft specification text to improve, you can propose a change straight from the
browser: open the file, click the pencil ✏️ icon, make your edit, and click **Propose
changes**. GitHub turns it into a pull request for others to review — you never touch a command
line.

<hr>

<p class="muted note">
  <strong>For maintainers.</strong> The register is a single data file,
  <a href="{{ site.repo.url }}/blob/main/docs/_data/references.yml"><code>docs/_data/references.yml</code></a>.
  Mailing-list suggestions are vetted and added following the field definitions and house rules
  in <a href="{{ site.repo.url }}/blob/main/CONTRIBUTING-references.md">CONTRIBUTING-references.md</a>.
  Meetings and presentations work the same way, from
  <a href="{{ site.repo.url }}/blob/main/docs/_data/meetings.yml"><code>docs/_data/meetings.yml</code></a> and
  <a href="{{ site.repo.url }}/blob/main/docs/_data/presentations.yml"><code>docs/_data/presentations.yml</code></a>,
  under <a href="{{ site.repo.url }}/blob/main/CONTRIBUTING-meetings.md">CONTRIBUTING-meetings.md</a>.
  The tooling registry is
  <a href="{{ site.repo.url }}/blob/main/docs/_data/tooling.yml"><code>docs/_data/tooling.yml</code></a>,
  under <a href="{{ site.repo.url }}/blob/main/CONTRIBUTING-tooling.md">CONTRIBUTING-tooling.md</a>.
</p>
