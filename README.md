# Emergat

`dist/` is the static site. The English, Polish and Czech home pages are
maintained here. The Polish FAQ at `/pl/faq/` is generated from Orbidocs.

## Refresh the Polish FAQ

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

- Edit the text, anchors, diagrams, mockups and voting controls in
  `../orbidocs/doc/ops/faq/emergat-faq.pl.md`. The generator preserves raw HTML.
- Edit the component styles and voting logic in
  `../orbidocs/styles/emergat-faq.css` and `../orbidocs/styles/emergat-faq.js`.
- Edit the host layout and the link to the FAQ in `dist/pl/index.html`.
  The generator reuses the header, illustration and footer. The theme and
  FAQ palette belong in `dist/style.css`.

Regenerate after changing the source or the Polish page layout. Review the
three files under `dist/pl/faq/` together and keep them in version control.
`make check-faq` reports missing or stale output without rewriting it.
Both targets check the home page link, FAQ anchors, voting controls and
assets before writing. They also flag common local filesystem paths in the
generated files. Use the browser check below to exercise the voting logic.

## Check locally

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open [the Polish home page](http://127.0.0.1:8000/pl/), follow the FAQ link
and try [question 13](http://127.0.0.1:8000/pl/faq/#p13). The initial votes
pass on day 30 and fall short of unanimity on day 91. Set Janek's vote to
"Za" and both decisions should pass. "Przywróć przykład" restores the
original votes. With JavaScript disabled the example still shows both
initial outcomes.
