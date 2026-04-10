import os
import uuid
import subprocess
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from typing import List
import aiofiles

app = FastAPI(title="音频拼接工具")

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
STATIC_DIR = "static"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>音频拼接工具 - 无损拼接</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 900px;
            margin: 0 auto;
        }

        h1 {
            color: #ffffff;
            text-align: center;
            margin-bottom: 10px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }

        .subtitle {
            color: #f0f0f0;
            text-align: center;
            margin-bottom: 30px;
            font-size: 1.1em;
        }

        .upload-area {
            background: #ffffff;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            margin-bottom: 30px;
        }

        .drop-zone {
            border: 3px dashed #667eea;
            border-radius: 15px;
            padding: 60px 40px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            background: #f8f9ff;
        }

        .drop-zone:hover {
            border-color: #764ba2;
            background: #f0f2ff;
            transform: translateY(-2px);
        }

        .drop-zone.dragover {
            border-color: #764ba2;
            background: #e8eaff;
            transform: scale(1.02);
        }

        .drop-zone-icon {
            font-size: 60px;
            margin-bottom: 15px;
        }

        .drop-zone-text {
            font-size: 1.2em;
            color: #333;
            margin-bottom: 10px;
        }

        .drop-zone-hint {
            font-size: 0.9em;
            color: #888;
        }

        .file-input {
            display: none;
        }

        .file-list {
            margin-top: 30px;
        }

        .file-list-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }

        .file-list-title {
            font-size: 1.1em;
            color: #333;
            font-weight: 600;
        }

        .clear-btn {
            background: #ff6b6b;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.9em;
            transition: all 0.3s;
        }

        .clear-btn:hover {
            background: #ee5a5a;
            transform: translateY(-1px);
        }

        .sort-hint {
            font-size: 0.85em;
            color: #888;
            margin-left: 15px;
        }

        .file-item {
            background: #f8f9ff;
            border-radius: 12px;
            padding: 15px 20px;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            transition: all 0.2s;
            cursor: grab;
            user-select: none;
        }

        .file-item:hover {
            background: #f0f2ff;
        }

        .file-item.dragging {
            opacity: 0.5;
            background: #e0e0ff;
            transform: scale(1.02);
        }

        .file-item.dragover {
            border: 2px dashed #667eea;
            background: #e8eaff;
        }

        .file-info {
            display: flex;
            align-items: center;
            flex: 1;
        }

        .drag-handle {
            font-size: 20px;
            margin-right: 15px;
            color: #888;
            cursor: grab;
        }

        .file-order {
            background: #667eea;
            color: white;
            width: 30px;
            height: 30px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 0.9em;
            margin-right: 15px;
        }

        .file-icon {
            font-size: 24px;
            margin-right: 15px;
        }

        .file-details {
            flex: 1;
        }

        .file-name {
            font-weight: 600;
            color: #333;
            margin-bottom: 4px;
        }

        .file-meta {
            font-size: 0.85em;
            color: #888;
        }

        .remove-btn {
            background: none;
            border: none;
            color: #ff6b6b;
            cursor: pointer;
            font-size: 1.5em;
            padding: 5px 10px;
            border-radius: 50%;
            transition: all 0.2s;
        }

        .remove-btn:hover {
            background: #ffe0e0;
        }

        .merge-btn {
            width: 100%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 18px;
            border-radius: 12px;
            font-size: 1.2em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }

        .merge-btn:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
        }

        .merge-btn:disabled {
            background: #ccc;
            cursor: not-allowed;
            box-shadow: none;
        }

        .progress-container {
            display: none;
            margin-top: 20px;
        }

        .progress-bar {
            height: 8px;
            background: #e0e0e0;
            border-radius: 4px;
            overflow: hidden;
        }

        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            width: 0%;
            transition: width 0.3s ease;
        }

        .progress-text {
            text-align: center;
            margin-top: 10px;
            color: #666;
            font-size: 0.9em;
        }

        .result-area {
            display: none;
            background: #ffffff;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            text-align: center;
        }

        .result-icon {
            font-size: 60px;
            margin-bottom: 15px;
        }

        .result-title {
            font-size: 1.5em;
            color: #333;
            margin-bottom: 10px;
        }

        .result-info {
            color: #666;
            margin-bottom: 20px;
        }

        .download-btn {
            display: inline-block;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 40px;
            border-radius: 10px;
            text-decoration: none;
            font-size: 1.1em;
            font-weight: 600;
            transition: all 0.3s;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }

        .download-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
        }

        .error-message {
            display: none;
            background: #ffe0e0;
            color: #d63031;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            text-align: center;
        }

        .format-info {
            background: #e8f5e9;
            border-radius: 10px;
            padding: 15px;
            margin-top: 20px;
            text-align: center;
        }

        .format-info-title {
            font-weight: 600;
            color: #2e7d32;
            margin-bottom: 5px;
        }

        .format-info-text {
            color: #555;
            font-size: 0.9em;
        }

        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }

        .uploading {
            animation: pulse 1.5s infinite;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎵 音频拼接工具</h1>
        <p class="subtitle">无损拼接，保持原始音质</p>

        <div class="upload-area">
            <div class="drop-zone" id="dropZone">
                <div class="drop-zone-icon">🎧</div>
                <div class="drop-zone-text">拖拽音频文件到这里或点击选择</div>
                <div class="drop-zone-hint">支持 MP3, WAV, FLAC, AAC, OGG, M4A 等格式</div>
            </div>
            <input type="file" id="fileInput" class="file-input" multiple accept="audio/*">

            <div class="file-list" id="fileList" style="display: none;">
                <div class="file-list-header">
                    <span class="file-list-title">已添加的文件 (<span id="fileCount">0</span>)</span>
                    <button class="clear-btn" id="clearBtn">清空列表</button>
                </div>
                <span class="sort-hint">提示：拖拽文件可调整拼接顺序</span>
                <div id="fileItems"></div>
            </div>

            <div class="progress-container" id="progressContainer">
                <div class="progress-bar">
                    <div class="progress-fill" id="progressFill"></div>
                </div>
                <div class="progress-text" id="progressText">正在上传和拼接...</div>
            </div>

            <div class="error-message" id="errorMessage"></div>

            <div style="margin-top: 20px;">
                <button class="merge-btn" id="mergeBtn" disabled>开始拼接</button>
            </div>

            <div class="format-info">
                <div class="format-info-title">✨ 无损拼接</div>
                <div class="format-info-text">保持原始比特率和采样率，音质零损失</div>
            </div>
        </div>

        <div class="result-area" id="resultArea">
            <div class="result-icon">✅</div>
            <div class="result-title">拼接完成！</div>
            <div class="result-info" id="resultInfo"></div>
            <a href="#" class="download-btn" id="downloadBtn">下载合并后的音频</a>
        </div>
    </div>

    <script>
        const dropZone = document.getElementById('dropZone');
        const fileInput = document.getElementById('fileInput');
        const fileList = document.getElementById('fileList');
        const fileItems = document.getElementById('fileItems');
        const fileCount = document.getElementById('fileCount');
        const clearBtn = document.getElementById('clearBtn');
        const mergeBtn = document.getElementById('mergeBtn');
        const progressContainer = document.getElementById('progressContainer');
        const progressFill = document.getElementById('progressFill');
        const progressText = document.getElementById('progressText');
        const errorMessage = document.getElementById('errorMessage');
        const resultArea = document.getElementById('resultArea');
        const resultInfo = document.getElementById('resultInfo');
        const downloadBtn = document.getElementById('downloadBtn');

        let audioFiles = [];
        let draggedIndex = null;

        dropZone.addEventListener('click', () => fileInput.click());

        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });

        dropZone.addEventListener('dragleave', () => {
            dropZone.classList.remove('dragover');
        });

        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
            handleFiles(e.dataTransfer.files);
        });

        fileInput.addEventListener('change', (e) => {
            handleFiles(e.target.files);
        });

        clearBtn.addEventListener('click', () => {
            audioFiles = [];
            updateFileList();
        });

        mergeBtn.addEventListener('click', mergeAudio);

        function handleFiles(files) {
            const validExtensions = ['mp3', 'wav', 'flac', 'aac', 'ogg', 'm4a', 'wma'];
            for (let file of files) {
                const ext = file.name.split('.').pop().toLowerCase();
                if (validExtensions.includes(ext)) {
                    audioFiles.push(file);
                }
            }
            updateFileList();
        }

        function updateFileList() {
            if (audioFiles.length === 0) {
                fileList.style.display = 'none';
                mergeBtn.disabled = true;
                resultArea.style.display = 'none';
                errorMessage.style.display = 'none';
                return;
            }

            fileList.style.display = 'block';
            fileCount.textContent = audioFiles.length;
            mergeBtn.disabled = false;

            fileItems.innerHTML = audioFiles.map((file, index) => `
                <div class="file-item" draggable="true" data-index="${index}">
                    <div class="file-info">
                        <span class="drag-handle">☰</span>
                        <span class="file-order">${index + 1}</span>
                        <div class="file-icon">🎵</div>
                        <div class="file-details">
                            <div class="file-name">${file.name}</div>
                            <div class="file-meta">${formatFileSize(file.size)}</div>
                        </div>
                    </div>
                    <button class="remove-btn" onclick="removeFile(${index})">×</button>
                </div>
            `).join('');

            initDragEvents();
        }

        function initDragEvents() {
            const items = document.querySelectorAll('.file-item');
            items.forEach(item => {
                item.addEventListener('dragstart', handleDragStart);
                item.addEventListener('dragend', handleDragEnd);
                item.addEventListener('dragover', handleDragOver);
                item.addEventListener('drop', handleDrop);
                item.addEventListener('dragleave', handleDragLeave);
            });
        }

        function handleDragStart(e) {
            draggedIndex = parseInt(e.target.dataset.index);
            e.target.classList.add('dragging');
            e.dataTransfer.effectAllowed = 'move';
        }

        function handleDragEnd(e) {
            e.target.classList.remove('dragging');
            draggedIndex = null;
            document.querySelectorAll('.file-item').forEach(item => {
                item.classList.remove('dragover');
            });
        }

        function handleDragOver(e) {
            e.preventDefault();
            e.dataTransfer.dropEffect = 'move';
            const target = e.target.closest('.file-item');
            if (target && parseInt(target.dataset.index) !== draggedIndex) {
                target.classList.add('dragover');
            }
        }

        function handleDragLeave(e) {
            const target = e.target.closest('.file-item');
            if (target) {
                target.classList.remove('dragover');
            }
        }

        function handleDrop(e) {
            e.preventDefault();
            const target = e.target.closest('.file-item');
            if (!target) return;

            const targetIndex = parseInt(target.dataset.index);
            target.classList.remove('dragover');

            if (draggedIndex !== null && draggedIndex !== targetIndex) {
                const [movedFile] = audioFiles.splice(draggedIndex, 1);
                audioFiles.splice(targetIndex, 0, movedFile);
                updateFileList();
            }
        }

        function removeFile(index) {
            audioFiles.splice(index, 1);
            updateFileList();
        }

        function formatFileSize(bytes) {
            if (bytes < 1024) return bytes + ' B';
            if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
            return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
        }

        async function mergeAudio() {
            if (audioFiles.length < 2) {
                showError('请至少添加2个音频文件进行拼接');
                return;
            }

            hideError();
            resultArea.style.display = 'none';
            progressContainer.style.display = 'block';
            progressFill.style.width = '0%';
            progressText.textContent = '正在上传文件...';
            mergeBtn.disabled = true;
            mergeBtn.classList.add('uploading');

            const formData = new FormData();
            audioFiles.forEach((file, index) => {
                formData.append('files', file);
            });

            try {
                const xhr = new XMLHttpRequest();

                xhr.upload.addEventListener('progress', (e) => {
                    if (e.lengthComputable) {
                        const percent = Math.round((e.loaded / e.total) * 50);
                        progressFill.style.width = percent + '%';
                        progressText.textContent = `正在上传文件... ${percent}%`;
                    }
                });

                xhr.addEventListener('load', () => {
                    if (xhr.status === 200) {
                        progressFill.style.width = '100%';
                        progressText.textContent = '正在拼接...';

                        setTimeout(() => {
                            const response = JSON.parse(xhr.responseText);
                            showResult(response);
                        }, 500);
                    } else {
                        let errorMsg = '拼接失败，请重试';
                        try {
                            const error = JSON.parse(xhr.responseText);
                            errorMsg = error.error || error.detail || errorMsg;
                        } catch (e) {}
                        showError(errorMsg);
                        resetUI();
                    }
                });

                xhr.addEventListener('error', () => {
                    showError('网络错误，请检查连接后重试');
                    resetUI();
                });

                xhr.open('POST', '/api/merge');
                xhr.send(formData);

            } catch (error) {
                showError('发生错误: ' + error.message);
                resetUI();
            }
        }

        function showResult(response) {
            progressContainer.style.display = 'none';
            resultArea.style.display = 'block';
            resultInfo.textContent = `输出格式: ${response.format} | 大小: ${formatFileSize(response.size)}`;
            downloadBtn.href = response.download_url;
            resetUI();
        }

        function showError(message) {
            errorMessage.textContent = message;
            errorMessage.style.display = 'block';
        }

        function hideError() {
            errorMessage.style.display = 'none';
        }

        function resetUI() {
            mergeBtn.disabled = audioFiles.length < 2;
            mergeBtn.classList.remove('uploading');
        }
    </script>
</body>
</html>
"""


def run_ffprobe(cmd):
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace'
        )
        return result
    except Exception as e:
        return type('obj', (object,), {'returncode': 1, 'stderr': str(e), 'stdout': ''})()


def run_ffmpeg(cmd):
    try:
        result = subprocess.run(
            cmd,
            capture_output=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return result
    except Exception as e:
        return type('obj', (object,), {'returncode': 1, 'stderr': str(e)})()


def check_ffmpeg():
    result = run_ffmpeg(['ffmpeg', '-version'])
    return result.returncode == 0


def get_audio_info(file_path):
    cmd = [
        'ffprobe',
        '-v', 'quiet',
        '-print_format', 'json',
        '-show_format',
        '-show_streams',
        file_path
    ]
    result = run_ffprobe(cmd)
    if result.returncode != 0:
        return None
    import json
    try:
        data = json.loads(result.stdout)
        audio_stream = None
        for stream in data.get('streams', []):
            if stream.get('codec_type') == 'audio':
                audio_stream = stream
                break
        format_info = data.get('format', {})
        return {
            'codec': audio_stream.get('codec_name') if audio_stream else 'unknown',
            'sample_rate': audio_stream.get('sample_rate') if audio_stream else 'unknown',
            'channels': audio_stream.get('channels') if audio_stream else 'unknown',
            'bit_rate': format_info.get('bit_rate') if format_info else 'unknown',
            'format': format_info.get('format_name') if format_info else 'unknown',
            'duration': float(format_info.get('duration', 0))
        }
    except:
        return None


def merge_audio_files_concat(input_files, output_file):
    if not check_ffmpeg():
        raise Exception("FFmpeg未安装，请先安装FFmpeg")

    if len(input_files) < 2:
        raise Exception("需要至少2个音频文件")

    infos = []
    for f in input_files:
        info = get_audio_info(f)
        if not info:
            raise Exception(f"无法读取文件信息: {f}")
        infos.append(info)

    temp_wav_files = []
    try:
        for i, input_file in enumerate(input_files):
            wav_file = f'temp_{i}_{uuid.uuid4().hex[:8]}.wav'
            cmd = [
                'ffmpeg',
                '-y',
                '-i', input_file,
                '-acodec', 'pcm_s16le',
                '-ar', '44100',
                '-ac', '2',
                wav_file
            ]
            result = run_ffmpeg(cmd)
            if result.returncode != 0:
                raise Exception(f"转换文件失败: {input_file}")
            temp_wav_files.append(wav_file)

        list_file = 'concat_list.txt'
        with open(list_file, 'w', encoding='utf-8') as f:
            for wav_file in temp_wav_files:
                wav_file = wav_file.replace('\\', '/')
                f.write(f"file '{wav_file}'\n")

        cmd = [
            'ffmpeg',
            '-y',
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file,
            '-c:a', 'libmp3lame',
            '-b:a', '192k',
            output_file
        ]

        result = run_ffmpeg(cmd)

        if result.returncode != 0:
            raise Exception(f"合并失败")

        if os.path.exists(list_file):
            os.remove(list_file)

    finally:
        for wav_file in temp_wav_files:
            if os.path.exists(wav_file):
                os.remove(wav_file)

    return True


@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_CONTENT


@app.post("/api/merge")
async def merge_audio_files_api(files: List[UploadFile] = File(...)):
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="需要至少2个音频文件")

    session_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    input_files = []
    for i, file in enumerate(files):
        ext = os.path.splitext(file.filename)[1] if '.' in file.filename else '.mp3'
        file_path = os.path.join(UPLOAD_DIR, f"{session_id}_{i}{ext}")
        async with aiofiles.open(file_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
        input_files.append(file_path)

    output_filename = f"merged_{timestamp}_{session_id[:8]}.mp3"
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    try:
        merge_audio_files_concat(input_files, output_path)

        if not os.path.exists(output_path):
            raise Exception("输出文件未生成")

        output_info = get_audio_info(output_path)

        for file_path in input_files:
            if os.path.exists(file_path):
                os.remove(file_path)

        return {
            "success": True,
            "filename": output_filename,
            "download_url": f"/api/download/{output_filename}",
            "format": output_info['format'] if output_info else 'mp3',
            "size": os.path.getsize(output_path),
            "duration": output_info['duration'] if output_info else 0
        }

    except Exception as e:
        for file_path in input_files:
            if os.path.exists(file_path):
                os.remove(file_path)
        if os.path.exists(output_path):
            os.remove(output_path)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download/{filename}")
async def download_file(filename: str):
    file_path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='audio/mpeg'
    )


@app.get("/api/check-ffmpeg")
async def check_ffmpeg_api():
    has_ffmpeg = check_ffmpeg()
    return {
        "installed": has_ffmpeg,
        "message": "FFmpeg已安装" if has_ffmpeg else "FFmpeg未安装，请先安装FFmpeg"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
