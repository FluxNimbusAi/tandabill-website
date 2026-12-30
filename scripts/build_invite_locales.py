#!/usr/bin/env python3
"""Pre-render /invite/ into static es, pt, and id copies.

TBv3.2_Pass3.12d LocaleFix. Crawlers, link unfurlers, and GTM probes do not
run the inline script, so ?lang=es used to serve English HTML. This script
bakes the I18N dictionary from invite/index.html into invite/<lang>/index.html
and middleware.js rewrites /invite/?lang=<lang> onto those files.

Run: python3 scripts/build_invite_locales.py          (writes files)
     python3 scripts/build_invite_locales.py --check  (fails if stale)
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "invite" / "index.html"
LANGS = ("es", "pt", "id")


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def esc_attr(t):
    return esc(t).replace('"', "&quot;")


def load_dict(html):
    m = re.search(r"var I18N=(\{.*?\}\});var curLang", html, re.S)
    if not m:
        raise SystemExit("I18N dictionary not found in invite/index.html")
    return json.loads(m.group(1))


def render(html, d, en, lang):
    def tr(k):
        return d.get(k, en.get(k, ""))

    out = html.replace('<html lang="en">', '<html lang="%s">' % lang, 1)
    out = re.sub(r"<title>.*?</title>", "<title>%s</title>" % esc(tr("title")), out, count=1, flags=re.S)
    out = out.replace(
        '<link rel="canonical" href="https://tandabill.world/invite/">',
        '<link rel="canonical" href="https://tandabill.world/invite/?lang=%s">' % lang,
        1,
    )
    out = out.replace(
        '<meta property="og:url" content="https://tandabill.world/invite/">',
        '<meta property="og:url" content="https://tandabill.world/invite/?lang=%s">' % lang,
        1,
    )
    out = re.sub(
        r'(<meta property="og:title" content=")[^"]*(")',
        lambda m: m.group(1) + esc_attr(tr("title")) + m.group(2),
        out,
        count=1,
    )

    body_at = out.index("<body>")
    script_at = out.index("<script>")
    head, body, tail = out[:body_at], out[body_at:script_at], out[script_at:]

    body = re.sub(
        r'(<([a-z0-9]+)\b[^>]*\sdata-i18n="([^"]+)"[^>]*>)([^<]*)(</\2>)',
        lambda m: m.group(1) + esc(tr(m.group(3))) + m.group(5),
        body,
    )

    def replace_i18n_html(src):
        out = []
        pos = 0
        open_re = re.compile(r'<([a-z0-9]+)\b[^>]*\sdata-i18n-html="([^"]+)"[^>]*>', re.I)
        while True:
            m = open_re.search(src, pos)
            if not m:
                out.append(src[pos:])
                break
            tag, key = m.group(1).lower(), m.group(2)
            out.append(src[pos:m.end()])
            tok_re = re.compile(r'<(/?)%s\b[^>]*>' % re.escape(tag), re.I)
            depth = 1
            scan = m.end()
            end_inner = None
            end_close = None
            while depth > 0:
                tm = tok_re.search(src, scan)
                if not tm:
                    break
                if tm.group(1) == '/':
                    depth -= 1
                    if depth == 0:
                        end_inner = tm.start()
                        end_close = tm.end()
                        break
                elif not tm.group(0).rstrip().endswith('/>'):
                    depth += 1
                scan = tm.end()
            if end_inner is None:
                out.append(tr(key))
                pos = m.end()
            else:
                out.append(tr(key))
                out.append(src[end_inner:end_close])
                pos = end_close
        return ''.join(out)

    body = replace_i18n_html(body)

    def attr_tag(m):
        tag = m.group(0)
        spec = re.search(r'data-i18n-attr="([^"]+)"', tag).group(1)
        for pair in spec.split(";"):
            kv = pair.split(":")
            if len(kv) != 2:
                continue
            name, key = kv
            tag = re.sub(
                r'(\s%s=")[^"]*(")' % re.escape(name),
                lambda mm: mm.group(1) + esc_attr(tr(key)) + mm.group(2),
                tag,
                count=1,
            )
        return tag

    body = re.sub(r'<[a-z0-9]+\b[^>]*data-i18n-attr="[^"]+"[^>]*>', attr_tag, body)
    body = re.sub(
        r'(data-lang="([a-z]{2})" aria-pressed=")(true|false)(")',
        lambda m: m.group(1) + ("true" if m.group(2) == lang else "false") + m.group(4),
        body,
    )
    body = body.replace("create?invited=1&amp;lang=en", "create?invited=1&amp;lang=%s" % lang)
    return head + body + tail


def main():
    html = SRC.read_text(encoding="utf-8")
    dicts = load_dict(html)
    check = "--check" in sys.argv
    stale = []
    for lang in LANGS:
        target = ROOT / "invite" / lang / "index.html"
        rendered = render(html, dicts[lang], dicts["en"], lang)
        if check:
            if not target.exists() or target.read_bytes().decode("utf-8").replace("\r\n", "\n") != rendered:
                stale.append(str(target.relative_to(ROOT)))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(rendered.encode("utf-8"))
            print("wrote", target.relative_to(ROOT))
    if stale:
        raise SystemExit("stale locale copies, rerun scripts/build_invite_locales.py: " + ", ".join(stale))
    if check:
        print("invite locale copies current:", ", ".join(LANGS))


if __name__ == "__main__":
    main()
