# utm-tag

[![tests](https://github.com/hrshitkunwar-tech/utm-tag/actions/workflows/test.yml/badge.svg)](https://github.com/hrshitkunwar-tech/utm-tag/actions/workflows/test.yml) [![secret scan](https://github.com/hrshitkunwar-tech/utm-tag/actions/workflows/secret-scan.yml/badge.svg)](https://github.com/hrshitkunwar-tech/utm-tag/actions/workflows/secret-scan.yml) [![release](https://img.shields.io/github/v/release/hrshitkunwar-tech/utm-tag)](https://github.com/hrshitkunwar-tech/utm-tag/releases) [![licence: MIT](https://img.shields.io/badge/licence-MIT-blue)](LICENSE) [![python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](pyproject.toml) [![dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)](pyproject.toml)

Add UTM parameters to the links in a post, an email or a caption, but only
the links that point at your own site.

Your own posts and emails show up in analytics as "Direct" when their links
carry no tags, and tagging by hand is the step that gets skipped. This makes
it one pipe.

One Python file, standard library only.

## Quickstart

```
echo "New post: https://example.com/blog/launch. Docs at example.com." \
  | uvx --from git+https://github.com/hrshitkunwar-tech/utm-tag utm-tag text \
      --domain example.com --source linkedin --medium social --campaign "Launch Day"
```

```
New post: https://example.com/blog/launch?utm_source=linkedin&utm_medium=social&utm_campaign=launch-day. Docs at example.com.
```

Or copy `utm_tag.py` into your project and run it with `python3`.

## What it does

- Tags every full `http(s)://` link to the domains you pass with `--domain`
  (repeat it for several). `www.` counts as the same site.
- Leaves every other link alone, including lookalikes such as
  `example.com.attacker.test`.
- Leaves a link alone if it already has any `utm_` parameter, so running the
  same text twice changes nothing.
- Keeps the existing query string and `#fragment`, and keeps sentence
  punctuation outside the link.
- Lowercases and hyphenates values: `"Launch Day"` becomes `launch-day`.
- `--rewrite old.example=example.com` moves links on a legacy domain to the
  current one while tagging them, saving the reader a redirect.

## One link

```
utm-tag tag https://example.com/pricing --domain example.com \
  --source email --medium email --campaign october --content cta-2
```

## From code

```python
from utm_tag import tag_text
tag_text(post, ["example.com"], "linkedin", "social", "launch-day")
```

## A naming convention that holds up

| Parameter | Answers | Examples |
|---|---|---|
| `utm_source` | where the link sits | linkedin, x, reddit, youtube, email |
| `utm_medium` | what kind of placement | social, comment, dm, email, bio, signature |
| `utm_campaign` | which asset or batch | a post slug, `daily-2026-11-01` |
| `utm_content` | which variant or position | `first-comment`, `cta-2` |

## What it won't do

- **Tag bare mentions.** `example.com` without a scheme stays as written. A
  long tracking URL in a caption reads as spam.
- **Tell canonical links apart.** Do not run it over HTML that holds
  `rel=canonical`, sitemaps or JSON-LD: a tagged canonical splits one page
  into many in search. Run it over the text people read.
- **Shorten links.** If the visible link must stay short, point a redirect on
  your own site at the tagged URL.
- **Check your values against a list.** Any source or medium is accepted. Keep
  a convention, like the table above, so reports stay readable.

## Tests

```
python3 -m unittest discover -s tests
```

## Licence

MIT, see [LICENSE](LICENSE).
