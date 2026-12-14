# 图书价格采集与分析

从 Books to Scrape 首页采集图书，比较不同星级的价格分布，导出筛选后的书单。

**[下载 Windows 免安装包（16.3 MB）](https://github.com/darkAuska/book-price-analyzer/releases/download/v1.0.0/BookPrice-Windows-x64.zip)**

请下载上面的完整包。GitHub 自动生成的 Source code 压缩包没有附带 Python 运行环境。

## Windows 10 / 11 x64

1. 下载 **BookPrice-Windows-x64.zip**，右键选择“全部解压”。
2. 打开解压后的 BookPrice 文件夹，双击 **Start.bat**。保留旁边的 runtime 文件夹，无需另装 Python。
3. 首次启动显示 20 本离线样本。点击“在线采集”可刷新首页。如果网络不可用，仍能筛选、统计和导出。

## 试一试

选择“四星及以上”，按“价格从低到高”排列。离线样本中有 8 本符合条件，第一本是 Set Me Free（£17.46）。搜索 free 后导出 CSV，文件会只保留这一条记录。点击“重置”恢复全部记录。

![四星及以上书单](docs/preview.png)

## 文件说明

- [app.py](app.py) 为 Python 源码。macOS 和 Linux 用户需安装带 Tkinter 的 Python 3.9 或更高版本，在项目目录执行 `python3 app.py`。
- [PDF 报告](docs/report.pdf) 和 [Word 报告](docs/report.docx) 保留空白身份栏。项目中的 _fy 为示例后缀。
- [操作录屏](docs/demo.mp4) 长 58 秒，含合成语音与内嵌中文字幕。[独立字幕](docs/sub.srt) 也可下载。
- Start.bat 调用随包附带的 Windows 运行环境。若看不到按钮，请尝试调低显示缩放比例。遇到启动错误，请确认压缩包已完整解压，且系统为 Windows x64。

## 数据与运行环境

数据取自 [Books to Scrape](https://books.toscrape.com/) 练习站点，价格和星级为模拟数据。程序仅在点击在线采集后请求一次首页，导出文件保存在用户指定的位置。

Windows 压缩包包含 [CPython 3.12.10 嵌入版](https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip) 和同版本 [Tcl/Tk 组件](https://www.python.org/ftp/python/3.12.10/amd64/tcltk.msi)。相应许可见包内 runtime/LICENSE.txt 和 Tcl/Tk 目录中的许可文件。
