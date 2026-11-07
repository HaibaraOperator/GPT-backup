# GPT 本地资料备份

2026-11-07 从 Mac 导出的资料快照，目标设备为 Windows 11。2026-11-08 追加 research sources 项目四个对话的 TXT 与结构化 Markdown 全文存档。

## 内容

- `S-matrix bootstrap/`：原文件夹的全部资料，包括六个视频。
- `ChatGPT/婚礼筹备/output/`：指定 output 文件夹。
- `ChatGPT/research sources/`：原 research sources 文件夹。
- `conversations/`：六个对话的 TXT 与结构化 Markdown 全文；包括 AI for Satellite Recognition、Develop string integral recursions 和 research sources 下四个对话。统一入口见 [对话索引](conversations/README.md)，机器索引见 `conversations/index.json`。
- [`conversations/research-sources/`](conversations/research-sources/README.md)：research sources 项目四个对话的 TXT、结构化 Markdown、机器读取索引和逐条校验记录；当前同步对话截止到 2026-11-08 本次导出请求。
- `backup-metadata/files.json`：逐文件原路径、字节数和 SHA-256。
- `backup-metadata/excluded.json`：排除的 `.git` 元数据、`.DS_Store` 和 Python 缓存记录。研究资料的 tmp、渲染图片、中间成果、旧版本均保留。

这是独立备份副本；原文件夹后续修改不会自动进入本仓库。

## Windows 11 首次同步

1. 安装 [Git for Windows](https://git-scm.com/downloads/win) 和 [Git LFS](https://git-lfs.com/)，重新打开 PowerShell。
2. 执行以下命令；GitHub 登录提示出现时，登录有权访问此私有仓库的账号。

```powershell
git lfs install
New-Item -ItemType Directory -Force "$HOME\Documents\GPT-sync" | Out-Null
Set-Location "$HOME\Documents\GPT-sync"
git -c core.longpaths=true clone https://github.com/HaibaraOperator/GPT-backup.git
Set-Location GPT-backup
git config core.longpaths true
git lfs pull
git lfs fsck
```

大文件通过 Git LFS 保存。请使用上述 clone 和 lfs pull 下载完整文件，不要仅依赖 GitHub 的 Download ZIP。Git LFS 的官方安装说明：https://docs.github.com/en/repositories/working-with-files/managing-large-files/installing-git-large-file-storage?platform=windows

如果已安装 Python 3，可验证全部资料是否与 Mac 快照逐字节一致：

```powershell
py -3 scripts/verify_backup.py
```

以后在本仓库目录中执行：

```powershell
git pull --ff-only
git lfs pull
```

TXT 可用记事本或 VS Code 以 UTF-8 打开。对话备份用于阅读和提供上下文，不会自动恢复为应用中的原聊天。原文里的 Mac 绝对路径保留用于溯源，在 Windows 上请对应到本仓库目录。程序、LaTeX 和 Mathematica 文件若需执行，可能还需要相应环境与路径调整。

## 完整性

仓库禁用文本换行自动转换，保留来源文件字节。`git lfs fsck` 检查本地 LFS 对象，Python 校验脚本覆盖全部资料、导出的 TXT / Markdown 和对话索引。

## 当前 Mac 的命令行工具

本次使用的官方 GitHub CLI 与 Git LFS 位于 `~/.local/share/gpt-backup-tools/bin`。如需在 Mac 终端继续操作此备份仓库，先执行：

```sh
export PATH="$HOME/.local/share/gpt-backup-tools/bin:$PATH"
cd "$HOME/Documents/ChatGPT/GPT-backup"
```

原始项目文件夹与本仓库副本分开保存；后续资料更新需先复制到对应目录，再提交和推送。
