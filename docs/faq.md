---
layout: default
title: FAQ
permalink: /faq/
eyebrow: CBOM Profiles · Questions and answers
heading: Frequently asked questions
lede: Short answers to the questions people ask most often about CBOMs, profiles and the Release 1 publications. Each answer links to the section that holds the full text. Search, filter by area, or jump straight to a question.
---

{% assign faq = site.data.faq %}
{% assign total = faq.questions | size %}

<div class="controls faq-controls" id="controls">
  <div class="control-bar">
    <div class="search-wrap">
      <svg class="search-icon" viewBox="0 0 20 20" aria-hidden="true" focusable="false">
        <circle cx="9" cy="9" r="6" fill="none" stroke="currentColor" stroke-width="2"/>
        <line x1="13.5" y1="13.5" x2="18" y2="18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      </svg>
      <input type="search" id="q" placeholder="Search questions and answers… (press / to focus)" aria-label="Search questions and answers">
    </div>

    <select id="reader" aria-label="Show questions for a reader">
      <option value="">Any reader</option>
      {% for r in faq.readers %}
        <option value="{{ r[0] }}">{{ r[1] }}</option>
      {% endfor %}
    </select>

    <button type="button" class="faq-toggle" id="toggle-all">Expand all</button>
  </div>

  <div class="filter-row">
    <span class="filter-label">Area</span>
    {% for a in faq.areas %}
      {% assign n = faq.questions | where: "area", a.id | size %}
      <button class="chip" data-facet="area" data-value="{{ a.id }}">{{ a.label }} <span class="chip-count">{{ n }}</span></button>
    {% endfor %}
    <button class="chip clear" id="clear" hidden>Clear filters</button>
  </div>

  <p class="count" id="count">{{ total }} questions</p>
</div>

<nav class="faq-index" id="faq-index" aria-label="Jump to a question">
  <p class="faq-index-title">Jump to a question</p>
  <div class="faq-index-cols">
  {% for a in faq.areas %}
    {% assign qs = faq.questions | where: "area", a.id %}
    {% if qs.size > 0 %}
    <div class="faq-index-group" data-area="{{ a.id }}">
      <p class="faq-index-area">{{ a.label }}</p>
      <ul>
      {% for item in qs %}
        <li data-id="{{ item.id }}"><a href="#{{ item.id }}">{{ item.q }}</a></li>
      {% endfor %}
      </ul>
    </div>
    {% endif %}
  {% endfor %}
  </div>
</nav>

<div id="faq-results">
{% for a in faq.areas %}
  {% assign qs = faq.questions | where: "area", a.id %}
  {% if qs.size > 0 %}
  <section class="faq-group" data-area="{{ a.id }}" aria-labelledby="area-{{ a.id }}">
    <h2 class="group-heading" id="area-{{ a.id }}">{{ a.label }} <span class="group-count">{{ qs.size }}</span></h2>
    {% for item in qs %}
      {%- assign answer = item.a | markdownify -%}
      {%- capture haystack -%}{{ item.q }} {{ answer | strip_html }} {{ a.label }}{%- endcapture -%}
      <details class="faq-item" id="{{ item.id }}"
               data-area="{{ item.area }}"
               data-who="{{ item.who | join: ' ' }}"
               data-search="{{ haystack | strip_newlines | downcase | normalize_whitespace | escape }}">
        <summary>
          <span class="faq-q">{{ item.q }}</span>
          {% if item.who %}<span class="faq-who">{% for w in item.who %}<span class="tag">{{ faq.readers[w] }}</span>{% endfor %}</span>{% endif %}
        </summary>
        <div class="faq-a">
          {{ answer }}
          <p class="faq-links">
            {% for l in item.links %}
              {%- assign first = l.url | slice: 0 -%}
              <a href="{% if first == '/' %}{{ l.url | relative_url }}{% else %}{{ l.url }}{% endif %}">{{ l.label }}{% unless first == '/' %} &#8599;{% endunless %}</a>
            {% endfor %}
            <a class="faq-permalink" href="#{{ item.id }}" title="Link to this question">#</a>
          </p>
        </div>
      </details>
    {% endfor %}
  </section>
  {% endif %}
{% endfor %}
</div>

<p class="empty" id="empty" hidden>No questions match those filters. Try a shorter search term, or
<a href="{{ site.repo.discussions }}">ask your question in a discussion</a>.</p>

<div class="callout faq-ask">
  <strong>Question not here?</strong> Ask it in a
  <a href="{{ site.repo.discussions }}">GitHub discussion</a> or on the mailing list,
  cbom@lists.pkic.org. Questions that come up more than once are added to this page from
  <a href="{{ site.repo.url }}/blob/main/docs/_data/faq.yml"><code>docs/_data/faq.yml</code></a>.
</div>

<script src="{{ '/assets/js/faq.js' | relative_url }}"></script>
