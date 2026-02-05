# 环境配置指南

本文档指导你完成所有依赖的安装，使小宇宙播客处理工具能够正常运行。

---

## 系统依赖

### 1. Python 3.10+

确保安装了 Python 3.10 或更高版本：

```bash
python3 --version
```

### 2. FFmpeg (必需)

faster-whisper 依赖 FFmpeg 进行音频处理。

#### macOS:

```bash
brew install ffmpeg
```

#### Ubuntu/Debian:

```bash
sudo apt update
sudo apt install ffmpeg
```

#### Windows:

下载 FFmpeg: https://ffmpeg.org/download.html
将 FFmpeg 添加到系统 PATH 环境变量。

验证安装：

```bash
ffmpeg -version
```

---

## Python 虚拟环境配置

### 1. 创建虚拟环境

```bash
# 在项目目录下
python3 -m venv venv
```

### 2. 激活虚拟环境

**macOS/Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

### 3. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

---

## 下载 Whisper 模型

首次运行 `transcribe.py` 或 `podcast_skill.py` 时，faster-whisper 会自动下载模型文件。

- **base 模型** (默认): 约 153MB，速度快，精度良好
- **large-v3 模型** (可选): 约 3GB，最佳精度（使用 `-m large-v3` 启用）
- 下载位置: `~/.cache/huggingface/hub/`

如需手动下载或使用镜像，可设置环境变量：

```bash
# 使用 HF Mirror 加速（中国大陆）
export HF_ENDPOINT=https://hf-mirror.com
```

---

## 测试安装

运行以下命令验证所有依赖正常：

```bash
# 测试 1: 仅下载（不需要 FFmpeg）
python xiaoyuzhou_processor.py "https://www.xiaoyuzhoufm.com/episode/xxxxx"

# 测试 2: 完整流程（需要 FFmpeg）
python podcast_skill.py "https://www.xiaoyuzhoufm.com/episode/xxxxx"
```

---

## 常见问题

### Q: FFmpeg not found 错误

**A:** 确保 FFmpeg 已安装并在 PATH 中。运行 `ffmpeg -version` 验证。

### Q: 模型下载失败

**A:** 设置 HF Mirror 环境变量或手动从 Hugging Face 下载模型。

### Q: 内存不足

**A:** 使用较小的模型（如 `medium` 或 `small`）：

```bash
python podcast_skill.py <URL> -m medium
```

### Q: 转录速度太慢

**A:** 默认的 `base` 模型已经较快。如需更快速度：
- 使用 `small` 或 `tiny` 模型（精度会降低）
- 使用 GPU（需安装 CUDA）并将 `device="cpu"` 改为 `device="cuda"`
