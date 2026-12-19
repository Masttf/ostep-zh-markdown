# 阅读网站

网站使用 Quarto 1.9.38，将仓库现有 Markdown 生成静态阅读网页；正文仍在原章节目录维护，**不会打包发布 `pdf/` 目录中的 PDF 文件**。

网站相关文件集中在本目录，保留原有章节与图片目录结构：

```text
website/
  README.md             网站维护说明
  scripts/
    build.py            生成页面、导航与资源映射（自动排除 PDF）
    check.py            检查网页链接、图片、原文一致性及无 PDF 泄漏
    reader.js           表格滚动、原图查看、精确小节号搜索排序
  styles/
    reader.css          阅读界面样式
    local-fonts.scss    禁用外部字体，沿用系统字体
  tests/                生成器与交互回归检查
  requirements.txt      构建依赖（Pillow，用于读取图片尺寸）
  package.json          交互测试依赖（不会加载到网站）
  build/                自动生成，不提交
    _quarto.yml         生成的 Quarto 配置
    manifest.json       来源与资源映射
    check-report.json   检查结果
    _site/              生成的 HTML 网站
```

## 本地构建与预览

在仓库根目录运行（本地需安装 [Quarto](https://quarto.org/)）：

```sh
python3 -m pip install -r website/requirements.txt
python3 website/scripts/build.py
quarto render website/build
python3 website/scripts/check.py
quarto preview website/build --no-browser
```

生成器会清空并重建 `website/build/`，请勿在其中编辑正文。

## 运行测试

```sh
python3 -m unittest discover -s website/tests -p 'test_*.py'
npm install --prefix website --ignore-scripts --no-audit --no-fund
npm test --prefix website
# 以下检查需要先完成 quarto render website/build
npm run test:search --prefix website
```

## GitHub Pages 部署

`.github/workflows/website.yml` 会在推送到 `main` 分支（或手动触发）时自动执行：

1. 校验原始 Markdown 文档（`维护工具/tools/check_release.py`）；
2. 运行生成器单元测试、生成页面（排除 `pdf/`）；
3. 运行前端交互测试、使用 Quarto 渲染静态站；
4. 校验所有站内链接、锚点、图片资源及搜索索引，并确认无 PDF 文件被打包；
5. 自动发布 `website/build/_site` 到 GitHub Pages。

GitHub 仓库设置要求：

- **Settings → Pages → Build and deployment → Source**：选择 **GitHub Actions**。
- **Settings → Environments → github-pages**：确认允许 `main` 分支部署。

构建脚本会通过 `SITE_URL` 自动同步 GitHub Pages 后台配置的网址（默认 `https://<用户名>.github.io/<仓库名>/` 或绑定的自定义域名），通过 `GITHUB_REPOSITORY` 自动生成顶部与页脚的仓库链接。
