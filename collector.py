import time
import sqlite3
import requests
import urllib3
import os
from config import CONFIG

# 从配置读取
HOST = CONFIG['routeros']['host']
PORT = CONFIG['routeros']['port']
USE_HTTPS = CONFIG['routeros']['use_https']
USER = CONFIG['routeros']['username']
PASS = CONFIG['routeros']['password']
INTERFACE = CONFIG['routeros']['interface']
DB_PATH = CONFIG['database']['path']
RETENTION_HOURS = CONFIG['database']['retention_hours']
COLLECTOR_INTERVAL = CONFIG['collector']['interval']
RETRY_INTERVAL = CONFIG['collector']['retry_interval']

# 构建 BASE_URL
PROTOCOL = 'https' if USE_HTTPS else 'http'
BASE_URL = f'{PROTOCOL}://{HOST}:{PORT}/rest'

# 禁用 HTTPS 警告（如果是自签名证书）
if USE_HTTPS:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def init_db():
    """初始化数据库，自动创建表（如果不存在）"""
    # 确保数据库目录存在
    db_dir = os.path.dirname(DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 创建流量数据表
    cursor.execute('''CREATE TABLE IF NOT EXISTS traffic 
                      (time TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
                       interface TEXT, tx INTEGER, rx INTEGER)''')
    
    # 创建设备信息表
    cursor.execute('''CREATE TABLE IF NOT EXISTS device_info 
                      (key TEXT PRIMARY KEY, value TEXT)''')
    
    # 创建索引优化查询性能
    cursor.execute('''CREATE INDEX IF NOT EXISTS idx_traffic_time 
                      ON traffic(time)''')
    
    conn.commit()
    conn.close()
    print(f"数据库初始化完成: {DB_PATH}")
    """初始化数据库，自动创建表（如果不存在）"""
    # 确保数据库目录存在
    db_dir = os.path.dirname(DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 创建流量数据表
    cursor.execute('''CREATE TABLE IF NOT EXISTS traffic 
                      (time TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
                       interface TEXT, tx INTEGER, rx INTEGER)''')
    
    # 创建设备信息表
    cursor.execute('''CREATE TABLE IF NOT EXISTS device_info 
                      (key TEXT PRIMARY KEY, value TEXT)''')
    
    # 创建索引优化查询性能
    cursor.execute('''CREATE INDEX IF NOT EXISTS idx_traffic_time 
                      ON traffic(time)''')
    
    conn.commit()
    conn.close()
    print(f"数据库初始化完成: {DB_PATH}")

def get_router_info():
    """获取路由器信息：设备型号、接口IP、公网IP"""
    info = {
        'model': '未知',
        'interface_ip': '-',
        'public_ip': '-'
    }
    try:
        # 获取设备型号
        resp = requests.get(f'{BASE_URL}/system/resource', auth=(USER, PASS), verify=False, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            info['model'] = data.get('board-name', data.get('platform', '未知'))
    except Exception as e:
        print(f"获取设备型号失败: {e}")
    
    try:
        # 获取接口IP地址（从 /ip address 表中查询）
        resp = requests.get(f'{BASE_URL}/ip/address', auth=(USER, PASS), verify=False, timeout=5)
        if resp.status_code == 200:
            addresses = resp.json()
            # 查找属于该接口的 IP 地址
            if isinstance(addresses, list):
                for addr in addresses:
                    if addr.get('interface') == INTERFACE:
                        info['interface_ip'] = addr.get('address', '-')
                        break
    except Exception as e:
        print(f"获取接口IP失败: {e}")
    
    try:
        # 获取公网IP（通过 ip cloud 或检查路由）
        # 尝试从 ip cloud 获取
        resp = requests.get(f'{BASE_URL}/ip/cloud', auth=(USER, PASS), verify=False, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            public_ip = data.get('public-address', '')
            if public_ip:
                info['public_ip'] = public_ip
    except Exception as e:
        print(f"获取公网IP失败: {e}")
    
    return info

def collect():
    # 先初始化数据库（创建表）
    init_db()
    
    # 获取路由器信息并保存到文件供前端读取
    router_info = get_router_info()
    with sqlite3.connect('network_data.db') as conn:
        # 创建设备信息表
        conn.execute('''CREATE TABLE IF NOT EXISTS device_info 
                        (key TEXT PRIMARY KEY, value TEXT)''')
        for key, value in router_info.items():
            conn.execute("INSERT OR REPLACE INTO device_info (key, value) VALUES (?, ?)", (key, value))
        conn.commit()
    print(f"设备信息: {router_info}")
    
    print(f"开始采集 {INTERFACE} 流量...")
    
    while True:
        try:
            # 使用 REST API 获取接口流量数据 (POST 请求，参数在 body 中)
            url = f'{BASE_URL}/interface/monitor-traffic'
            payload = {'interface': INTERFACE, 'once': ''}
            
            response = requests.post(
                url,
                json=payload,
                auth=(USER, PASS),
                verify=False,  # 如果使用自签名证书，设为 False
                timeout=10
            )
            response.raise_for_status()
            
            stats = response.json()
            # REST API 返回的是列表
            if isinstance(stats, list) and len(stats) > 0:
                s = stats[0]
                tx = int(s.get('tx-bits-per-second', 0))
                rx = int(s.get('rx-bits-per-second', 0))
                
                with sqlite3.connect(DB_PATH) as conn:
                    conn.execute("INSERT INTO traffic (interface, tx, rx) VALUES (?, ?, ?)", (INTERFACE, tx, rx))
                    # 自动清理：只保留配置时间的数据防止数据库过大
                    conn.execute(f"DELETE FROM traffic WHERE time < datetime('now', '-{RETENTION_HOURS} hour')")
                    conn.commit()
                    
                print(f"采集成功 - TX: {tx/1000000:.2f} Mbps, RX: {rx/1000000:.2f} Mbps")
            
            time.sleep(1)
        except requests.exceptions.ConnectionError as e:
            print(f"连接失败: {e} - 请检查路由器 IP 和 REST API 是否启用")
            time.sleep(5)
        except requests.exceptions.HTTPError as e:
            print(f"HTTP 错误: {e} - 请检查用户名密码是否正确")
            time.sleep(5)
        except Exception as e:
            print(f"采集出错: {e}")
            time.sleep(5)

if __name__ == '__main__':
    collect()