(function() {
    'use strict';

    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    const removeFile = document.getElementById('removeFile');
    const convertBtn = document.getElementById('convertBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const errorMessage = document.getElementById('errorMessage');

    let selectedFile = null;

    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    removeFile.addEventListener('click', (e) => {
        e.stopPropagation();
        clearFile();
    });

    function handleFileSelect(file) {
        if (!file.name.toLowerCase().endsWith('.tex')) {
            showError('只支持 .tex 文件');
            return;
        }

        if (file.size > 10 * 1024 * 1024) {
            showError('文件大小不能超过 10MB');
            return;
        }

        selectedFile = file;
        fileName.textContent = file.name;
        uploadArea.style.display = 'none';
        fileInfo.style.display = 'flex';
        convertBtn.disabled = false;
        hideError();
    }

    function clearFile() {
        selectedFile = null;
        fileInput.value = '';
        uploadArea.style.display = 'block';
        fileInfo.style.display = 'none';
        convertBtn.disabled = true;
        hideError();
    }

    convertBtn.addEventListener('click', async () => {
        if (!selectedFile) return;

        convertBtn.disabled = true;
        progressContainer.style.display = 'block';
        hideError();

        const formData = new FormData();
        formData.append('file', selectedFile);

        const texRuns = document.getElementById('texRuns').value;
        const outputName = document.getElementById('outputName').value;

        const options = {
            runs: parseInt(texRuns),
            timeout: 120,
        };

        if (outputName.trim()) {
            options.output_name = outputName.trim();
        }

        formData.append('options', JSON.stringify(options));

        try {
            const response = await fetch('/api/v1/convert', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                progressFill.style.width = '100%';
                progressText.textContent = '转换完成！';
                
                setTimeout(() => {
                    window.location.href = `/result?job_id=${data.job_id}&success=true`;
                }, 500);
            } else {
                showError(data.message || '转换失败');
                convertBtn.disabled = false;
                progressContainer.style.display = 'none';
            }
        } catch (error) {
            showError('网络错误: ' + error.message);
            convertBtn.disabled = false;
            progressContainer.style.display = 'none';
        }
    });

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.style.display = 'block';
    }

    function hideError() {
        errorMessage.style.display = 'none';
    }
})();
