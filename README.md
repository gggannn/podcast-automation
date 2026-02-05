# 小宇宙播客自动化工具

> 从小宇宙分享链接一键下载、转录并结构化总结播客内容。

---

## 功能概览

1. **下载**: 自动解析小宇宙页面并下载 MP3 音频
2. **转录**: 使用 `faster-whisper` 本地转录，无需 API 费用
3. **总结**: 按照知识模板结构化输出（需手动处理或配合 AI）

---

## 快速开始

### 1. 环境配置

首次使用请先安装依赖：

```bash
# 安装 FFmpeg (macOS)
brew install ffmpeg

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装 Python 依赖
pip install -r requirements.txt
```

详细配置请参考 [SETUP.md](SETUP.md)。

### 2. 使用完整流程

```bash
python podcast_skill.py "https://www.xiaoyuzhoufm.com/episode/xxxxx"
```

输出：
```
output/
├── audio/
│   └── {episode_id}_{title}.mp3
└── transcripts/
    └── {episode_id}_{title}.txt
```

### 3. 分步骤使用

**仅下载音频:**
```bash
python xiaoyuzhou_processor.py "https://www.xiaoyuzhoufm.com/episode/xxxxx"
```

**仅转录已有音频:**
```bash
python transcribe.py "path/to/audio.mp3"
```

---

## 命令行参数

### podcast_skill.py (完整流程)

```bash
python podcast_skill.py <URL> [OPTIONS]

Options:
  -o, --output DIR    输出目录 (默认: output/)
  -m, --model SIZE    Whisper 模型大小 (默认: base)
                      可选: tiny, base, small, medium, large-v2, large-v3
```

### transcribe.py (转录)

```bash
python transcribe.py <AUDIO> [OPTIONS]

Options:
  -o, --output FILE    输出文件路径
  -m, --model SIZE     模型大小
  -l, --language CODE  语言代码 (默认: zh)
  --compute-type TYPE  计算类型 (默认: int8)
```

---

## 输出文件格式

转录文件包含时间戳：

```
# Transcript: episode_title
# Language: zh
# Duration: 1:23:45
# ==================================================

[0:00:00 - 0:00:15] 欢迎来到本期节目...
[0:00:15 - 0:00:30] 今天我们要讨论的是...
...
```

---

## AI 总结

转录完成后，使用 `SUMMARY_TEMPLATE.md` 模板和 AI 辅助生成结构化总结。

在 Claude Code 中：

```bash
# 读取转录文件
cat output/transcripts/{transcript_file}.txt

# 然后执行 AI 总结
```

---

## 同步到 Obsidian

### 配置

首次使用需创建个人配置文件：

```bash
# 复制配置示例
cp config.example.py config.py

# 编辑 config.py，填入你的 Obsidian vault 路径
# OBSIDIAN_VAULT = "/path/to/your/obsidian/vault"
```

或使用环境变量：

```bash
export OBSIDIAN_VAULT="/path/to/your/obsidian/vault"
```

### 同步文件

```bash
# 同步所有总结文件
python sync_to_obsidian.py

# 同步特定文件
python sync_to_obsidian.py "Vol.255_东南亚_文化洋葱_总结.md"
```

---

## 项目结构

```
translate-project/
├── podcast_skill.py        # 完整流程入口
├── xiaoyuzhou_processor.py # 音频下载模块
├── transcribe.py           # 转录模块
├── sync_to_obsidian.py     # 同步总结到 Obsidian
├── config.example.py       # 配置文件示例
├── requirements.txt        # Python 依赖
├── SUMMARY_TEMPLATE.md     # 知识总结模板
├── SETUP.md               # 环境配置指南
├── .gitignore             # Git 忽略规则
└── README.md              # 本文件
```

---

## 从 Git 安装

如果你的朋友从 Git 获取此项目：

```bash
# 1. 克隆项目
git clone <your-repo-url>
cd translate-project

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 创建个人配置
cp config.example.py config.py
# 编辑 config.py，填入你的 Obsidian vault 路径

# 5. 开始使用
python podcast_skill.py "https://www.xiaoyuzhoufm.com/episode/xxxxx"
```

---

## 技术栈

| 功能 | 技术方案 |
|------|----------|
| 音频下载 | requests + BeautifulSoup4 |
| 转录 | faster-whisper (base, int8) |
| AI 总结 | Claude Code / Claude API |

---

## 注意事项

- 首次运行会自动下载 Whisper 模型（默认 base 约 153MB）
- 转录速度取决于 CPU 性能，1 小时音频约需 10-20 分钟
- 默认使用 `base` 模型（153MB），速度较快，精度良好
- 需要更高精度时可使用 `large-v3` 模型（约 3GB，添加 `-m large-v3` 参数）
