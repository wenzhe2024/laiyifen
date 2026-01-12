// API基础URL
const API_BASE = 'http://localhost:8000';

// 使用Mock模式（Demo）
// 设置为false以启用真实的文件解析和AI生成（需要5-10分钟）
// 设置为true以使用Mock数据（立即返回）
const USE_MOCK = true;

// API调用封装
async function callAPI(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || '请求失败');
        }
        
        return data;
    } catch (error) {
        console.error('API调用失败:', error);
        throw error;
    }
}

// 场景1：新品提案报告
async function generateReport(files) {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));
    
    const result = await callAPI(
        `/api/scenario1/generate-report?use_mock=${USE_MOCK}`,
        {
            method: 'POST',
            body: formData
        }
    );
    
    if (result.data.task_id) {
        // 轮询查询任务状态
        return await pollTaskStatus(result.data.task_id);
    }
}

async function pollTaskStatus(taskId) {
    while (true) {
        const result = await callAPI(`/api/scenario1/task-status/${taskId}`);
        
        if (result.status === 'completed') {
            return result.result;
        } else if (result.status === 'failed') {
            throw new Error('任务失败');
        }
        
        // 等待1秒后继续查询
        await new Promise(resolve => setTimeout(resolve, 1000));
    }
}

// 场景2：商品卖点生成
async function generateSellingPoints(files) {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));
    
    const result = await callAPI(
        `/api/scenario2/generate-selling-points?use_mock=${USE_MOCK}`,
        {
            method: 'POST',
            body: formData
        }
    );
    
    return result.data;
}

// 页面导航（保留原有功能）
document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', function(e) {
        e.preventDefault();
        
        document.querySelectorAll('.nav-item').forEach(nav => nav.classList.remove('active'));
        this.classList.add('active');
        
        const pageId = this.dataset.page;
        document.querySelectorAll('.content-page').forEach(page => page.classList.remove('active'));
        document.getElementById(pageId).classList.add('active');
    });
});

// 通用文件上传处理
function setupFileUpload(uploadAreaId, fileInputId, fileListId, buttonId) {
    const uploadArea = document.getElementById(uploadAreaId);
    const fileInput = document.getElementById(fileInputId);
    const fileList = document.getElementById(fileListId);
    const button = document.getElementById(buttonId);
    
    if (!uploadArea || !fileInput) return;
    
    let files = [];
    
    uploadArea.addEventListener('click', () => fileInput.click());
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--primary-color)';
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = 'var(--border-color)';
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--border-color)';
        handleFiles(e.dataTransfer.files);
    });
    
    fileInput.addEventListener('change', (e) => {
        handleFiles(e.target.files);
    });
    
    function handleFiles(newFiles) {
        files = [...files, ...Array.from(newFiles)];
        displayFiles();
        if (button) {
            button.disabled = files.length === 0;
        }
    }
    
    function displayFiles() {
        if (!fileList) return;
        
        fileList.innerHTML = '';
        files.forEach((file, index) => {
            const fileItem = document.createElement('div');
            
            if (file.type.startsWith('image/')) {
                fileItem.className = 'image-preview';
                const img = document.createElement('img');
                img.src = URL.createObjectURL(file);
                fileItem.appendChild(img);
                
                const removeBtn = document.createElement('span');
                removeBtn.className = 'file-remove';
                removeBtn.innerHTML = '<i class="fas fa-times"></i>';
                removeBtn.onclick = () => removeFile(index);
                fileItem.appendChild(removeBtn);
            } else {
                fileItem.className = 'file-item';
                fileItem.innerHTML = `
                    <i class="fas fa-file"></i>
                    <span>${file.name}</span>
                    <span class="file-remove" onclick="window.removeFileGlobal(${index})">
                        <i class="fas fa-times"></i>
                    </span>
                `;
            }
            
            fileList.appendChild(fileItem);
        });
    }
    
    function removeFile(index) {
        files.splice(index, 1);
        displayFiles();
        if (button) {
            button.disabled = files.length === 0;
        }
    }
    
    window.removeFileGlobal = removeFile;
    
    return { getFiles: () => files };
}

// 场景1：新品提案报告
const scenario1Upload = setupFileUpload('upload1', 'file-upload1', 'file-list1', 'generate-report');

document.getElementById('generate-report')?.addEventListener('click', async function() {
    const files = scenario1Upload.getFiles();
    const reportForm = document.getElementById('report-form');
    const loadingState = document.getElementById('loading-state');
    const reportContent = document.getElementById('report-content');
    const progressContainer = document.getElementById('upload-progress-container');
    const progressFill = document.getElementById('upload-progress-fill');
    const progressPercentage = document.getElementById('upload-progress-percentage');
    const progressSize = document.getElementById('upload-progress-size');
    const progressSpeed = document.getElementById('upload-progress-speed');
    
    if (files.length === 0) {
        alert('请先上传文件！');
        return;
    }
    
    reportForm.style.display = 'block';
    loadingState.style.display = 'none';
    reportContent.style.display = 'none';
    progressContainer.style.display = 'block';
    progressContainer.classList.remove('success');
    
    try {
        // 步骤1: 上传文件到服务器（带进度）
        console.log('上传文件到服务器...');
        const formData = new FormData();
        files.forEach(file => formData.append('files', file));
        
        // 计算总文件大小
        let startTime = Date.now();
        
        // 使用 XMLHttpRequest 来追踪上传进度
        const uploadResult = await new Promise((resolve, reject) => {
            const xhr = new XMLHttpRequest();
            
            // 上传进度事件
            xhr.upload.addEventListener('progress', (e) => {
                if (e.lengthComputable) {
                    const percentage = Math.round((e.loaded / e.total) * 100);
                    const elapsedTime = (Date.now() - startTime) / 1000;
                    const speed = (e.loaded / 1024) / elapsedTime; // KB/s
                    
                    // 更新进度条
                    progressFill.style.width = `${percentage}%`;
                    progressPercentage.textContent = `${percentage}%`;
                    
                    // 更新文件大小信息
                    const loadedMB = (e.loaded / (1024 * 1024)).toFixed(2);
                    const totalMB = (e.total / (1024 * 1024)).toFixed(2);
                    progressSize.textContent = `${loadedMB} MB / ${totalMB} MB`;
                    
                    // 更新上传速度
                    if (speed > 1024) {
                        progressSpeed.textContent = `${(speed / 1024).toFixed(2)} MB/s`;
                    } else {
                        progressSpeed.textContent = `${speed.toFixed(2)} KB/s`;
                    }
                    
                    console.log(`上传进度: ${percentage}%`);
                }
            });
            
            // 上传完成
            xhr.addEventListener('load', () => {
                if (xhr.status === 200) {
                    try {
                        const response = JSON.parse(xhr.responseText);
                        // 显示上传成功状态
                        progressContainer.classList.add('success');
                        progressFill.style.width = '100%';
                        progressPercentage.textContent = '100%';
                        document.querySelector('.upload-progress-text').textContent = '✓ 文件上传成功';
                        
                        setTimeout(() => resolve(response), 500);
                    } catch (error) {
                        reject(new Error('解析响应失败'));
                    }
                } else {
                    reject(new Error(`上传失败: ${xhr.status} ${xhr.statusText}`));
                }
            });
            
            // 错误处理
            xhr.addEventListener('error', () => {
                reject(new Error('网络错误，上传失败'));
            });
            
            xhr.addEventListener('timeout', () => {
                reject(new Error('上传超时'));
            });
            
            // 发送请求
            xhr.open('POST', `${API_BASE}/api/scenario1/v2/upload`);
            xhr.timeout = 60000;
            xhr.send(formData);
        });
        
        console.log('上传成功:', uploadResult);
        
        if (!uploadResult.success || !uploadResult.data || !uploadResult.data.files) {
            throw new Error('上传响应格式错误');
        }
        
        const fileIds = uploadResult.data.files.map(f => f.file_id);
        console.log('获取到文件ID:', fileIds);
        
        // 隐藏进度条，显示分析加载状态
        progressContainer.style.display = 'none';
        loadingState.style.display = 'block';
        
        // 步骤2: 分析产品
        console.log('开始分析产品...');
        const analyzeResult = await callAPI('/api/scenario1/v2/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                file_ids: fileIds,
                use_mock: false
            })
        });
        
        console.log('分析完成:', analyzeResult);
        
        if (!analyzeResult.success || !analyzeResult.data) {
            throw new Error('分析结果异常');
        }
        
        const result = analyzeResult.data;
        
        loadingState.style.display = 'none';
        reportContent.style.display = 'block';
        
        // 填充项目信息表格
        const tbody = document.getElementById('project-info-tbody');
        tbody.innerHTML = '';
        
        if (result.产品列表 && result.产品列表.length > 0) {
            result.产品列表.forEach(product => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${product.产品名称 || '-'}</td>
                    <td>${product.产品名称 || '-'}</td>
                    <td>${product.产品编号 || '-'}</td>
                    <td>${product.一品多商类型 || '-'}</td>
                    <td>${product.品类 || '-'}</td>
                    <td>${product.原SAP分类 || '-'}</td>
                    <td>${product.SPU类型 || '-'}</td>
                `;
                tbody.appendChild(row);
            });
        }
        
        // 填充五看信息（从分析结果中获取）
        const analysis = result.分析结果 || {};
        document.getElementById('industry-analysis').value = analysis['看行业'] || '';
        document.getElementById('customer-analysis').value = analysis['看客户'] || '';
        document.getElementById('competition-analysis').value = analysis['看竞争'] || '';
        document.getElementById('self-analysis').value = analysis['看自己'] || analysis['定位'] || '';
        document.getElementById('opportunity-analysis').value = analysis['看机会'] || '';
        
        // 填充STP信息
        document.getElementById('market-segmentation').value = analysis['市场细分'] || '';
        document.getElementById('target-market').value = analysis['目标市场'] || '';
        document.getElementById('positioning').value = analysis['定位'] || '';
        document.getElementById('application-scenario').value = analysis['应用场景'] || '';
        document.getElementById('target-users').value = analysis['目标用户'] || '';
        
        // 填充4P信息（如果有）
        document.getElementById('product-4p').value = analysis['产品'] || '';
        document.getElementById('price-4p').value = analysis['价格'] || '';
        document.getElementById('place-4p').value = analysis['渠道'] || '';
        
    } catch (error) {
        console.error('错误:', error);
        alert('生成报告失败: ' + error.message);
        progressContainer.style.display = 'none';
        loadingState.style.display = 'none';
        reportForm.style.display = 'none';
    }
});

// 场景2：商品卖点生成
const scenario2Upload = setupFileUpload('upload2', 'file-upload2', 'file-list2', 'generate-selling-points');

document.getElementById('generate-selling-points')?.addEventListener('click', async function() {
    const files = scenario2Upload.getFiles();
    const resultSection = document.getElementById('selling-points-result');
    
    resultSection.style.display = 'block';
    document.getElementById('selling-points-copy').innerHTML = '<div class="loading-state"><div class="spinner"></div><p>生成中...</p></div>';
    
    try {
        const result = await generateSellingPoints(files);
        
        // 格式化内容
        const formattedContent = result.content.replace(/\\n/g, '<br>');
        document.getElementById('selling-points-copy').innerHTML = formattedContent;
        
    } catch (error) {
        alert('生成卖点失败: ' + error.message);
        resultSection.style.display = 'none';
    }
});

// 其他场景保持原有Mock逻辑
// 场景3-8的代码保持不变...

// 初始化提示
console.log('系统已连接到后端API:', API_BASE);
console.log('Mock模式:', USE_MOCK ? '开启' : '关闭');

