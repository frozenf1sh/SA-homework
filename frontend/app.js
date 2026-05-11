// Frontend JavaScript for Software Architecture Analysis System

const API_BASE_URL = 'http://localhost:8000/api';

document.addEventListener('DOMContentLoaded', () => {
    const analyzeBtn = document.getElementById('analyzeBtn');
    const requirementInput = document.getElementById('requirementInput');
    const resultContainer = document.getElementById('resultContainer');
    const architectureContainer = document.getElementById('architectureContainer');

    analyzeBtn.addEventListener('click', async () => {
        const requirement = requirementInput.value.trim();

        if (!requirement) {
            alert('请输入软件需求描述');
            return;
        }

        analyzeBtn.disabled = true;
        analyzeBtn.textContent = '分析中...';
        resultContainer.innerHTML = '<p class="placeholder">正在分析需求...</p>';
        architectureContainer.innerHTML = '<p class="placeholder">正在匹配架构...</p>';

        try {
            const response = await fetch(`${API_BASE_URL}/analyze`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ requirement })
            });

            const data = await response.json();

            // Display analysis results
            if (data.analysis) {
                const a = data.analysis;
                resultContainer.innerHTML = `
                    <div class="result-item">
                        <h3>需求分析</h3>
                        <p><strong>原始需求:</strong> ${a.original || '-'}</p>
                        <p><strong>关键词:</strong> ${(a.keywords || []).join(', ') || '无'}</p>
                        <p><strong>系统规模:</strong> ${a.scale === 'small' ? '小型' : a.scale === 'medium' ? '中型' : '大型'}</p>
                        <p><strong>复杂度:</strong> ${a.complexity === 'low' ? '低' : a.complexity === 'medium' ? '中' : '高'}</p>
                        <p><strong>实时性:</strong> ${a.real_time ? '需要实时处理' : '不需要实时处理'}</p>
                        <p><strong>类型:</strong> ${a.type || '-'}</p>
                    </div>
                `;
            } else {
                resultContainer.innerHTML = '<p class="placeholder">分析完成</p>';
            }

            // Display architecture matches
            if (data.architectures && data.architectures.length > 0) {
                architectureContainer.innerHTML = data.architectures.map(arch => `
                    <div class="architecture-item">
                        <h4>${arch.name}</h4>
                        <p><strong>匹配度:</strong> ${arch.score}%</p>
                        <p><strong>特征:</strong> ${(arch.characteristics || []).join(', ')}</p>
                        <p>${arch.description}</p>
                    </div>
                `).join('');
            } else {
                architectureContainer.innerHTML = '<p class="placeholder">未找到匹配的架构</p>';
            }

        } catch (error) {
            console.error('Error:', error);
            resultContainer.innerHTML = '<p class="placeholder">请求失败，请检查后端服务</p>';
            architectureContainer.innerHTML = '<p class="placeholder">请求失败，请检查后端服务</p>';
        } finally {
            analyzeBtn.disabled = false;
            analyzeBtn.textContent = '开始分析';
        }
    });
});
