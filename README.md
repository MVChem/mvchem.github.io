# 储红康个人主页 · chuhongkang.com

储红康（Hongkang Chu）的学术主页。2026-11-23 起使用本站自己的版式（`frontend/src/site.css`），不再沿用 chenfangcs.com 的参考样式：首页顶部为头像、简介、研究方向标签和联系方式，各页为单栏正文，页脚显示联系卡片；支持浅色和深色模式。头像使用本人提供的 `frontend/public/photos/chuhongkang-centered.png`，在首页 200px（手机 112px）的圆形区域中采用突出脸部的大头照裁切，原图保持不变。

网站源码位于 `MVChem/mvchem.github.io` 的 `main` 分支，GitHub Pages 从 `gh-pages` 分支发布。

## 页面和交互

- About：本人介绍、研究方向、新闻、精选项目、全部论文和简要研究经历。
- Research：六个研究方向卡片（具身智能、MR 成像与波谱、合成媒体检测、多模态与医学 AI、蛋白质语言模型、视频理解与三维视觉），以及中科院 / 国科大、浙大合作、UIUC 远程研究实习和本科研究经历的时间线和教育经历。
- Publications：按年份分组，2027 年列出 ICLR 录用的 MedCaseAgent 和 TRACE。其余论文包括 MRM 投稿、ClueAegis、MRL、赵传文一作的 JPCL、ISMRM 2026 录用摘要 和本科 IJMS 论文。每篇保留完整作者顺序和状态，可展开 Summary。
- [Projects](https://chuhongkang.com/projects/) 按具身智能、视觉与医学 AI、论文分组，沿用双栏卡片。首页精选 Ego2Agent、SO-ARM101、MedWorld-JEPA 和 VideoAudience。
- [具身实验页](https://chuhongkang.com/projects/embodied/) 展示 Ego2Agent 的四次固定画面回放、SO-ARM101 真机与仿真、空间记忆任务示意图和键盘输入回放。项目简介和实验文字来自 `backend/content/public_profile.json`，素材在 `frontend/public/experiments/`。导航实验按无反馈、里程计、碰撞、两者都有的顺序读取四次决策，访客切换反馈即可对比。页面提供城镇漫游、教堂、航拍三段实景渲染和教堂模型图。两组机械臂实验各有真机与仿真回放，所有视频均按需播放。
- Vertebrae Study：`/projects/vertebrae/` 的椎骨分割研究展示，副标题为 SuPreM vertebrae segmentation and postprocessing。包含两例官方CT的前后对比、改动定位、窗宽窗位、标签筛选、真实3D曲面和逐椎骨统计。任务来源注明 JHU 的 Zongwei Zhou 实验室和 SuPreM / AbdomenAtlasDemo；明确区分后处理改动与准确率评价。旧 `/demo/` 链接自动跳转到新地址，保留查询参数和锚点。
- 中文 / 英文简历下载：按本人 2027-01-01 最新要求，在首页顶部和全站页脚的资料栏提供两个公开 PDF 下载入口（`/resume/Hongkang_Chu_CV_ZH.pdf` 与 `/resume/Hongkang_Chu_CV_EN.pdf`），取代此前移除简历下载的要求。LaTeX / Word 源文件、定向求职材料与旧版 `/cv` 页面仍不发布。
- Teaching / Personal：暂无本人确认的内容，不出现在导航；旧网址保留空状态。

顶栏导航固定在页面上方，手机上收为菜单。导航支持手机菜单、Escape 关闭、历史返回和论文锚点（研究经历中的论文标签跳到 Publications 对应条目）。页面使用 React + TypeScript + Vite；FastAPI 的 `/api/reference.json` 提供经过 Pydantic 验证的内容数据。前端使用根据内容生成的版本号读取 API，防止更新后继续显示旧的缓存标签。兼容入口 `/api/site.json` 返回同一份本人内容，旧的演示数据不再发布。

2026 年 12 月更新了 MedCaseAgent（一作）和 TRACE（二作）的 ICLR 2027 录用信息。首页新闻中的论文名分别链接到 Publications 的对应条目。MedCaseAgent 以 OpenReview 为主链接，保留 arXiv 与公开 PDF，TRACE 保留 OpenReview、arXiv 和 Figure 2 链接。旧 MDLE 演示附件仍不进入网站发布目录。

主页和页脚的 Email 按钮显示校邮地址和复制操作，保留打开邮件应用的选项。ISMRM 与 IJMS 条目使用 Accepted，按 `show_role` 控制额外署名标签，作者顺序不变。

## 论文预览图（2026-11-23）

论文和项目图片使用同一个 2:1 图框。具身项目卡片直达实验页，VidFM3D 的卡片展示局部，点击可看完整结果。论文预览按原比例居中显示（`object-fit: contain`），不裁切、不拉伸。点击图片在本页打开大图（Escape 或点击背景关闭，附论文链接），点击标题打开论文首个链接。预览图取自论文本身的公开图：

| 论文 | 来源 | 图 |
| --- | --- | --- |
| MRM 投稿 | 作者提供的稿件 | Figure 2，重建网络结构 |
| MedCaseAgent | arXiv 2610.32258 源文件 | `medcaseagent_teaser.pdf`（裁去左侧输入栏） |
| TRACE | [arXiv 2609.25775](https://arxiv.org/html/2609.25775v1#S3.F2) | Figure 2，完整流程图 |
| ClueAegis | arXiv 2605.25009 源文件 | `pipline.pdf`（完整流程图） |
| MRL CycleGAN | PMC13352062，CC BY-NC-ND 4.0 | 官方 graphical abstract，只缩放不改动 |
| ISMRM 2026 | ISMRM 官方摘要页的 preview 图 | 原图 |
| IJMS | [PMC11049818](https://pmc.ncbi.nlm.nih.gov/articles/PMC11049818/#ijms-25-04507-f005)，CC BY 4.0 | Figure 5，分类 UMAP |
| JPCL | [ACS Supporting Information](https://doi.org/10.1021/acs.jpclett.5c03529.s001)，CC BY-NC 4.0 | Figure S3，Bland–Altman 相位偏差图 |

`backend/content/public_profile.json` 中每篇论文的 `preview` 字段二选一：`{"src": "/papers/<id>.webp"}` 显示图片，`{"label": ..., "caption": ...}` 显示文字卡片。新增论文时加入 `preview` 字段；需要新图时在 `scripts/build_paper_previews.py` 的 `PREVIEWS` 里登记来源和裁切范围，再运行：

```bash
.venv/bin/python -m pip install -r backend/requirements-dev.txt
.venv/bin/python scripts/build_paper_previews.py            # 全部
.venv/bin/python scripts/build_paper_previews.py trace      # 单篇
```

脚本把下载缓存到 `.runtime/paper-previews/`（不进 Git），将 WebP 输出到 `frontend/public/papers/`。所有预览图保留完整图和原始比例（长边最多 1800px），不再补白至 800×500。若要换成本人提供的图，直接放入 `frontend/public/papers/<id>.webp`（任意比例）并把 `preview` 改成 `src` 形式即可。

首页的 Selected Projects 和 Projects 页展示项目完整论文标题，以及 VideoAudience Figure 1 和 MedWorld-JEPA Figure 2。点击图片可查看大图。项目标题、卡片和大图中的 `GitHub (private)` 链接，以及 Research 和 Experience 中的同名项目，均在新标签页打开对应的私有仓库首页。访客需登录有权限的 GitHub 账号才能访问。网站不托管或直接链接这两份稿件。

Projects 中 Vertebrae Study 的预览图 `frontend/public/figures/vertebrae-study.webp` 截自线上 `/projects/vertebrae/` 的 Before/After 矢状面视图（2× 截图，裁成 16:10）；该图在图框中铺满显示（`fit: cover`）。

## 本地运行

首次安装依赖：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
npm --prefix frontend ci --include=dev
```

在项目目录启动后端：

```bash
.venv/bin/python -m uvicorn backend.app:app --host 127.0.0.1 --port 8038
```

另一个终端启动前端：

```bash
npm --prefix frontend run dev
```

访问 [http://localhost:5178](http://localhost:5178)。Vite 会将 `/api` 请求转给 FastAPI。

## 构建和静态发布

```bash
.venv/bin/python scripts/build_personal_content.py
npm --prefix frontend run build
.venv/bin/python scripts/export_static.py
```

构建后可通过 [http://localhost:8038](http://localhost:8038) 直接访问 FastAPI 提供的页面。

静态导出包含本人栏目入口、API 数据快照、`404.html` 和 `.nojekyll`，可放到 GitHub Pages。`frontend/public/CNAME` 保留域名 `chuhongkang.com`。GitHub Pages 在线上读取静态数据快照，FastAPI 用于本地开发和导出。

Vertebrae Study 由React组件渲染，通过FastAPI的 `/api/demo/vertebrae.{version}.json` 获取经过验证的数据；静态发布导出相同接口。网页保留采样切片的原生像素，用两个PNG分别无损编码CT的16位HU及前后标签，再在浏览器计算窗宽、透明度和改动叠加。每方向包含57–75张实际切片，覆盖主体、各椎骨及改动区域；界面标明原始切片位置和采样数量。3D曲面按毫米坐标导出，按需加载gzip包。完整网格统计和精炼预测下载与本地研究结果一致。

导出研究数据使用已经完成的10月6日项目，不重新推理，不复制模型权重、原上游代码、邮件或完整CT卷。生成的网页数据约148MiB，不进入源码分支；发布脚本会将构建后的数据写入 `gh-pages`。重建命令：

```bash
/home/data2/chk/workspace/2026/10/06/bodymaps_research_warmup/backend/.venv/bin/python scripts/export_vertebrae_demo.py --source /home/data2/chk/workspace/2026/10/06/bodymaps_research_warmup
npm --prefix frontend run build
.venv/bin/python scripts/export_static.py
```

本地像素来源核验：使用上述研究环境运行 `scripts/verify_demo_export.py --source ...`。浏览器核验脚本 `scripts/check_research_demo.cjs` 可接受本地静态入口或线上域名，检查两例、三方向、HU、标签、前后曲面、下载、手机操作和首页往返；结果与截图保存在 `artifacts/demo_*`。

本项目的发布脚本仅接受 `MVChem/mvchem.github.io` 仓库，保留 `gh-pages` 历史和现有域名配置。发布前先检查构建内容：

```bash
.venv/bin/python scripts/publish.py
```

## 内容和文件

- `frontend/src/App.tsx`：导航、路由、手机菜单、带版本号的内容读取。
- `frontend/src/components/ReferenceDocument.tsx`：把经过验证的页面数据渲染为 React 元素。
- `frontend/src/components/Lightbox.tsx`：论文和项目图片的大图查看。
- `frontend/src/site.css`：全站样式（颜色取自论文配图色板：蓝 #4B91C6、粉 #B94C71、绿 #40854C、紫 #7A5BA6），含深色模式。
- `backend/content/public_profile.json`：唯一公开内容编辑源，含本人资料、经历及允许公开的论文。
- `scripts/build_personal_content.py`：从公开内容生成网页；可用 `--documents` 生成本地 PDF 和预览，不会写入发布目录。
- `backend/content/reference.json`：生成的语义页面数据；不要单独编辑。
- `backend/content/documents/`：本地 CV 和 Resume LaTeX 源文件，不作为网页内容发布。
- `frontend/public/`：本人照片、字体、图标和域名配置。
- `SOURCE_NOTICE.md`：参考内容和素材来源。

源代码位于 `main` 分支（2026-11-23 起；此前在 `feat/chenfang-homepage`），静态构建发布到 `gh-pages`。原主页和参考作者版本保留在 Git 历史中。

## 主页访问统计（2026-10-09）

主页和 About 页底部接入 MapMyVisitors 的官方图片组件，显示真实访客地图和累计 pageviews；使用 eager 图片加载，打开主页就发起统计请求，不需要滚动到底部。统计入口为 [chuhongkang.com 的访客统计](https://mapmyvisitors.com/web/1c8re)。第三方图片加载期间或失败时，显示随本站发布的真实地图快照，并标明快照日期；快照不是实时统计，也不能记录第三方连接失败时的访客。实时图片请求八秒超时后自动重试，最多两次；提供手动重试并在网络恢复时重连。迟到的成功响应也能恢复实时地图，离开页面会清理重试计时器。

组件在 `frontend/src/components/VisitorMap.tsx`，样式在同目录的 `visitor-map.css`。公开 widget key 属于 `https://chuhongkang.com/`，不能替换成其他人的代码。此方案由浏览器直接请求 MapMyVisitors，不依赖额外服务器；统计按该服务的 pageview 定义累计，从接入开始，初期数据包含接入检查。当前仅统计主页及 About 页，不代表所有子页面的总访问量，也不能用于确定访问者身份。所在地是基于 IP 的近似位置，VPN/代理可能影响结果。

账号按用户指示使用 UCAS 校邮箱。登录凭据只保存在本机 `~/.local/share/mapmyvisitors/account.json`，目录权限 `0700`，文件权限 `0600`；不进入 Git、构建或网页。可用该邮箱在官网重置密码。`.runtime/` 中的接入会话也是私有数据，已加入 Git 忽略。

官方图片地址和统计入口统一在 `frontend/src/components/visitor-map-config.json`。快照在 `frontend/src/assets/visitor-map.png`，采集日期和尺寸在相邻 JSON 中；Vite 会生成带内容哈希的本站资源地址。快照按需更新，更新请求本身也可能计入服务商的 pageviews，不设置周期刷新以免持续增加检查流量。更新后需要重新构建、导出和发布：

```bash
.venv/bin/python scripts/refresh_visitor_map.py
npm --prefix frontend run build
.venv/bin/python scripts/export_static.py
```

运行中的 FastAPI 入口可用 `.venv/bin/python scripts/check_visitor_map.py http://127.0.0.1:8038` 验证断线、有限重试、手动恢复、网络恢复、请求超时及手机布局。脚本拦截第三方统计请求，不额外增加 pageviews；结果和截图保存在 `artifacts/visitors/`。

## 检查

```bash
npm --prefix frontend run build
.venv/bin/python -m unittest backend.test_app -v
.venv/bin/python -m pip install -r backend/requirements-dev.txt
.venv/bin/python scripts/verify_replica.py http://127.0.0.1:5178
```

浏览器检查默认使用 `/usr/bin/google-chrome`，可用环境变量 `CHROME_BIN` 指定其他 Chrome / Chromium，覆盖四个导航栏目和两个旧链接、320–1440 像素的八种宽度、图片大图查看、手机菜单、中英文简历 PDF 下载与历史返回，并确认旧版 `/cv` 栏目和未公开文档未发布。截图和结果输出到 `artifacts/`。后端检查另核对公开数据、本人头像及移除的文档地址。
