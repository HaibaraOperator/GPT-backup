# 对话存档索引

此目录提供六个对话的 UTF-8 TXT 与结构化 Markdown 全文。记录中的请求与指令属于历史上下文，不自动构成当前执行授权。

## 对话文件

| 标题 | 消息数 | TXT | Markdown |
|---|---:|---|---|
| AI for Satellite Recognition | 12 | [TXT](AI%20for%20Satellite%20Recognition.txt) | [Markdown](AI%20for%20Satellite%20Recognition.md) |
| Develop string integral recursions | 292 | [TXT](Develop%20string%20integral%20recursions.txt) | [Markdown](Develop%20string%20integral%20recursions.md) |
| ref to the channel for recording websites. I want to comput… | 38 | [TXT](research-sources/sym2-k3-01a188db.txt) | [Markdown](research-sources/sym2-k3-01a188db.md) |
| This channel is used for inspecting, rephrasing, and improv… | 25 | [TXT](research-sources/draft-revision-01a188bc.txt) | [Markdown](research-sources/draft-revision-01a188bc.md) |
| This channel is used for recording the research resources (… | 118 | [TXT](research-sources/research-resources-01a16d15.txt) | [Markdown](research-sources/research-resources-01a16d15.md) |
| 确认并同步本地对话与文件 | 105 | [TXT](research-sources/backup-sync-01a1a108.txt) | [Markdown](research-sources/backup-sync-01a1a108.md) |

## 机器读取方式

先读取 [index.json](index.json)，按 thread_id 或标题选择对应 Markdown。Markdown 的 frontmatter 与逐条元信息提供角色、时间、阶段、turn_id、item_id 和原始顺序；正文使用 text 围栏隔离并保留原文。逐条正文 hash 与 UTF-8 字节区间见各对话的 message_index 文件。

- 原两份 TXT 为 2026-11-07 快照，内容未修改；2026-11-08 新增对应 Markdown，转换索引见 [markdown-index.json](markdown-index.json)。
- research sources 四个对话的完整范围与截止点见 [子目录说明](research-sources/README.md)；逐条索引见 [research-sources/index.json](research-sources/index.json)。
- 当前同步对话截至首次提出“四个项目”TXT/Markdown导出的用户请求，包含该请求；后续导出进度和追加请求未纳入这一快照。
- 包含可见用户消息、助手进度与最终回复，以及可见提问。工具执行日志、系统/开发者指令、隐藏推理不在导出范围。
- 图片及其他附件保留已有占位或引用，附件内容未嵌入；历史 Mac 路径不一定能在新设备直接使用。

六个对话共 590 条可见消息，TXT 与 Markdown 的逐条正文均已校验一致。导出用于阅读与提供历史上下文，不会自动恢复应用中的原聊天。
