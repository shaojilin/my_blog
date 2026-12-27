#!/usr/bin/env python3
import pathlib, re, urllib.parse, html, datetime
ROOT = pathlib.Path(__file__).parent / 'blog-site'
BASE = 'https://shaojilin.github.io'

def enc(path):  # encode each segment, keep slashes
    return '/'.join(urllib.parse.quote(seg) for seg in path.split('/'))

def article_count(f):
    return len(re.findall(r'class="article-sort-item"', f.read_text(encoding='utf-8')))

# ---------- collect tags / categories ----------
tags = []
for f in sorted((ROOT/'tags').rglob('index.html')):
    name = f.parent.name
    display = {'c':'c++','qt':'QT','‘linux':'linux'}.get(name, name)
    tags.append((display, '/tags/'+enc(name)+'/', article_count(f)))
tags.sort(key=lambda t: -t[2])

cats = []
for f in sorted((ROOT/'categories').rglob('index.html')):
    rel = f.parent.relative_to(ROOT/'categories').as_posix()
    cats.append((rel, '/categories/'+enc(rel)+'/', article_count(f)))

def display_seg(seg):
    return {'c':'c++'}.get(seg, seg)

# category tree
tree = {}
for rel, url, n in cats:
    node = tree
    parts = rel.split('/')
    for i, part in enumerate(parts):
        node = node.setdefault(part, {'children':{}, 'url':None, 'count':0})
        if i == len(parts)-1:
            node['url'] = url; node['count'] = n
        node = node['children']

def render_tree(node):
    items = []
    for name in sorted(node, key=lambda k: -node[k]['count']):
        d = node[name]
        link = f'<a href="{d["url"]}">{html.escape(display_seg(name))}</a>' if d['url'] else html.escape(display_seg(name))
        count = f' <span class="cat-count">{d["count"]}</span>' if d['count'] else ''
        child = render_tree(d['children']) if d['children'] else ''
        items.append(f'<li>{link}{count}{child}</li>')
    return '<ul class="cat-tree">' + ''.join(items) + '</ul>'

STYLE = """<style>
.tag-cloud{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0}
.tag-chip{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;border-radius:999px;background:var(--card-bg,#fff);box-shadow:0 2px 8px rgba(0,0,0,.08);text-decoration:none;transition:transform .15s}
.tag-chip:hover{transform:translateY(-2px)}
.tag-chip .n{font-size:.8em;opacity:.65}
.cat-tree{list-style:none;padding-left:22px;line-height:2}
.cat-tree>li{position:relative}
.cat-count{font-size:.8em;opacity:.6;background:rgba(128,128,128,.15);border-radius:999px;padding:1px 8px}
.page-intro{opacity:.85;line-height:1.9}
.about-links{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}
</style>"""

tags_html = STYLE + '<div id="page"><h2>标签</h2><p class="page-intro">共 ' + str(len(tags)) + ' 个标签，点击进入对应文章列表。</p><div class="tag-cloud">' + ''.join(
    f'<a class="tag-chip" href="{url}"><i class="fas fa-tag"></i>{html.escape(name)}<span class="n">{n} 篇</span></a>'
    for name, url, n in tags) + '</div></div>'

cats_html = STYLE + '<div id="page"><h2>分类</h2><p class="page-intro">共 ' + str(len(cats)) + ' 个分类（含子分类），数字为该分类下文章数。</p>' + render_tree(tree) + '</div>'

about_html = STYLE + """<div id="page"><h2>关于笔者</h2>
<p class="page-intro">你好，我是 shao jilin。这里记录老表生活、C++ 和 Go 学习笔记，由 Hexo + GitHub 搭建。</p>
<p class="page-intro">博客里主要是后端开发相关的学习记录：C++、Linux、网络编程、Qt、Java/Spring 等，也有一些生活随笔。</p>
<div class="about-links">
<a class="tag-chip" href="/archives/"><i class="fas fa-folder-open"></i>全部文章</a>
<a class="tag-chip" href="/categories/"><i class="fas fa-archive"></i>分类</a>
<a class="tag-chip" href="/tags/"><i class="fas fa-tags"></i>标签</a>
<a class="tag-chip" href="/a.html"><i class="fas fa-music"></i>音乐播放器</a>
<a class="tag-chip" href="https://github.com/shaojilin" target="_blank" rel="noopener"><i class="fab fa-github"></i>GitHub</a>
</div></div>"""

notfound_html = STYLE + """<div id="page" style="text-align:center"><h2>404</h2>
<p class="page-intro">这个页面不存在，可能已经被移动或删除。</p>
<div class="about-links" style="justify-content:center">
<a class="tag-chip" href="/"><i class="fas fa-home"></i>回主页</a>
<a class="tag-chip" href="/archives/"><i class="fas fa-folder-open"></i>归档</a>
<a class="tag-chip" href="/categories/"><i class="fas fa-archive"></i>分类</a>
<a class="tag-chip" href="/tags/"><i class="fas fa-tags"></i>标签</a>
</div></div>"""

# ---------- build pages from archives template ----------
template = (ROOT/'archives/index.html').read_text(encoding='utf-8')
start = template.find('<main class="layout" id="content-inner">')
inner_start = start + len('<main class="layout" id="content-inner">')
aside_start = template.find('<div class="aside-content" id="aside-content">')
assert start > 0 and aside_start > inner_start

def make_page(title, content):
    s = template[:inner_start] + content + template[aside_start:]
    s = s.replace('<title>归档 | 我的博客</title>', f'<title>{title} | 我的博客</title>')
    s = s.replace('<h1 id="site-title">归档</h1>', f'<h1 id="site-title">{title}</h1>')
    s = re.sub(r'(<meta property="og:title" content=")归档(")', r'\g<1>'+title+r'\g<2>', s)
    s = s.replace('https://shaojilin.github.io/archives/', BASE + '/')
    return s

new_files = {
    'tags/index.html': make_page('标签', tags_html),
    'categories/index.html': make_page('分类', cats_html),
    'about/index.html': make_page('关于笔者', about_html),
    '404.html': make_page('404', notfound_html),
}
for rel, content in new_files.items():
    p = ROOT/rel; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8')
    print('created', rel)

# ---------- nav / link fixes on every page ----------
changed = []
for f in ROOT.rglob('*.html'):
    s = f.read_text(encoding='utf-8'); orig = s
    s = s.replace('href="/tags/QT/"', 'href="/tags/qt/"')
    s = s.replace('href="/music/"', 'href="/a.html"')
    s = re.sub(r'<li><a class="site-page child" href="/(?:shuoshuo|photos|movies)/">.*?</li>', '', s)
    s = re.sub(r'<div class="menus_item"><a class="site-page" href="/comment/">.*?</a></div>', '', s)
    if 'rel="alternate" type="application/atom+xml"' not in s:
        s = s.replace('</head>', '<link rel="alternate" type="application/atom+xml" title="我的博客" href="/atom.xml"></head>', 1)
    if s != orig:
        f.write_text(s, encoding='utf-8')
        changed.append(f.relative_to(ROOT).as_posix())
print(len(changed), 'html files updated')

# ---------- sitemap / robots / atom ----------
urls = []
for f in sorted(ROOT.rglob('index.html')):
    rel = f.parent.relative_to(ROOT).as_posix()
    urls.append(BASE + '/' + ('' if rel == '.' else enc(rel) + '/'))
today = '2026-12-28'
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n'
(ROOT/'sitemap.xml').write_text(sitemap, encoding='utf-8')
(ROOT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n', encoding='utf-8')

entries = []
for f in sorted((ROOT/'2024').rglob('index.html')):
    s = f.read_text(encoding='utf-8')
    title = re.search(r'<title>([^<]*)</title>', s).group(1).replace(' | 我的博客','')
    desc = (re.findall(r'<meta name="description" content="([^"]*)"', s) or [''])[0]
    pub = (re.findall(r'article:published_time" content="([^"]*)"', s) or ['2024-04-05T00:00:00.000Z'])[0]
    rel = f.parent.relative_to(ROOT).as_posix()
    link = BASE + '/' + enc(rel) + '/'
    entries.append((pub, title, link, html.unescape(desc)[:300]))
entries.sort(reverse=True)
atom = ('<?xml version="1.0" encoding="UTF-8"?>\n'
 '<feed xmlns="http://www.w3.org/2005/Atom">\n'
 f'<title>我的博客 - 减法咕噜</title>\n<link href="{BASE}/atom.xml" rel="self"/>\n<link href="{BASE}/"/>\n'
 f'<updated>{entries[0][0]}</updated>\n<id>{BASE}/</id>\n<author><name>shao jilin</name></author>\n'
 + ''.join(f'<entry><title>{html.escape(t)}</title><link href="{l}"/><id>{l}</id>'
           f'<published>{p}</published><updated>{p}</updated>'
           f'<summary>{html.escape(d)}</summary></entry>\n' for p,t,l,d in entries)
 + '</feed>\n')
(ROOT/'atom.xml').write_text(atom, encoding='utf-8')
print('sitemap urls', len(urls), 'atom entries', len(entries))

all_changed = sorted(set(changed) | set(new_files) | {'sitemap.xml','robots.txt','atom.xml'})
pathlib.Path(__file__).parent.joinpath('improve-paths.txt').write_text('\n'.join(all_changed))
pathlib.Path(__file__).parent.joinpath('improve-paths.z').write_bytes(
    b'\0'.join(p.encode() for p in all_changed) + b'\0')
print(len(all_changed), 'files to push')
