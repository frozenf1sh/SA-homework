const { createApp, ref, watch, nextTick, onMounted } = Vue;

// 通过 Nginx 访问时用相对路径；直接 file:// 打开或开发时用绝对路径
const API_BASE = window.location.protocol === 'file:'
    ? 'http://localhost:8000/api'
    : '/api';

createApp({
    setup() {
        // ── State ──
        const currentTab = ref('analyze');
        const tabs = [
            { id: 'analyze', label: '需求分析' },
            { id: 'visual', label: '可视化' },
            { id: 'knowledge', label: '知识图谱' },
        ];

        const requirement = ref('');
        const loading = ref(false);
        const result = ref(null);
        const systemStatus = ref(null);
        const kgLoading = ref(false);

        // Chart refs
        const barChart = ref(null);
        const radarChart = ref(null);
        const heatmapChart = ref(null);
        const graphChart = ref(null);
        const kgChart = ref(null);

        const examples = [
            { label: '即时通讯', text: '开发一个跨平台的即时通讯系统，要求支持万人同时在线，需要保证消息的实时性和可靠性，后期可能需要快速扩展视频通话功能' },
            { label: '电商平台', text: '构建一个大型电商平台，需要支持百万级商品管理、高并发下单、分布式库存扣减，要求系统高可用、可水平扩展' },
            { label: '个人博客', text: '开发一个简单的个人博客网站，支持文章发布和评论功能，访问量不大' },
            { label: '物联网', text: '搭建物联网数据采集平台，需要实时接收数万设备的传感器数据，进行流式分析并可视化展示' },
        ];

        // ── 颜色 ──
        const COLORS = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b', '#fa709a', '#fee140', '#30cfd0', '#a18cd1', '#fbc2eb'];

        // ── 获取系统状态 ──
        async function fetchStatus() {
            try {
                const resp = await fetch(`${API_BASE}/status`);
                systemStatus.value = await resp.json();
            } catch (e) { console.warn('Status fetch failed', e); }
        }

        // ── 分析 ──
        async function analyze() {
            if (!requirement.value.trim()) return alert('请输入需求描述');
            loading.value = true;
            result.value = null;
            try {
                const resp = await fetch(`${API_BASE}/analyze`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ requirement: requirement.value }),
                });
                result.value = await resp.json();
            } catch (e) {
                alert('请求失败，请检查后端服务是否启动');
                console.error(e);
            } finally {
                loading.value = false;
            }
        }

        // ── ECharts 渲染 ──

        function renderBarChart() {
            if (!barChart.value || !result.value) return;
            const archs = result.value.architectures || [];
            const chart = echarts.init(barChart.value);
            chart.setOption({
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'category', data: archs.map(a => a.name), axisLabel: { rotate: 20, fontSize: 12 } },
                yAxis: { type: 'value', max: 100, name: '匹配度 %' },
                series: [{
                    type: 'bar', data: archs.map((a, i) => ({ value: a.score, itemStyle: { color: COLORS[i % COLORS.length] } })),
                    barWidth: '50%', label: { show: true, position: 'top', formatter: '{c}%' },
                }],
                grid: { top: 40, bottom: 60, left: 60, right: 20 },
            });
            window.addEventListener('resize', () => chart.resize());
        }

        function renderRadarChart() {
            if (!radarChart.value || !result.value?.comparison) return;
            const comp = result.value.comparison;
            const dims = comp.dimensions || [];
            const chart = echarts.init(radarChart.value);
            const indicator = dims.map(d => ({ name: d, max: 5 }));
            const series = comp.architectures.map((a, i) => ({
                value: dims.map(d => a.scores[d] || 0),
                name: a.name,
                areaStyle: { opacity: 0.15 },
                lineStyle: { width: 2 },
                itemStyle: { color: COLORS[i % COLORS.length] },
            }));
            chart.setOption({
                tooltip: {},
                legend: { bottom: 0, data: comp.architectures.map(a => a.name), textStyle: { fontSize: 11 } },
                radar: { indicator, radius: '60%' },
                series: [{ type: 'radar', data: series }],
            });
            window.addEventListener('resize', () => chart.resize());
        }

        function renderHeatmap() {
            if (!heatmapChart.value || !result.value?.comparison) return;
            const comp = result.value.comparison;
            const dims = comp.dimensions || [];
            const archNames = comp.architectures.map(a => a.name);
            const data = [];
            comp.architectures.forEach((a, yi) => {
                dims.forEach((d, xi) => {
                    data.push([xi, yi, a.scores[d] || 0]);
                });
            });
            const chart = echarts.init(heatmapChart.value);
            chart.setOption({
                tooltip: { formatter: p => `${archNames[p.value[1]]} — ${dims[p.value[0]]}: ${p.value[2]}` },
                xAxis: { type: 'category', data: dims, splitArea: { show: true }, axisLabel: { fontSize: 11 } },
                yAxis: { type: 'category', data: archNames, splitArea: { show: true }, axisLabel: { fontSize: 11 } },
                visualMap: { min: 1, max: 5, calculable: true, orient: 'horizontal', left: 'center', bottom: 0, inRange: { color: ['#fee0d2', '#fc9272', '#de2d26'] } },
                series: [{ type: 'heatmap', data, label: { show: true, fontSize: 13, fontWeight: 'bold' }, emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,.3)' } } }],
                grid: { top: 10, bottom: 60, left: 120, right: 20 },
            });
            window.addEventListener('resize', () => chart.resize());
        }

        function renderGraph() {
            if (!graphChart.value || !result.value) return;
            const archs = result.value.architectures || [];
            if (!archs.length) return;

            // 构建拓扑：中心=推荐架构，周围=其他候选+特征节点
            const best = result.value.evaluation?.best_architecture || archs[0]?.name || '';
            const nodes = [];
            const links = [];
            const categories = [
                { name: '推荐架构' }, { name: '候选架构' }, { name: '特征' }, { name: '关键词' },
            ];

            archs.forEach((a, i) => {
                const isBest = a.name === best;
                nodes.push({
                    id: a.id, name: a.name, symbolSize: isBest ? 60 : 40,
                    category: isBest ? 0 : 1,
                    itemStyle: { color: isBest ? '#ff9800' : COLORS[i % COLORS.length] },
                    label: { show: true, fontSize: isBest ? 14 : 12, fontWeight: isBest ? 'bold' : 'normal' },
                });
                // 特征子节点
                (a.characteristics || []).forEach(c => {
                    const cid = 'char_' + c;
                    if (!nodes.find(n => n.id === cid)) {
                        nodes.push({ id: cid, name: c, symbolSize: 18, category: 2, itemStyle: { color: '#43e97b' } });
                    }
                    links.push({ source: a.id, target: cid, lineStyle: { color: '#ccc' } });
                });
                // 关键词子节点
                (a.keywords || []).slice(0, 3).forEach(k => {
                    const kid = 'kw_' + k;
                    if (!nodes.find(n => n.id === kid)) {
                        nodes.push({ id: kid, name: k, symbolSize: 14, category: 3, itemStyle: { color: '#4facfe' } });
                    }
                    links.push({ source: a.id, target: kid, lineStyle: { color: '#e0e0e0', type: 'dashed' } });
                });
            });

            // 架构间连线
            for (let i = 0; i < archs.length; i++) {
                for (let j = i + 1; j < archs.length; j++) {
                    links.push({ source: archs[i].id, target: archs[j].id, lineStyle: { color: '#ddd', width: 1 } });
                }
            }

            const chart = echarts.init(graphChart.value);
            chart.setOption({
                tooltip: {},
                legend: { data: categories.map(c => c.name), bottom: 0 },
                series: [{
                    type: 'graph', layout: 'force', data: nodes, links, categories,
                    roam: true, draggable: true,
                    label: { show: true, position: 'bottom', fontSize: 10 },
                    force: { repulsion: 300, edgeLength: [80, 200], gravity: 0.1 },
                    emphasis: { focus: 'adjacency', lineStyle: { width: 3 } },
                }],
            });
            window.addEventListener('resize', () => chart.resize());
        }

        // ── 知识图谱全景 ──
        async function loadKnowledgeGraph() {
            kgLoading.value = true;
            try {
                const resp = await fetch(`${API_BASE}/knowledge-graph`);
                const data = await resp.json();
                renderKnowledgeGraph(data);
            } catch (e) {
                alert('知识图谱加载失败');
                console.error(e);
            } finally {
                kgLoading.value = false;
            }
        }

        function renderKnowledgeGraph(data) {
            if (!kgChart.value) return;
            const labelMap = { Architecture: 0, Characteristic: 1, Keyword: 2, Scenario: 3, Metric: 4 };
            const categories = [
                { name: '架构', itemStyle: { color: '#667eea' } },
                { name: '特征', itemStyle: { color: '#43e97b' } },
                { name: '关键词', itemStyle: { color: '#4facfe' } },
                { name: '场景', itemStyle: { color: '#fa709a' } },
                { name: '指标', itemStyle: { color: '#fee140' } },
            ];
            const idMap = {};
            const nodes = data.nodes.map((n, i) => {
                const lbl = (n.labels || [])[0] || 'Unknown';
                const name = n.props?.name || n.props?.id || `node_${i}`;
                idMap[n.neo4j_id] = i;
                const isArch = lbl === 'Architecture';
                return {
                    id: i, name, category: labelMap[lbl] ?? 0,
                    symbolSize: isArch ? 40 : 16,
                    label: { show: isArch, fontSize: isArch ? 12 : 9 },
                };
            });
            const links = data.relationships.map(r => ({
                source: idMap[r.source], target: idMap[r.target],
                lineStyle: { color: '#ddd' },
            })).filter(l => l.source !== undefined && l.target !== undefined);

            const chart = echarts.init(kgChart.value);
            chart.setOption({
                tooltip: { formatter: p => p.data?.name || '' },
                legend: { data: categories.map(c => c.name), bottom: 0 },
                series: [{
                    type: 'graph', layout: 'force', data: nodes, links, categories,
                    roam: true, draggable: true,
                    label: { position: 'bottom', fontSize: 10 },
                    force: { repulsion: 200, edgeLength: [40, 160], gravity: 0.08 },
                    emphasis: { focus: 'adjacency', lineStyle: { width: 3 } },
                }],
            });
            window.addEventListener('resize', () => chart.resize());
        }

        // ── 切换到可视化 tab 时自动渲染 ──
        watch(currentTab, (val) => {
            if (val === 'visual' && result.value) {
                nextTick(() => { renderBarChart(); renderRadarChart(); renderHeatmap(); renderGraph(); });
            }
        });

        // result 变化时，如果在 visual tab，重新渲染
        watch(result, () => {
            if (currentTab.value === 'visual') {
                nextTick(() => { renderBarChart(); renderRadarChart(); renderHeatmap(); renderGraph(); });
            }
        });

        onMounted(() => { fetchStatus(); });

        return {
            currentTab, tabs, requirement, loading, result, systemStatus,
            examples, analyze,
            barChart, radarChart, heatmapChart, graphChart, kgChart,
            kgLoading, loadKnowledgeGraph,
        };
    }
}).mount('#app');
