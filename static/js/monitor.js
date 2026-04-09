// 初始化 ECharts 实例
const chartDom = document.getElementById('monitor-container');
const myChart = echarts.init(chartDom, 'dark'); // 使用自带的深色主题

// 当前时间范围（分钟）
let currentTimeRange = 1;

let option;

// 图表初始配置
option = {
    backgroundColor: 'transparent',
    tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'cross' }
    },
    legend: {
        data: ['上行流量 (TX)', '下行流量 (RX)'],
        bottom: '30'
    },
    grid: {
        left: '3%',
        right: '4%',
        bottom: '15%',
        containLabel: true
    },
    xAxis: {
        type: 'category',
        boundaryGap: false,
        data: [] // 动态填充时间轴
    },
    yAxis: {
        type: 'value',
        name: 'Mbps',
        splitLine: { lineStyle: { color: '#333' } }
    },
    series: [
        {
            name: '上行流量 (TX)',
            type: 'line',
            smooth: true,
            symbol: 'none',
            areaStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: 'rgba(0, 212, 255, 0.5)' },
                    { offset: 1, color: 'rgba(0, 212, 255, 0)' }
                ])
            },
            lineStyle: { color: '#00d4ff', width: 3 },
            data: []
        },
        {
            name: '下行流量 (RX)',
            type: 'line',
            smooth: true,
            symbol: 'none',
            areaStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: 'rgba(118, 255, 3, 0.5)' },
                    { offset: 1, color: 'rgba(118, 255, 3, 0)' }
                ])
            },
            lineStyle: { color: '#76ff03', width: 3 },
            data: []
        }
    ]
};

// 首次渲染
myChart.setOption(option);

// 获取设备信息
async function fetchDeviceInfo() {
    try {
        const response = await fetch('/api/device-info');
        const data = await response.json();
        document.getElementById('device-model').innerText = data.model || '-';
        document.getElementById('interface-ip').innerText = data.interface_ip || '-';
        document.getElementById('public-ip').innerText = data.public_ip || '-';
    } catch (error) {
        console.error('获取设备信息失败:', error);
    }
}

// 定时获取数据的函数
async function fetchData() {
    try {
        const response = await fetch(`/api/traffic?minutes=${currentTimeRange}`);
        const data = await response.json();

        // 提取时间、TX 和 RX 数据
        const times = data.map(item => item.time);
        const txData = data.map(item => item.tx);
        const rxData = data.map(item => item.rx);

        // 更新图表
        myChart.setOption({
            xAxis: { data: times },
            series: [
                { data: txData },
                { data: rxData }
            ]
        });
        document.getElementById('status').innerText = '连接正常';
        document.querySelector('.status-dot').style.backgroundColor = '#00ff00';
    } catch (error) {
        console.error('获取数据失败:', error);
        document.getElementById('status').innerText = '异常 (检查后端)';
        document.querySelector('.status-dot').style.backgroundColor = '#ff4444';
    }
}

// 切换时间范围
function setTimeRange(minutes) {
    currentTimeRange = minutes;
    // 更新按钮样式
    document.querySelectorAll('.time-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.getElementById(`btn-${minutes}m`).classList.add('active');
    // 立即刷新数据
    fetchData();
}

// 页面加载时获取设备信息
fetchDeviceInfo();

// 每 1000 毫秒（1秒）执行一次
setInterval(fetchData, 1000);

// 窗口自适应
window.addEventListener('resize', () => {
    myChart.resize();
});
