#!/usr/bin/env python3
"""utm-tag: add UTM parameters to links to your own site, and only those.

Paste a post, an email or a caption through it and every full link to your
domains comes back tagged. Links to anyone else are untouched. A link that
already carries any utm_ parameter is left alone, so running the same text
through twice changes nothing.

Bare mentions with no scheme ("example.com") are left as they are, because a
long tracking URL in a caption reads as spam.

  utm-tag tag URL --domain example.com --source linkedin --medium social --campaign launch
  utm-tag text --domain example.com --source email --medium email --campaign oct < body.txt
"""

from __future__ import annotations

import argparse
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

__version__ = "0.1.0"

_SLUG = re.compile(r"[^a-z0-9]+")
_TRAIL = ".,;:!?"


def slug(s: str) -> str:
    """Lowercase, hyphenated: 'Launch Day 2' -> 'launch-day-2'."""
    return _SLUG.sub("-", s.strip().lower()).strip("-")


def _host_set(domains: list[str]) -> set[str]:
    hosts = set()
    for d in domains:
        d = d.strip().lower()
        if d:
            hosts.add(d[4:] if d.startswith("www.") else d)
    return hosts


def _ours(host: str | None, hosts: set[str]) -> bool:
    host = (host or "").lower()
    return host in hosts or (host.startswith("www.") and host[4:] in hosts)


def tag(url: str, domains: list[str], source: str, medium: str,
        campaign: str, content: str | None = None,
        rewrite: dict[str, str] | None = None, https: bool = True) -> str:
    """Return `url` with UTM parameters added, or unchanged when it is not on
    one of `domains` or already carries a utm_ parameter.

    `rewrite` maps an old host to a new one (e.g. a legacy domain that only
    redirects), which saves the reader a redirect hop."""
    parts = urlsplit(url)
    hosts = _host_set(domains) | _host_set(list((rewrite or {}).keys()))
    if not _ours(parts.hostname, hosts):
        return url
    query = parse_qsl(parts.query, keep_blank_values=True)
    if any(k.lower().startswith("utm_") for k, _ in query):
        return url
    for name, value in (("source", source), ("medium", medium),
                        ("campaign", campaign)):
        if not slug(value):
            raise ValueError(f"utm_{name} is empty")
    tags = [("utm_source", slug(source)), ("utm_medium", slug(medium)),
            ("utm_campaign", slug(campaign))]
    if content:
        tags.append(("utm_content", slug(content)))
    netloc = parts.netloc
    for old, new in (rewrite or {}).items():
        if _ours(parts.hostname, _host_set([old])):
            netloc = new
    scheme = "https" if https else parts.scheme
    return urlunsplit((scheme, netloc, parts.path or "/",
                       urlencode(query + tags), parts.fragment))


def tag_text(text: str, domains: list[str], source: str, medium: str,
             campaign: str, content: str | None = None,
             rewrite: dict[str, str] | None = None) -> str:
    """Tag every full http(s) link to `domains` inside free text. Sentence
    punctuation after a link stays outside it."""
    hosts = sorted(_host_set(domains) | _host_set(list((rewrite or {}))),
                   key=len, reverse=True)
    if not hosts:
        return text
    pattern = re.compile(
        r"https?://(?:www\.)?(?:" + "|".join(re.escape(h) for h in hosts)
        + r")(?![\w.-]*\w)(?::\d+)?(?:[/?#][^\s<>\"')\]]*)?", re.I)

    def sub(m: re.Match) -> str:
        url, trail = m.group(0), ""
        while url and url[-1] in _TRAIL:
            trail = url[-1] + trail
            url = url[:-1]
        return tag(url, domains, source, medium, campaign, content,
                   rewrite) + trail
    return pattern.sub(sub, text)


def _rewrites(items: list[str]) -> dict[str, str]:
    out = {}
    for item in items:
        old, sep, new = item.partition("=")
        if not sep or not old or not new:
            raise SystemExit(f"error: --rewrite wants OLD=NEW, got {item!r}")
        out[old.strip().lower()] = new.strip().lower()
    return out


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    ap = argparse.ArgumentParser(prog="utm-tag",
                                 description=__doc__.split("\n\n")[0])
    ap.add_argument("--version", action="version",
                    version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("tag", "text"):
        p = sub.add_parser(name)
        if name == "tag":
            p.add_argument("url")
        p.add_argument("--domain", action="append", required=True,
                       help="your domain; repeat for several")
        p.add_argument("--source", required=True, help="linkedin, email, ...")
        p.add_argument("--medium", required=True, help="social, email, dm, ...")
        p.add_argument("--campaign", required=True)
        p.add_argument("--content", help="variant or position, optional")
        p.add_argument("--rewrite", action="append", default=[],
                       metavar="OLD=NEW", help="swap a legacy host")
    a = ap.parse_args(argv)
    rewrite = _rewrites(a.rewrite)
    try:
        if a.cmd == "tag":
            print(tag(a.url, a.domain, a.source, a.medium, a.campaign,
                      a.content, rewrite))
        else:
            sys.stdout.write(tag_text(sys.stdin.read(), a.domain, a.source,
                                      a.medium, a.campaign, a.content,
                                      rewrite))
    except ValueError as exc:
        raise SystemExit(f"error: {exc}") from None
    return 0


if __name__ == "__main__":
    sys.exit(main())
