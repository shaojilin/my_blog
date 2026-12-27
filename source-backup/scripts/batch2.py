#!/usr/bin/env python3
import pathlib, re, urllib.parse
ROOT = pathlib.Path(__file__).parent / 'blog-site'
changed = set()
def save(f, s):
    f.write_text(s, encoding='utf-8'); changed.add(f.relative_to(ROOT).as_posix())

def remove_div(s, marker, needle):
    """remove the div starting with marker that contains needle"""
    idx = 0
    while True:
        i = s.find(marker, idx)
        if i < 0: return s
        depth = 0; j = i
        while j < len(s):
            nxt_open = s.find('<div', j); nxt_close = s.find('</div>', j)
            if nxt_close < 0: return s
            if 0 <= nxt_open < nxt_close:
                depth += 1; j = nxt_open + 4
            else:
                depth -= 1; j = nxt_close + 6
                if depth == 0: break
        if needle in s[i:j]:
            return s[:i] + s[j:]
        idx = j

# --- remove Hello World from listings ---
for rel, marker in [('page/2/index.html','<div class="recent-post-item">'),
                    ('archives/page/2/index.html','<div class="article-sort-item">'),
                    ('archives/2024/page/2/index.html','<div class="article-sort-item">'),
                    ('archives/2024/04/page/2/index.html','<div class="article-sort-item">')]:
    f = ROOT/rel
    if f.exists():
        s = remove_div(f.read_text(encoding='utf-8'), marker, 'hello-world')
        save(f, s)
f = ROOT/'2024/04/05/categories/C++核心编程/index.html'
s = remove_div(f.read_text(encoding='utf-8'), '<div class="next-post pull-right">', 'hello-world')
save(f, s)

# hello-world page -> redirect home
hw = ROOT/'2024/04/03/hello-world/index.html'
hw.write_text('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
 '<title>已移动 | 我的博客</title><meta http-equiv="refresh" content="0;url=/">'
 '<link rel="canonical" href="https://shaojilin.github.io/"></head>'
 '<body><p>这篇文章已移除，正在返回<a href="/">主页</a>。</p></body></html>', encoding='utf-8')
changed.add('2024/04/03/hello-world/index.html')

# counts 19 -> 18
for f in ROOT.rglob('*.html'):
    s = f.read_text(encoding='utf-8'); orig = s
    s = s.replace('<a href="/archives/"><div class="headline">文章</div><div class="length-num">19</div>',
                  '<a href="/archives/"><div class="headline">文章</div><div class="length-num">18</div>')
    s = s.replace('文章总览 - 19', '文章总览 - 18')
    if s != orig: save(f, s)

# search.xml / atom.xml / sitemap.xml: drop hello-world
for name in ['search.xml','atom.xml']:
    f = ROOT/name; s = f.read_text(encoding='utf-8')
    s = re.sub(r'<entry>.*?</entry>', lambda m: '' if 'hello-world' in m.group(0) else m.group(0), s, flags=re.S)
    save(f, s)
f = ROOT/'sitemap.xml'; s = f.read_text(encoding='utf-8')
s = re.sub(r'<url><loc>[^<]*hello-world[^<]*</loc>.*?</url>\n', '', s)
save(f, s)

# --- category display cleanup (URLs unchanged) ---
f = ROOT/'categories/index.html'; s = f.read_text(encoding='utf-8')
s = s.replace('>liux</a>', '>linux</a>').replace('>xxx</a>', '>随笔</a>')
save(f, s)

# --- about page enrich ---
f = ROOT/'about/index.html'; s = f.read_text(encoding='utf-8')
extra = """<h3>我的项目</h3><div class="about-links">
<a class="tag-chip" href="https://github.com/shaojilin/Tiny-WebServer" target="_blank" rel="noopener">Tiny-WebServer · C++ 高性能 Web 服务器</a>
<a class="tag-chip" href="https://github.com/shaojilin/FleaMarketApi" target="_blank" rel="noopener">FleaMarketApi · 校园二手交易系统</a>
<a class="tag-chip" href="https://github.com/shaojilin/BattleTank" target="_blank" rel="noopener">BattleTank · Java</a>
<a class="tag-chip" href="/links/">友情链接</a></div>
<p class="page-intro">技术栈：C++ / Linux / 网络编程 / Qt / Java / Spring Boot，正在学习 Go。</p>"""
if '我的项目' not in s:
    s = s.replace('</div><div class="aside-content"', extra + '</div><div class="aside-content"', 1)
    save(f, s)

# --- friend links page from about template ---
about = (ROOT/'about/index.html').read_text(encoding='utf-8')
start = about.find('<main class="layout" id="content-inner">') + len('<main class="layout" id="content-inner">')
aside = about.find('<div class="aside-content" id="aside-content">')
links_content = """<div id="page"><h2>友情链接</h2>
<p class="page-intro">欢迎交换友链，在 GitHub 上联系我即可。</p>
<div class="about-links">
<a class="tag-chip" href="https://github.com/shaojilin" target="_blank" rel="noopener"><i class="fab fa-github"></i>shaojilin 的 GitHub</a>
<a class="tag-chip" href="/a.html"><i class="fas fa-music"></i>音乐播放器</a>
</div></div>"""
links = about[:start] + links_content + about[aside:]
links = links.replace('<title>关于笔者 | 我的博客</title>', '<title>友情链接 | 我的博客</title>')
links = links.replace('<h1 id="site-title">关于笔者</h1>', '<h1 id="site-title">友情链接</h1>')
(ROOT/'links').mkdir(exist_ok=True)
save(ROOT/'links/index.html', links)

# nav: add 友链 under 生活 group (after 音乐 li)
for f in ROOT.rglob('*.html'):
    s = f.read_text(encoding='utf-8'); orig = s
    if 'href="/links/"' not in s:
        s = s.replace('<li><a class="site-page child" href="/a.html"><i class="fa-fw fa fa-music"></i><span> 音乐</span></a></li>',
                      '<li><a class="site-page child" href="/a.html"><i class="fa-fw fa fa-music"></i><span> 音乐</span></a></li>'
                      '<li><a class="site-page child" href="/links/"><i class="fa-fw fa fa-link"></i><span> 友链</span></a></li>')
    if s != orig: save(f, s)

# --- comments via GitHub Issues on article pages ---
for f in (ROOT/'2024').rglob('index.html'):
    if 'hello-world' in f.as_posix(): continue
    s = f.read_text(encoding='utf-8')
    if 'gh-comment' in s: continue
    title = re.search(r'<title>([^<]*)</title>', s).group(1).replace(' | 我的博客','')
    q = urllib.parse.quote('评论：《' + title + '》')
    block = ('<div id="gh-comment" style="margin:24px 0;padding:18px;border-radius:12px;'
             'background:var(--card-bg,#fff);box-shadow:0 2px 8px rgba(0,0,0,.08)">'
             '<h3 style="margin-top:0">留言讨论</h3>'
             '<p>欢迎用 GitHub 账号留言，我会收到通知。</p>'
             f'<a href="https://github.com/shaojilin/shaojilin.github.io/issues/new?title={q}" '
             'target="_blank" rel="noopener"><i class="fab fa-github"></i> 去 GitHub 留言</a></div>')
    if '<nav class="pagination-post"' in s:
        s = s.replace('<nav class="pagination-post"', block + '<nav class="pagination-post"', 1)
        save(f, s)

print(len(changed), 'files')
pathlib.Path(__file__).parent.joinpath('batch2-paths.z').write_bytes(
    b'\0'.join(p.encode() for p in sorted(changed)) + b'\0')
pathlib.Path(__file__).parent.joinpath('batch2-paths.txt').write_text('\n'.join(sorted(changed)))
