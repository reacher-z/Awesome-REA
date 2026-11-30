# 证据档位（Level 0、Level 1、Level 2 和未知）

[English](evidence-classes.md) · [文档索引](README.zh-CN.md)

精选条目的证据档位来自公开来源，口径版本为 `evidence-level-v1`。档位由[精选分类脚本](../scripts/classify_evidence_classes.py)写入[精选证据数据](../data/evidence-classes.json)。

## 1. 精选档位

| 档位 | 定义 | 徽章 |
| --- | --- | --- |
| Level 0 | 经过人工复核、可支撑 OSWorld 级长程任务的完整计算机操作环境。 | L0 |
| Level 1 | 复现程度足以用作强化学习环境，范围低于长程基准任务。 | L1 |
| Level 2 | 无法用作环境的复现。 | L2 |
| 未知 | 仅有笔记、缺少代码或可用文档，或来源不可读。 | ? |

`evidence_class` 的取值为 `0`、`1`、`2` 或 `null`。仅有笔记和来源不可读均显示为未知，数据中的 `unknown_reason` 分别为 `notes` 和 `unreadable`。分类脚本为已分档条目写入 `null` 作为 `unknown_reason`。仅有笔记的条目仍记录为 `observed`，来源不可读时记录为 `unknown`。复现范围（`scope`）和运行状态（`runtime_status`）单独记录。

主页支持按证据档位筛选。Level 0 和 Level 1 条目可展示文档中的演示预览。只有演示链接时显示「有 demo · 暂无截图」。

## 2. 精选判定信号

只使用条目 URL 的公开内容（GitHub REST、GitLab REST 或页面抓取）：

| 信号 | 含义 |
| --- | --- |
| `code` | URL 是代码仓库，或页面链接到代码仓库 |
| `docs` / `docs_full` | README 或页面正文 ≥ 400 字节；章节结构覆盖安装/构建与使用 |
| `download` | Release **附产物**、可执行产物直链，或**安装目标软件本身**的包命令（包名与仓库名匹配） |
| `download_links` | 从 README、README 链接的文档（如 `docs/INSTALL.md`）和 README 指向的分发页面解析到的具体下载链接与安装命令；纯项目主页不算 |
| `demo` | 非品牌的位图截图、视频平台链接或 demo/playable 链接 |

不算下载：只有 Release tag、没有产物；构建依赖（如仓库是 `foo` 时 `pip install ninja`）。
不算 demo：logo、徽章、二维码、群聊邀请、进度图、CI/Release 徽章。

判定顺序：

1. 来源不可达或不可读 → 未知（`unreadable`）。
2. 缺少代码或可用文档 → 未知（`notes`）。
3. 有代码和文档，缺少演示或下载方式 → Level 2。
4. 有代码、文档、演示和下载方式 → 自动规则最高判为 Level 1。
5. Level 0 需人工复核范围、目标版本和一手证据，并在[复核记录](../data/evidence-class-zero-reviews.json)中标为 `scope: full`。条目须为非二进制分析目标的复现案例，且有代码、覆盖安装和用法的文档、下载方式和演示。

## 3. 扫描档位

[扫描分类脚本](../scripts/classify_scan_evidence.py)根据现有扫描快照和公开补充批次生成[扫描档位数据](../data/scan-evidence-classes.json)。扫描使用以下三个档位：

| 扫描档位 | README 信号 |
| --- | --- |
| Level 1 | 同时记录安装与用法。 |
| Level 2 | 有可用文档，缺少安装或用法说明。 |
| 未知 | 缺少可用文档或来源不可读。数据保留 `unknown_reason`。 |

## 4. 方法与局限

- 分布数字从数据文件读取，不在本文维护副本：

  ```bash
  python3 - <<'PY'
  import collections, json
  curated = json.load(open('data/evidence-classes.json', encoding='utf-8'))
  scan = json.load(open('data/scan-evidence-classes.json', encoding='utf-8'))
  print('curated', curated['meta']['class_counts'], 'unknown', curated['meta']['unknown_count'])
  print('basis', collections.Counter(entry['basis'] for entry in curated['entries']))
  print('scan', scan['meta']['class_counts'], 'unknown', scan['meta']['unknown_count'])
  PY
  ```

- Level 0 是 `evidence_class == 0` 与 `data/evidence-class-zero-reviews.json` 中 `scope: full` 的交集。
- GitHub token 只发送到 `api.github.com`；跨域重定向会剥离认证头。普通页面抓取不携带 token。
- 图片过滤掉 logo、徽章、二维码、群聊和赞助链接，避免把品牌图当成 demo。
- 主页预览由 [`scripts/build_evidence_previews.py`](../scripts/build_evidence_previews.py) 选取并写入 [`data/evidence-previews.json`](../data/evidence-previews.json)；[`scripts/fetch_previews.py`](../scripts/fetch_previews.py) 在构建前写入 `.cache/previews/`，来源依次为：已缓存的图片、awesomerea.org 正在提供的副本（由 `previews/sources.json` 指明，并按 `build-manifest.json` 校验）、上游主机（最多尝试三次），因此站点已有的图片不会因主机变慢而消失，构建复制到站点的 `previews/` 目录，页面不外链第三方图片。安装了 Pillow 时（发布构建按 [publish-requirements.txt](../scripts/publish-requirements.txt) 安装），[`scripts/preview_thumbs.py`](../scripts/preview_thumbs.py) 另在 `previews/thumbs/` 写入宽度不超过 480 px 的 WebP 缩略图。`/resources/` 的条目行显示缩略图并链接完整截图（视频封面只显示、不加链接）。无法转换或转换后不更小的图片保留原图，构建会输出原因。首页和条目页显示原图。
- 单条复核使用 [`scripts/verify_evidence_entry.py`](../scripts/verify_evidence_entry.py)。

## 5. 重新生成

```bash
python3 scripts/classify_evidence_classes.py            # 带本地缓存
python3 scripts/classify_evidence_classes.py --fresh    # 忽略缓存全部重抓
python3 scripts/classify_evidence_classes.py --ids <id,...> --merge  # 只复核新增记录
python3 scripts/classify_scan_evidence.py               # 对扫描快照确定性生成
python3 scripts/build_evidence_previews.py                  # 本次未找到媒体时保留已有预览
python3 scripts/build_evidence_previews.py --drop-missing   # 删除本次未找到的预览
python3 scripts/fetch_previews.py
python3 scripts/build_site.py
python3 scripts/verify_evidence_entry.py <entry-url>
```

`build_site.py` 把 `evidence_class`、`evidence_status`、`scope`、`runtime_status`、`evidence_review` 与预览字段合并进 `catalog.json` / `catalog-index.json`，为仓库视图写出紧凑的 `scan-classes.json`，并要求每个精选条目均有证据记录。`/api/v1/resources.json`、其 CSV 版本和每个条目的 `record.json` 都带有 `evidence_class`、`evidence_status`、`scope`、`preview_kind` 与绝对地址 `preview_url`；这些字段自 API 1.1.0 版起提供，位于 CSV 的最后五列。`/downloads/` 数据包也带有同样的字段。
