#!/usr/bin/env python3
"""Bring the site up to date with the projects' GitHub releases.

Rewrites the version numbers (every element with data-version="<project>"), the list of releases in news/index.html,
the feed news/feed.xml and the dates of changed pages in sitemap.xml. Writes nothing unless every request succeeds.
Run by .github/workflows/releases.yml once a day; by hand: python3 tools/update.py
"""
import datetime, html, json, os, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://gelluithor.dev/'
PROJECTS = {  # folder on the site: (name, repository)
    'caracal': ('CARACAL', 'Caracal'),
    'fleet': ('CARACAL Fleet', 'Caracal-Fleet'),
    'elenvar': ('Elenvar', 'Elenvar'),
    'tirnix': ('Tirnix', 'Tirnix'),
    'mirian': ('Mirian', 'Mirian'),
}
PAGE_LIMIT, FEED_LIMIT = 60, 30
VERSION = re.compile(r'\d[0-9A-Za-z.+-]*')
# headings that say nothing about the content of a release
GENERIC = {'added', 'changed', 'fixed', 'fix', 'fixes', 'removed', 'security', 'highlights', 'upgrading', 'new', 'new features',
           "what's new", 'whats new', "what's changed", 'improvements', 'other', 'update', 'notes'}


def api(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'site-update'}
    if os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com/' + path, headers=headers), timeout=30) as r:
        return json.load(r)


def plain(text):
    """Markdown of one line to plain text."""
    text = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'\*\*|__|`', '', text)
    text = re.sub(r'(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])', r'\1', text)
    text = re.sub(r'[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]', '', text)
    return ' '.join(text.split())


def shorten(text, limit=260):
    if len(text) <= limit:
        return text
    ends = [m.end() for m in re.finditer(r'[.!?](?=\s+[A-Z])', text[:limit + 1])]
    if ends and ends[-1] >= 60:
        return text[:ends[-1]]
    return text[:limit].rsplit(' ', 1)[0].rstrip(' ,;:–-') + '…'


def summary(body):
    """(heading or '', text or '') of the first thing the release notes say."""
    heading, block = '', []
    for line in (body or '').replace('\r', '').split('\n') + ['']:
        stripped = line.strip()
        found = re.match(r'#{1,6}\s+(.*)', stripped)
        bullet = re.match(r'(?:[-*]|\d+\.)\s+(.*)', stripped)
        if block and (not stripped or found or bullet or stripped.startswith('```')):
            break
        if found:
            title = plain(found[1])
            heading = '' if title.lower().rstrip(':') in GENERIC else title
        elif stripped and not re.match(r'(Docker image:|\*\*Full Changelog|```|!\[|<|\|)', stripped):
            block.append(bullet[1] if bullet else stripped)
    return heading, re.sub(r':$', '.', shorten(plain(' '.join(block))))


def load():
    latest, releases = {}, []
    for key, (name, repo) in PROJECTS.items():
        tag = api(f'repos/Gelluithor/{repo}/releases/latest')['tag_name']
        version = tag.removeprefix('v')
        if not VERSION.fullmatch(version):
            raise SystemExit(f'{repo}: unexpected tag {tag!r}')
        latest[key] = version
        for r in api(f'repos/Gelluithor/{repo}/releases?per_page=100'):
            version = r['tag_name'].removeprefix('v')
            if r['draft'] or r['prerelease'] or not VERSION.fullmatch(version):
                continue
            heading, text = summary(r['body'])
            if not heading and not text:   # nothing to tell
                continue
            releases.append({'project': key, 'name': name, 'version': version, 'date': r['published_at'], 'heading': heading,
                             'text': text, 'url': f'https://github.com/Gelluithor/{repo}/releases/tag/{r["tag_name"]}'})
    releases.sort(key=lambda r: r['date'], reverse=True)
    return latest, releases


def when(r):
    return datetime.datetime.fromisoformat(r['date'].replace('Z', '+00:00'))


def news_html(releases):
    e, out, month = html.escape, [], None
    for r in releases[:PAGE_LIMIT]:
        day = when(r)
        if f'{day:%B %Y}' != month:
            if month:
                out.append('      </ol>')
            month = f'{day:%B %Y}'
            out.append(f'      <h2>{month}</h2>\n      <ol class="releases">')
        title = f'<b>{e(r["heading"])}</b> ' if r['heading'] else ''
        note = f'\n          <p>{title}{e(r["text"])}</p>' if title or r['text'] else ''
        out.append(f'''        <li>
          <h3><a class="c-{r['project']}" href="../{r['project']}/">{e(r['name'])}</a> {e(r['version'])}</h3>
          <time datetime="{day:%Y-%m-%d}">{day.day} {day:%B %Y}</time>{note}
          <a class="notes" href="{e(r['url'])}" aria-label="Release notes of {e(r['name'])} {e(r['version'])}">Release notes</a>
        </li>''')
    return '\n'.join(out + ['      </ol>'])


def feed_xml(releases):
    e, items = html.escape, []
    for r in releases[:FEED_LIMIT]:
        text = '. '.join(x.rstrip('.') for x in (r['heading'], r['text']) if x)
        items.append(f'''  <item>
    <title>{e(r['name'])} {e(r['version'])}</title>
    <link>{e(r['url'])}</link>
    <guid>{e(r['url'])}</guid>
    <pubDate>{when(r):%a, %d %b %Y %H:%M:%S} +0000</pubDate>
    <description>{e(text or 'New release.')}</description>
  </item>''')
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Gelluithor Tools: releases</title>
  <link>{SITE}news/</link>
  <description>New releases of CARACAL, CARACAL Fleet, Elenvar, Tirnix and Mirian.</description>
  <language>en</language>
  <atom:link href="{SITE}news/feed.xml" rel="self" type="application/rss+xml"/>
{chr(10).join(items)}
</channel>
</rss>
'''


def main():
    latest, releases = load()
    changes = {ROOT / 'news/feed.xml': feed_xml(releases)}
    for page in [ROOT / 'index.html', *ROOT.glob('*/index.html')]:
        old = page.read_text('utf-8')
        new = re.sub(r'(<(\w+)[^>]*\bdata-version="(\w+)"[^>]*>)[^<]*(</\2>)', lambda m: m[1] + latest[m[3]] + m[4], old)
        if page.parent.name == 'news':
            new, n = re.subn(r'(<!-- releases -->\n).*?([ \t]*<!-- /releases -->)', lambda m: m[1] + news_html(releases) + '\n' + m[2], new, flags=re.S)
            if n != 1:
                raise SystemExit('news/index.html: markers not found')
        changes[page] = new
    sitemap = ROOT / 'sitemap.xml'
    text, today = sitemap.read_text('utf-8'), datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    for page, new in changes.items():
        if page.name == 'index.html' and new != page.read_text('utf-8'):
            url = SITE + page.parent.relative_to(ROOT).as_posix() + '/' if page.parent != ROOT else SITE
            text = re.sub(rf'(<loc>{re.escape(url)}</loc><lastmod>)[^<]*', rf'\g<1>{today}', text)
    changes[sitemap] = text
    for path, new in changes.items():
        if not path.exists() or path.read_text('utf-8') != new:
            path.write_text(new, 'utf-8')
            print('updated', path.relative_to(ROOT))


if __name__ == '__main__':
    main()
