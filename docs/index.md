---
layout: home
title: Overview
---

{% assign refs = site.data.references.references %}
{% assign total = refs | size %}
{% assign jset = refs | map: "jurisdiction" | uniq | size %}
{% assign ntools = site.data.tooling.tools | size %}

<section class="hero">
  <div class="wrap hero-inner">
    <p class="eyebrow">PKI Consortium · Working Group</p>
    <h1 class="hero-title">CBOM&nbsp;Profiles<br><span class="accent">a neutral methodology for cryptography bills of materials</span></h1>
    <p class="hero-lede">
      The working home of the PKI Consortium CBOM Profiles Working Group. We are developing a
      single deliverable: a vendor-neutral, format-independent methodology for defining CBOM
      <em>profiles</em> — one that any sector can follow and that maps cleanly onto both
      CycloneDX and SPDX.
    </p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="{{ '/methodology/introduction.html' | relative_url }}">Read the methodology</a>
      <a class="btn btn-ghost" href="{{ '/examples/' | relative_url }}">See real examples</a>
      <a class="btn btn-ghost" href="{{ '/checker/' | relative_url }}">Check your CBOM</a>
      <a class="btn btn-ghost" href="#publications">Download the publications</a>
      <a class="btn btn-ghost" href="{{ site.wg.charter }}">Read the charter</a>
    </div>
    <dl class="hero-stats">
      <div><dt>3</dt><dd>Release 1 publications</dd></div>
      <div><dt>{{ ntools }}</dt><dd>tools listed</dd></div>
      <div><dt>{{ total }}</dt><dd>reference sources</dd></div>
      <div><dt>{{ jset }}</dt><dd>jurisdictions tracked</dd></div>
    </dl>
  </div>
</section>

<section class="wrap cards-section" id="publications">
  <div class="section-head">
    <h2>Release 1 publications</h2>
    <p>Working Draft 0.1, for comment. Each publication can be downloaded as a Word document.</p>
  </div>
  <div class="card-grid">
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Publication-1-Foundations.docx' | relative_url }}" download>
      <span class="card-kicker">Publication 1</span>
      <h3>Foundations</h3>
      <p>The problem that CBOM profiles solve, the scope of the methodology, the terms that all
         three publications use, and the reasons why CBOM data is difficult to use today.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Publication-2-Profiles-and-conformance.docx' | relative_url }}" download>
      <span class="card-kicker">Publication 2</span>
      <h3>Profiles and conformance</h3>
      <p>The model, how a profile and its rules are written, the attribute catalogue, profile
         families, conformance and claims, facts and judgements, confidentiality and context
         pointers.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Publication-3-Applying-the-methodology.docx' | relative_url }}" download>
      <span class="card-kicker">Publication 3</span>
      <h3>Applying the methodology</h3>
      <p>How to write a profile and encode it in a format, how versions and governance work,
         and the use cases, profile families and related work, with the supporting tools.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
  </div>
</section>

<section class="band" id="real-examples">
  <div class="wrap">
    <div class="section-head">
      <h2>Real examples</h2>
      <p>CBOMs of real open-source software that we built, ran and measured. Copy one to start your own.</p>
    </div>
    <div class="card-grid">
      {% include example-cards.html %}
    </div>
  </div>
</section>

<section class="wrap cards-section">
  <div class="section-head">
    <h2>Application domain documents</h2>
    <p>Drafts that apply the methodology to one sector each. Each can be downloaded as a Word document.</p>
  </div>
  <div class="card-grid">
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-Operational-technology.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.3</span>
      <h3>Operational technology</h3>
      <p>What is specific to industrial control and substation automation: system records,
         certification impact, firmware and long equipment lifetimes, and the OT protocols
         that profiles need to cover.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-Telecommunications.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.1</span>
      <h3>Telecommunications</h3>
      <p>How the methodology applies to operator networks, network equipment vendors and
         regulators, building on the existing paper CBOM for Telecommunications v1.0.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-SaaS-and-cloud-services.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.1</span>
      <h3>SaaS and cloud services</h3>
      <p>How a customer can obtain cryptographic facts about a service that it does not operate,
         including service records, key custody and shared tenancy.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-Financial-services.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.1</span>
      <h3>Financial services</h3>
      <p>How the methodology applies to payments, interbank messaging and HSM estates: key
         hierarchies, payment schemes as shared-trust systems, and running the Triple DES
         retirement and the post-quantum migration together.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-HSMs-and-key-management.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.1</span>
      <h3>HSMs and key management</h3>
      <p>How the methodology applies to HSMs, cloud key management services and software vaults:
         validated modes, key hierarchies with hardware or software roots, and moving keys between vendors.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-Healthcare.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.1</span>
      <h3>Healthcare</h3>
      <p>How the methodology applies to medical devices, clinical systems and health information
         exchange, where devices live long and health data must stay confidential for decades.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-Automotive.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.1</span>
      <h3>Automotive</h3>
      <p>How the methodology applies to vehicles, updates, vehicle-to-everything communication and
         charging, where constrained ECUs and update verifiers decide what can migrate.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-Identity.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.1</span>
      <h3>Identity</h3>
      <p>How the methodology applies to identity providers, authenticators, digital identity wallets
         and relying parties, where one signing key is checked by many verifiers.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-Defence-and-national-security.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.1</span>
      <h3>Defence and national security</h3>
      <p>How the methodology applies to products bought for national security systems, long-lived
         platforms and coalition links, where the buyer sets the suite and much is disclosed only in confidence.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
    <a class="feature-card" href="{{ '/assets/publications/CBOM-Profiles-Application-domain-PKI-and-trust-services.docx' | relative_url }}" download>
      <span class="card-kicker">Working Draft 0.1</span>
      <h3>PKI and trust services</h3>
      <p>How the methodology applies to certificate authorities, trust service providers, timestamping,
         code signing and certificate lifecycle management, where the hierarchy sets the order of migration.</p>
      <span class="card-cta">Download (Word) &#8595;</span>
    </a>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <div class="section-head">
      <h2>What we're building</h2>
      <p>A profile, not another format.</p>
    </div>
    <div class="lead-columns">
      <p>
        A <strong>CBOM profile</strong> is a constrained, use-case-specific specification of
        what a Cryptography Bill of Materials should contain, how its fields are interpreted,
        and what validation rules apply. Our methodology describes how to define one —
        independently of any single base standard.
      </p>
      <p>
        Profiles are designed to <strong>map onto existing BOM standards</strong> such as
        CycloneDX and SPDX rather than compete with them. The PKIC output is intended to become
        the reference any industry consults when creating a CBOM profile for a particular use
        case.
      </p>
    </div>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <div class="section-head">
      <h2>The methodology, worked through</h2>
      <p>The draft, explained against a subject anyone can check.</p>
    </div>
    <div class="lead-columns">
      <p>
        The <a href="{{ '/methodology/' | relative_url }}">methodology documentation</a> sets out the
        approach in full and applies it to one real product: the <strong>Keycloak 26.7.3</strong>
        identity server. The vendor's product record and an illustrative operator's deployment
        records are expressed in CycloneDX 2.0 and checked against a family of small,
        product-independent profiles. Some records conform and some do not, and you can run the
        check yourself.
      </p>
      <p>
        It covers the vocabulary the methodology rests on, how a profile is written and validated,
        how the same profile maps onto CycloneDX and SPDX, how cryptographic weakness is
        communicated alongside a CBOM rather than inside one, what happens to older CBOM files, and
        how profiles are governed over time. Start with
        <a href="{{ '/methodology/introduction.html' | relative_url }}">the introduction</a>, the
        <a href="{{ '/methodology/model.html' | relative_url }}">model</a>, the
        <a href="{{ '/methodology/profile.html' | relative_url }}">profile itself</a>, or the
        <a href="{{ '/methodology/demo.html' | relative_url }}">interactive conformance check</a>.
      </p>
    </div>
  </div>
</section>

<section class="wrap cards-section">
  <div class="section-head">
    <h2>Explore the project</h2>
    <p>Ten places to dig in.</p>
  </div>
  <div class="card-grid">
    <a class="feature-card" href="{{ '/methodology/' | relative_url }}">
      <span class="card-kicker">Working draft</span>
      <h3>Methodology</h3>
      <p>The deliverable itself — profiles, the relationship model, format mappings and
         governance — with a worked Keycloak example and a conformance check you can run.</p>
      <span class="card-cta">Read the methodology &#8594;</span>
    </a>
    <a class="feature-card" href="{{ '/examples/' | relative_url }}">
      <span class="card-kicker">{{ site.data.examples.examples | size }} products measured</span>
      <h3>Real examples</h3>
      <p>What real software can do, what a server permits and what it negotiates, with the records to
         copy and the commands to check your own server.</p>
      <span class="card-cta">See the examples &#8594;</span>
    </a>
    <a class="feature-card" href="{{ '/use-cases/' | relative_url }}">
      <span class="card-kicker">3 worked · 2 drafted</span>
      <h3>Use cases</h3>
      <p>Every purpose a profile has been proposed for, in four groups: disclosure, change
         planning, operation and assurance. PQC migration, procurement and deployment disclosure are worked
         on Keycloak with published profiles; IoT device estates and substation automation are drafted;
         the rest are described or held as placeholders.</p>
      <span class="card-cta">See the use cases &#8594;</span>
    </a>
    <a class="feature-card" href="{{ '/training/' | relative_url }}">
      <span class="card-kicker">16 modules ready</span>
      <h3>Training</h3>
      <p>Short interactive modules that follow the methodology, 10 to 15 minutes each, with a
         knowledge check at the end. The Foundation, Concepts and Applying it tracks are ready.
         Electives on use cases and sector examples follow.</p>
      <span class="card-cta">Start the training &#8594;</span>
    </a>
    <a class="feature-card" href="{{ '/references/' | relative_url }}">
      <span class="card-kicker">{{ total }} sources</span>
      <h3>References</h3>
      <p>The evidence base — standards, regulation and guidance the methodology aligns to,
         filterable by category, status and jurisdiction.</p>
      <span class="card-cta">Browse the register &#8594;</span>
    </a>
    <a class="feature-card" href="{{ '/methodology/regulation.html' | relative_url }}">
      <span class="card-kicker">14 instruments</span>
      <h3>Regulation</h3>
      <p>For each regulation and policy, whether a CBOM that conforms to a profile gives a
         reader the facts needed to show the instrument is met, clause by clause, with the gaps.</p>
      <span class="card-cta">See the coverage &#8594;</span>
    </a>
    <a class="feature-card" href="{{ '/tooling/' | relative_url }}">
      <span class="card-kicker">{{ ntools }} tools</span>
      <h3>Tooling</h3>
      <p>Software that generates, consumes, validates or analyses CBOMs, each linked to where its
         maintainer states CBOM support. A listing, not an endorsement.</p>
      <span class="card-cta">Browse the tools &#8594;</span>
    </a>
    <a class="feature-card" href="{{ '/meetings/' | relative_url }}">
      <span class="card-kicker">Agendas and recordings</span>
      <h3>Meetings</h3>
      <p>When the group meets and what it plans to settle. Upcoming meetings carry an agenda;
         past ones carry the recording and the slides presented, ready to download.</p>
      <span class="card-cta">See the schedule &#8594;</span>
    </a>
    <a class="feature-card" href="{{ '/contributing/' | relative_url }}">
      <span class="card-kicker">No install required</span>
      <h3>Contributing</h3>
      <p>How to take part — join a discussion, raise an aspect topic, or suggest a reference by
         email. No command line, no YAML.</p>
      <span class="card-cta">Read the guide &#8594;</span>
    </a>
    <a class="feature-card" href="{{ site.wg.url }}">
      <span class="card-kicker">PKI Consortium</span>
      <h3>Working group</h3>
      <p>The charter, membership and standing of the CBOM Profiles Working Group within the
         PKI Consortium.</p>
      <span class="card-cta">Visit the working group &#8599;</span>
    </a>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <div class="section-head">
      <h2>Why a profile is needed</h2>
      <p>The gap the methodology fills.</p>
    </div>
    <div class="lead-columns">
      <p>
        Almost every jurisdiction now requires organisations to hold
        <strong>a cryptographic inventory</strong>. Almost none of them says what that
        inventory should look like.
      </p>
      <p>
        India's CERT-In guidelines are the exception that proves the rule — they name the CBOM
        outright. Everywhere else the obligation is stated and the format is left open. A
        neutral CBOM profile is what turns "keep an inventory" into something producers and
        consumers can actually exchange and verify. The <a href="{{ '/references/' | relative_url }}">reference register</a>
        is the evidence base for that argument.
      </p>
    </div>
  </div>
</section>

<section class="wrap cards-section">
  <div class="section-head">
    <h2>How we work</h2>
    <p>Deliberation, decision and artifact are kept deliberately separate.</p>
  </div>
  <div class="inside-grid">
    <div class="inside-item">
      <h3>Deliberation</h3>
      <p>The open argument — options, trade-offs and questions — lives in a GitHub
         <a href="{{ site.repo.issues }}">Issue</a> or
         <a href="{{ site.repo.discussions }}">Discussion</a>.</p>
    </div>
    <div class="inside-item">
      <h3>Decision</h3>
      <p>The agreed outcome, with its reasoning, is captured as a short record in the
         <code>/decisions</code> folder — the project's permanent memory.</p>
    </div>
    <div class="inside-item">
      <h3>Artifact</h3>
      <p>The specification text itself changes only through a pull request, so every edit is
         reviewed line by line. We work by lazy consensus.</p>
    </div>
  </div>
</section>

<section class="wrap cta-section">
  <div class="cta-panel">
    <div>
      <h2>Take part</h2>
      <p>You don't need to be a developer or install anything. If you can use a web forum, you
         can contribute fully — pick an aspect and say your piece.</p>
    </div>
    <a class="btn btn-primary" href="{{ '/contributing/' | relative_url }}">How to contribute</a>
  </div>
</section>
