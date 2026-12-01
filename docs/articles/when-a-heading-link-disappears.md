# 目录检查通过了，为什么旧的 README 链接还会失效？

一份 README 把测试说明从 `Tests` 改名为 `Development`。维护者重新生成目录，点击新目录里的每一项，都能到达正确位置。可是先前贴在 issue 或笔记里的 `README.md#tests` 还能用吗？这里拿 md-outline 自己的两次提交，做一个可以复查的例子。

## 从两份真实文件开始

在第一版 README 的第 30 行，`## Tests` 生成了 `#tests`。下一版的测试命令在第 62 行的 `## Development` 下面，GitHub 为这个标题生成的是 `#development`。内容依然找得到，访问它的地址已经变了。[第一版 README](https://github.com/charlielogic66/md-outline/blob/b9596aa62624285c944e2c4045ef9cd437c84b2b/README.md#tests) · [下一版 README](https://github.com/charlielogic66/md-outline/blob/90920939e8b6e8ab7f22c289fbadff59bc7d3fa6/README.md#development)

在包含这两次提交的本地克隆中，运行下面三行。最后一行使用当前检出的 md-outline 0.3.0。发现消失的标题锚点时，退出码为 1。

```sh
git show b9596aa:README.md > /tmp/md-outline-before.md
git show 9092093:README.md > /tmp/md-outline-after.md
python3 md_outline.py --compare /tmp/md-outline-before.md /tmp/md-outline-after.md
```

旧文件有 4 个可链接标题，新文件有 5 个。两版共有的锚点只有文档标题 `#md-outline`。下面列出了旧版里消失的三个地址，行号指向旧文件。

| 旧行号 | 旧地址 |
| ---: | --- |
| 5 | `#quick-start` |
| 26 | `#what-gets-included` |
| 30 | `#tests` |

对编辑者来说，这张清单意味着可以去搜索谁写过 `#tests`，例如同仓库里的贡献指南。它没有观测到外部引用，也不能仅凭标题集合推断哪一段移动到了哪里。

## 中文标题也会遇到同一个问题

假设一份数据手册里有两个“安装”小节。常见的 GitHub 标题链接依次是 `#安装` 和 `#安装-1`。在前面再插入一个同名小节，旧链接可能仍然能跳转，却跳到了另一段内容。只比较地址是否消失，无法识别标题文字也完全相同的段落互换。因此，审查涉及重复标题的文档时，还要看正文差异。[GitHub 章节链接规则](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#section-links)

我们另外选了一份真实的中文雪球项目 README，逐项对照工具生成的片段与 GitHub 渲染后的标题地址。样本、未匹配项和复跑方式都在[实测报告](../reports/heading-anchors.md)里。测量对象是固定版本的公开文档。[雪球项目样本](https://github.com/decaywood/XueQiuSuperSpider/blob/07aaf4fc905640913eadedbcb8c46d699c8d92b0/README.md)

## 在文档审查里用两种检查

用 `--check` 可以检查当前目录是否跟得上当前标题。用 `--compare` 可以查找旧版本中存在、当前版本已经不再生成的标题地址。日常改稿可以先过目录检查，再看消失的地址中有没有对外分享过的入口。如果文档用手写 HTML 锚点保留了旧地址，还需要在实际渲染页面上验证这个入口。命令只分析它支持的 Markdown 标题。
