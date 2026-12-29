# Emergat

`dist/` is the static site. We maintain the three home pages here and
generate the FAQ from the corresponding Orbidocs sources.

| Language | Home page | FAQ | Source in `orbidocs/doc/ops/faq/` |
|---|---|---|---|
| English | `dist/index.html` | `/faq/` | `emergat-faq.en.md` |
| Polski | `dist/pl/index.html` | `/pl/faq/` | `emergat-faq.pl.md` |
| Čeština | `dist/cs/index.html` | `/cs/faq/` | `emergat-faq.cs.md` |

## Refresh all three editions

Use Python 3.10 or later with `venv` and `pip`, and run these commands from
the root of this repository with a trusted Orbidocs checkout alongside it.

```sh
make faq
make check-faq
```

The first run installs the pinned build dependencies in `tmp/faq-venv/`.
Subsequent builds read the local files, including uncommitted edits. Neither
command fetches a Git branch or publishes the site. To use another checkout,
pass the same relative path to both targets, for example
`make faq check-faq ORBIDOCS=../other-checkout/orbidocs`.

- Edit the text, anchors, diagrams, mockups and voting controls in the
  source files listed above. Keep the `lang` field, question IDs, translated
  ballot messages and static results in sync. The generator preserves raw HTML.
- Edit the component styles and voting logic in
  `../orbidocs/styles/emergat-faq.css` and `../orbidocs/styles/emergat-faq.js`.
- Edit each home page to change its layout or FAQ link. The generator reuses
  the header, illustration and footer and points the language switcher at
  the other FAQ editions. The theme and FAQ palette belong in `dist/style.css`.

Regenerate after changing any source or home page layout. Keep all three
FAQ pages and the shared CSS and JavaScript in `dist/faq/` under version
control. Each edition uses the same two assets.
`make check-faq` reports missing or stale output without rewriting it.
Both targets check the home page links, languages, FAQ anchors, voting
controls and assets. They also flag common local filesystem paths in the
generated files. Use the browser check below to exercise the voting logic.

## Check locally

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open [the home page](http://127.0.0.1:8000/), follow the FAQ link and switch
languages. You should stay in the FAQ. Each back link and the Emergat name
should take you to the home page in the current language.

Try question 13 in [English](http://127.0.0.1:8000/faq/#p13),
[Polish](http://127.0.0.1:8000/pl/faq/#p13) and
[Czech](http://127.0.0.1:8000/cs/faq/#p13). The initial votes pass on day 30
and fall short of unanimity on day 91. Change Janek's vote to “Yes”, “Za”
or “Pro” and both decisions should pass. Reset the example to restore the
original votes. With JavaScript disabled both initial outcomes remain visible.
