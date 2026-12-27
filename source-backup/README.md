# my_blog 源码备份

博客线上地址：https://shaojilin.github.io/ （仓库 shaojilin.github.io 的 master 分支）
图片原图：仓库 my_blog 的 img/ 目录，线上通过 /my_blog/img/... 访问，请勿删除。

## 内容
- posts/：18 篇文章正文（由已发布页面还原，含标题/日期/链接）
- scripts/：2026-12-28 博客完善时使用的生成脚本（标签分类总览、导航清理、性能与内容批次）

## 重要说明
- 原始 Hexo 工程（_config.yml、主题配置、Markdown 源文件）不在现有仓库中；若本地电脑上还有，请把整个 Hexo 工程提交到本仓库，覆盖 posts/ 的还原版。
- 线上站点目前是生成后的静态 HTML 直接托管；重新用 Hexo 生成会覆盖 2026-12-28 的手工优化（懒加载、封面兜底、标签/分类总览、404、sitemap/RSS、Service Worker 等），重新生成前先对照 scripts/ 把优化固化进主题/配置。
- 图片不压缩是站长明确要求，优化只能走懒加载、预加载、缓存等加载策略。
