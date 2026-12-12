# Contributing

This guide explains how you can take part in the CBOM Profiles Working Group and how a
suggestion becomes part of the work. You do not need to install anything or use a command line.
Most participation happens on GitHub in the browser, and you can send suggestions by email.

## Where the work stands

The Release 1 publications record the methodology, the example profiles and the positions the
working group has taken so far. They are Working Draft 0.1 and are open for comment. Decision
0027 sets the rule for what happens next:

- Every decision taken before Release 1 is closed by the publications.
- New questions start in the register of questions raised after Release 1,
  [`questions-after-release-1.md`](questions-after-release-1.md).
- When the publications are issued, they move to the PKI Consortium platform and are governed
  there. The repository then keeps the methodology pages, profiles, examples and tools consistent
  with them. The repository is tagged `release-1` at that point.

You can download the publications from the [website](https://pkic.github.io/cbom/), and read their
Markdown sources in [`publications/src`](publications/src).

## How you can contribute

| You want to | Do this |
|---|---|
| Comment on a publication or an application-domain document | Open an issue with the *Comment on the drafts* template. Name the document and the section, say what is wrong or unclear, and propose a change if you have one. |
| Report a defect in a profile, an example or a tool | Open an issue with the *Defect* template. Give the commands and files that reproduce it, what happened and what you expected. |
| Suggest a tool for the tooling registry | Open an issue with the *Suggest a tool* template, or email the details to **cbom@lists.pkic.org**. Include a link to where the tool's maintainer states that it works with CBOMs. |
| Suggest a reference for the reference register | Open an issue with the *Suggest a reference* template, or email **cbom@lists.pkic.org**. Include a link to the document itself. |
| Explore an idea that is not yet a concrete proposal | Start a [Discussion](https://github.com/pkic/cbom/discussions). It can become an issue later. |
| Change a file yourself | Open a pull request. The section on pull requests below explains what a pull request needs. |

The most useful issues are specific. "Section 6.7 says a document conforms when every MUST rule
holds, but it does not say what happens to a withheld value" is easier to act on than "the
conformance chapter is unclear". If you found the problem by running a tool, include the command
and the output.

## How a suggestion becomes a change

1. **Someone opens an issue.** A maintainer labels it and answers any question that has an answer
   already.
2. **A small fix goes straight to a pull request.** Typing errors, broken links and tool defects
   with a clear cause are fixed without further discussion.
3. **A question that changes a profile or a position goes into the register.** It gets an
   identifier (R2-nn), states where it came from, what is already settled and what is left, and
   later records its resolution.
4. **The working group decides by lazy consensus.** A maintainer posts a proposed decision in the
   issue and gives notice, normally seven calendar days. If nobody raises a substantive objection
   in that time, the decision stands. A substantive objection explains the problem and proposes
   an alternative; a preference alone is not enough.
5. **If there is an objection that the thread cannot resolve,** the chair takes the question to
   the next working-group call. The meeting notes record the outcome and any minority view.
6. **A decision that sets a lasting position gets a decision record** in
   [`decisions`](decisions), copied from [`decisions/0000-template.md`](decisions/0000-template.md).
   The record states the options, the decision and the reasons. The pull request that implements
   it links the record.

## Pull requests

- **Work in Markdown.** The publications are written in Markdown, and the Word files are built
  from it. Do not edit the Word files by hand.
- **Run the tests.** `bash tests/run-profile-tests.sh` checks every profile, example, tool and
  generated file. CI runs the same checks on every pull request, and a pull request must pass
  them before it is merged.
- **Regenerate what you change.** Every example CBOM, report and generated page is built by a
  script in [`tools`](tools). If you change a profile or a builder, run the builder rather than
  editing its output. [`tests/README.md`](tests/README.md) describes each check, and the test
  output names the script to run when a generated file is out of date.
- **Keep one change per pull request,** and link the issue it closes, for example
  "Closes #98".

## Calls and meetings

Working-group calls are part of the process. The [meetings page](https://pkic.github.io/cbom/meetings/)
lists past and upcoming calls, with agendas and recordings. A decision taken on a call is recorded
in the issue or the decision record it concerns, so that people who were not on the call can
follow it. [`CONTRIBUTING-meetings.md`](CONTRIBUTING-meetings.md) explains how maintainers keep
the meetings and presentations pages up to date.

## Guides for maintainers

- [`CONTRIBUTING-tooling.md`](CONTRIBUTING-tooling.md): how the tooling registry is maintained.
- [`CONTRIBUTING-references.md`](CONTRIBUTING-references.md): how the reference register is
  maintained.
- [`CONTRIBUTING-meetings.md`](CONTRIBUTING-meetings.md): how the meetings, presentations and
  polls pages are maintained.

If anything here is unclear, open a Discussion in the **General** category and ask.
