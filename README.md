# RouterOS Traffic Monitor

MikroTik RouterOS 实时流量监控大屏，基于 REST API 获取数据，使用 Flask + ECharts 展示。

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![RouterOS](https://img.shields.io/badge/RouterOS-v7+-orange.svg)

## 功能特性

- 📊 实时流量监控曲线（上行/下行）
- 🖥️ 显示设备型号、接口 IP、公网 IP
- 💾 SQLite 数据存储，自动清理历史数据
- 🎨 深色主题大屏展示
- ⚙️ 支持配置文件和环境变量
- 🔌 基于 RouterOS REST API

## 项目架构

```
Traffic-Monitor/
├── main.py              # 启动入口（同时启动采集器和 Web 服务）
├── collector.py         # 数据采集器（含数据库初始化）
├── app.py               # Flask Web 服务（提供 API 和页面）
├── config.py            # 配置管理模块
├── config.yaml          # 配置文件（YAML 格式）
├── requirements.txt     # Python 依赖
├── Dockerfile           # Docker 镜像构建文件
├── docker-compose.yml   # Docker Compose 编排文件
├── static/
│   └── js/
│       └── monitor.js   # 前端图表逻辑
└── templates/
    └── index.html       # 监控页面
```

## 设计思路

### 1. 数据采集层 (collector.py)
- 使用 RouterOS REST API (`/interface/monitor-traffic`) 获取实时流量
- 同时采集设备信息（型号、接口 IP、公网 IP）
- **自动数据库初始化**：首次运行时自动创建数据库和表
- 数据写入 SQLite，支持自动清理（默认保留 1 小时）

### 2. 数据存储层
- SQLite 轻量级数据库，零配置
- `traffic` 表：存储时间序列流量数据
- `device_info` 表：存储设备静态信息
- 自动创建索引优化查询性能

### 3. Web 服务层 (app.py)
- Flask 提供 REST API
- `/api/traffic`：返回最近 60 秒流量数据
- `/api/device-info`：返回设备信息
- `/`：返回监控页面

### 4. 前端展示层 (templates/index.html, static/js/monitor.js)
- ECharts 绘制实时流量曲线
- 深色主题，自适应布局
- 每秒自动刷新数据

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 RouterOS

在 RouterOS 设备上启用 REST API：

```bash
/ip service enable rest-api
/ip service set rest-api port=80
```

检查是否启用：

```bash
/ip service print
```

### 3. 配置监控工具

**方式一：使用配置文件（推荐）**

复制配置模板：

```bash
cp config.yaml config.yaml
```

编辑 `config.yaml`：

```yaml
routeros:
  host: 192.168.88.1      # 路由器 IP
  port: 80                  # REST API 端口
  use_https: false          # 是否使用 HTTPS
  username: admin           # 用户名
  password: ""              # 密码（建议通过环境变量设置）
  interface: pppoe-out1     # 监控的接口名

database:
  path: network_data.db
  retention_hours: 1        # 数据保留时间

web:
  host: 0.0.0.0
  port: 5000
```

**方式二：使用环境变量（Docker 部署推荐）**

在启动时通过环境变量传入配置（会覆盖配置文件中的设置）：

```bash
export ROUTEROS_PASSWORD=your_password
export ROUTEROS_HOST=192.168.88.1
python main.py
```

环境变量优先级高于配置文件。

### 4. 启动监控

```bash
python main.py
```

或分别启动：

```bash
# 终端 1：启动数据采集
python collector.py

# 终端 2：启动 Web 服务
python app.py
```

### 5. 访问监控页面

打开浏览器访问：

```
http://localhost:5000
```

## 配置说明

### 配置文件 (config.yaml)

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `routeros.host` | RouterOS 设备 IP | 192.168.88.1 |
| `routeros.port` | REST API 端口 | 80 |
| `routeros.use_https` | 是否使用 HTTPS | false |
| `routeros.username` | 登录用户名 | admin |
| `routeros.password` | 登录密码 | "" |
| `routeros.interface` | 监控的接口名 | pppoe-out1 |
| `database.retention_hours` | 数据保留时间（小时） | 1 |
| `web.port` | Web 服务端口 | 5000 |

### 环境变量

| 变量名 | 说明 |
|--------|------|
| `ROUTEROS_PASSWORD` | 路由器密码（推荐） |
| `ROUTEROS_HOST` | 路由器 IP |
| `ROUTEROS_USERNAME` | 用户名 |
| `ROUTEROS_INTERFACE` | 监控接口 |
| `ROUTEROS_PORT` | REST API 端口 |
| `ROUTEROS_USE_HTTPS` | 是否使用 HTTPS (true/false) |
| `WEB_PORT` | Web 服务端口 |
| `DB_PATH` | 数据库文件路径 |

## 界面预览

```
┌─────────────────────────────────────────────────────────────┐
│              网络流量实时监控                                │
│              RouterOS Traffic Monitor                       │
├─────────────────────────────────────────────────────────────┤
│  [1分钟] [5分钟] [15分钟] [30分钟] [1小时]  ← 时间范围选择   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│    [实时流量曲线图 - ECharts]                               │
│                                                             │
│    TX: ───── 上行流量 (蓝色)                                │
│    RX: ───── 下行流量 (绿色)                                │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  型号 RB5009UG+S+  │  接口 IP 27.x.x.x  │  公网 IP 27.x.x.x │
├─────────────────────────────────────────────────────────────┤
│  数据来源：RouterOS API | 存储：SQLite  ● 运行中  [GitHub]  │
└─────────────────────────────────────────────────────────────┘
```

### 时间范围查看

支持查看不同时间维度的流量数据：
- **1分钟**：实时监控，每秒更新
- **5分钟**：短期趋势
- **15分钟**：中期趋势
- **30分钟**：长期趋势
- **1小时**：完整小时流量回顾

点击时间按钮即可切换，数据自动刷新。

## 常见问题

### Q: 连接失败 "Connection refused"
- 检查路由器 IP 是否正确
- 确认 REST API 服务已启用：`/ip service print`
- 检查防火墙是否放行端口

### Q: HTTP 500 错误
- 确认使用的是 REST API 而非旧版 API
- 检查接口名称是否正确（如 `pppoe-out1`）
- 查看 collector.py 输出获取详细错误

### Q: 接口 IP 显示 "-"
- 确认接口已获取到 IP 地址
- PPPoE 接口需要处于 connected 状态

### Q: 公网 IP 显示 "-"
- 需要在 RouterOS 上启用 IP Cloud：`/ip cloud set ddns-enabled=yes`
- 或检查路由器是否有公网 IP

### Q: 数据库文件没有自动创建
- 检查运行用户对目录是否有写入权限
- 检查 `DB_PATH` 配置是否正确
- 查看 collector.py 启动日志获取错误信息

### Q: 图表显示没有数据
- 确认 collector.py 正在运行（查看控制台输出）
- 检查浏览器控制台是否有 JavaScript 错误
- 访问 `/api/traffic` 查看 API 是否返回数据

## Docker 部署

### 使用 Docker Compose（推荐）

1. 克隆仓库并进入目录：

```bash
git clone https://github.com/RouterOS-Lab/Traffic-Monitor.git
cd Traffic-Monitor
```

2. 编辑 `docker-compose.yml` 设置环境变量：

```yaml
environment:
  - ROUTEROS_PASSWORD=your_password
  - ROUTEROS_HOST=192.168.88.1
  - ROUTEROS_INTERFACE=pppoe-out1
```

3. 启动服务：

```bash
docker-compose up -d
```

4. 访问监控页面：

```
http://localhost:5000
```

### 使用 Docker 命令

```bash
# 构建镜像
docker build -t routeros-traffic-monitor .

# 运行容器
docker run -d \
  --name traffic-monitor \
  -p 5000:5000 \
  -e ROUTEROS_HOST=192.168.88.1 \
  -e ROUTEROS_PASSWORD=your_password \
  -e ROUTEROS_INTERFACE=pppoe-out1 \
  -v $(pwd)/data:/app/data \
  --restart unless-stopped \
  routeros-traffic-monitor
```

### Docker 配置说明

| 环境变量 | 说明 | 默认值 |
|----------|------|--------|
| `ROUTEROS_HOST` | 路由器 IP | 192.168.88.1 |
| `ROUTEROS_PORT` | REST API 端口 | 80 |
| `ROUTEROS_USE_HTTPS` | 使用 HTTPS | false |
| `ROUTEROS_USERNAME` | 用户名 | admin |
| `ROUTEROS_PASSWORD` | 密码（必填） | - |
| `ROUTEROS_INTERFACE` | 监控接口 | pppoe-out1 |
| `DB_RETENTION_HOURS` | 数据保留时间 | 1 |
| `COLLECTOR_INTERVAL` | 采集间隔(秒) | 1 |

### 持久化数据

数据库文件默认挂载到 `./data` 目录，重启容器后数据不会丢失。

### 查看日志

```bash
# Docker Compose
docker-compose logs -f

# Docker
docker logs -f traffic-monitor
```

### 更新容器

```bash
docker-compose pull
docker-compose up -d
```

## API 接口

### GET /api/traffic

获取流量数据，支持时间范围参数。

**参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| minutes | int | 否 | 时间范围（分钟），默认 1，最大 60 |

**示例：**

```bash
# 获取最近 1 分钟数据
curl http://localhost:5000/api/traffic

# 获取最近 5 分钟数据
curl http://localhost:5000/api/traffic?minutes=5

# 获取最近 1 小时数据
curl http://localhost:5000/api/traffic?minutes=60
```

**响应：**

```json
[
  {"time": "14:30:01", "tx": 1.25, "rx": 5.67},
  {"time": "14:30:02", "tx": 1.30, "rx": 5.80}
]
```

### GET /api/device-info

获取设备信息。

**响应：**

```json
{
  "model": "RB5009UG+S+",
  "interface_ip": "103.22.15.21/32",
  "public_ip": "103.22.15.21"
}
```

## 技术栈

- **后端**: Python 3.8+, Flask, SQLite
- **前端**: HTML5, ECharts, Vanilla JS
- **数据接口**: RouterOS REST API
- **配置**: YAML
- **容器**: Docker, Docker Compose


## 备注

- 首次运行会自动创建 SQLite 数据库
- 数据默认只保留 1 小时，防止磁盘占用过大
- 如需长期存储，请修改 `retention_hours` 或使用其他数据库
- 建议使用 HTTPS 部署在生产环境
- 本项目仅供学习和个人使用

### 安全建议

1. **密码管理**：推荐使用环境变量或 Docker Secrets 管理密码，避免硬编码
2. **HTTPS 部署**：生产环境建议启用 HTTPS，可在 `config.yaml` 中设置 `use_https: true`
3. **访问控制**：建议配合反向代理（如 Nginx）添加访问认证
4. **网络隔离**：Docker 部署时建议使用独立网络，限制容器访问范围

## 许可证

MIT License