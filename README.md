# 音频拼接工具

一个简单易用的Web音频拼接工具，支持无损拼接、拖拽排序等功能。

## 功能特点

- 🎵 **无损拼接**：保持原始音质，支持多种音频格式
- 📁 **多格式支持**：MP3、WAV、FLAC、AAC、OGG、M4A、WMA
- 🎯 **拖拽排序**：直观地调整音频拼接顺序
- 🚀 **简单易用**：Web界面，无需复杂配置
- 📱 **响应式设计**：支持桌面和移动设备

## 安装要求

### 前置要求

- Python 3.8+
- FFmpeg (必须安装)

### 安装FFmpeg

#### Windows
1. 访问 https://ffmpeg.org/download.html
2. 下载Windows版本的FFmpeg
3. 解压到某个目录
4. 将FFmpeg的bin目录添加到系统环境变量PATH

#### macOS
```bash
brew install ffmpeg
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

## 安装使用

1. 克隆或下载本项目
```bash
git clone https://github.com/你的用户名/audio_splicing_tool.git
cd audio_splicing_tool
```

2. 安装Python依赖
```bash
pip install -r requirements.txt
```

3. 运行服务
```bash
python main.py
```

4. 在浏览器中打开 http://localhost:8000

## 使用说明

1. **上传音频**：点击或拖拽音频文件到上传区域
2. **调整顺序**：拖拽文件项调整拼接顺序
3. **开始拼接**：点击"开始拼接"按钮
4. **下载结果**：拼接完成后下载合并后的音频文件

## 技术栈

- **后端**：FastAPI (Python)
- **前端**：原生HTML/CSS/JavaScript
- **音频处理**：FFmpeg

## 项目结构

```
audio_splicing_tool/
├── main.py          # 后端API和前端HTML
├── requirements.txt # Python依赖
├── uploads/         # 上传文件临时目录（自动创建）
└── outputs/         # 合并输出目录（自动创建）
```

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！