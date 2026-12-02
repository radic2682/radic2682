"""Fill the README's news section: latest app releases and newest blog posts. Run daily by GitHub Actions."""
import json, os, re, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

REPOS = ['radic2682/IWAE', 'radic2682/ratatosk', 'radic2682/waveformer']
FEED = 'https://sunhong.dev/en/rss.xml'
COUNT = 5

def get(url, api=False):
    req = urllib.request.Request(url, headers={'User-Agent': 'profile-readme'})
    if api and os.environ.get('GITHUB_TOKEN'):
        req.add_header('Authorization', 'Bearer ' + os.environ['GITHUB_TOKEN'])
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

releases = []
for repo in REPOS:
    for r in json.loads(get(f'https://api.github.com/repos/{repo}/releases?per_page={COUNT}', api=True)):
        if not r['draft']:
            releases.append((r['published_at'][:10], f"[{(n := repo.split('/')[1])[0].upper() + n[1:]} {r['tag_name']}]({r['html_url']})"))
releases = sorted(releases, reverse=True)[:COUNT]

posts = [(parsedate_to_datetime(i.findtext('pubDate')).strftime('%Y-%m-%d'), f"[{i.findtext('title')}]({i.findtext('link')})")
         for i in ET.fromstring(get(FEED)).iter('item')][:COUNT]

def lines(rows):
    return '\n'.join(f'- {link} · <sub>{date}</sub>' for date, link in rows)

table = f'''<table><tr><td valign="top" width="50%">

**App releases**

{lines(releases)}

</td><td valign="top" width="50%">

**New on the blog**

{lines(posts)}

</td></tr></table>'''

readme = open('README.md', encoding='utf-8').read()
readme = re.sub(r'(<!-- news:start -->).*(<!-- news:end -->)', lambda m: f'{m[1]}\n{table}\n{m[2]}', readme, flags=re.S)
open('README.md', 'w', encoding='utf-8').write(readme)
