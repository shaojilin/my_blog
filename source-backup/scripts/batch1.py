#!/usr/bin/env python3
import pathlib, re
ROOT = pathlib.Path(__file__).parent / 'blog-site'

# CSS: placeholder + fade-in
css = ROOT/'css/index.css'
s = css.read_text(encoding='utf-8')
if 'cover placeholder' not in s:
    s += """
/* cover placeholder + fade-in (2026-12-28) */
#recent-posts .recent-post-item .post_cover,
.article-sort-item-img { background: linear-gradient(135deg,#2b3a55,#4a6fa5); }
img.post-bg, .article-sort-item-img img { animation: coverFade .6s ease both; }
@keyframes coverFade { from { opacity: 0; } to { opacity: 1; } }
#page-header { background-color: #2b3a55; }
"""
    css.write_text(s, encoding='utf-8')

# service worker
sw = """const CACHE='blog-v1';
self.addEventListener('install',e=>{self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const url=new URL(e.request.url);
  if(e.request.method!=='GET'||url.origin!==location.origin)return;
  if(/\\.(css|js|jpg|jpeg|png|gif|ico)$/.test(url.pathname)){
    e.respondWith(caches.match(e.request).then(hit=>hit||fetch(e.request).then(res=>{
      const copy=res.clone();caches.open(CACHE).then(c=>c.put(e.request,copy));return res;})));
  }else{
    e.respondWith(fetch(e.request).then(res=>{
      const copy=res.clone();caches.open(CACHE).then(c=>c.put(e.request,copy));return res;
    }).catch(()=>caches.match(e.request)));
  }
});
"""
(ROOT/'sw.js').write_text(sw, encoding='utf-8')

# slim search.xml: trim content to 800 chars per entry
sx = ROOT/'search.xml'
x = sx.read_text(encoding='utf-8')
def trim(m):
    body = m.group(1)
    text = re.sub(r'<[^>]+>', ' ', body)
    text = re.sub(r'\s+', ' ', text).strip()[:800]
    return '<content type="html"><![CDATA[' + text + ']]></content>'
x2 = re.sub(r'<content type="html"><!\[CDATA\[(.*?)\]\]></content>', trim, x, flags=re.S)
sx.write_text(x2, encoding='utf-8')
print('search.xml', len(x), '->', len(x2))

changed = ['css/index.css', 'sw.js', 'search.xml']
register = ("<script>if('serviceWorker' in navigator){window.addEventListener('load',"
            "function(){navigator.serviceWorker.register('/sw.js').catch(function(){})})}</script>")
for f in ROOT.rglob('*.html'):
    t = f.read_text(encoding='utf-8'); orig = t
    t = t.replace('/css/index.css?v=4.14.0-b2', '/css/index.css?v=4.14.0-b3')
    # defer tw_cn (translate) - keep functionality, load after parse
    t = t.replace('<script src="/js/tw_cn.js?v=4.14.0-b1">',
                  '<script defer src="/js/tw_cn.js?v=4.14.0-b1">')
    if 'serviceWorker' not in t:
        t = t.replace('</body>', register + '</body>', 1)
    if t != orig:
        f.write_text(t, encoding='utf-8')
        changed.append(f.relative_to(ROOT).as_posix())
print(len(changed), 'files')
pathlib.Path(__file__).parent.joinpath('batch1-paths.z').write_bytes(
    b'\0'.join(p.encode() for p in changed) + b'\0')
pathlib.Path(__file__).parent.joinpath('batch1-paths.txt').write_text('\n'.join(changed))
