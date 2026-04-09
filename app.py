from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import sqlite3
from config import CONFIG

app = Flask(__name__)
CORS(app) # 解决跨域问题

DB_PATH = CONFIG['database']['path']
WEB_HOST = CONFIG['web']['host']
WEB_PORT = CONFIG['web']['port']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/traffic')
def get_traffic():
    """获取流量数据，支持时间范围参数"""
    # 获取时间范围参数（分钟），默认 1 分钟（60秒）
    minutes = request.args.get('minutes', 1, type=int)
    # 限制最大范围为一小时（60分钟）
    minutes = min(minutes, 60)
    limit = minutes * 60  # 每秒一条数据
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """SELECT strftime('%H:%M:%S', time, 'localtime'), tx, rx 
           FROM traffic 
           ORDER BY time DESC LIMIT ?""", 
        (limit,)
    )
    rows = cursor.fetchall()
    conn.close()
    
    # 格式化为前端易读的 JSON (bits/s -> Mbps)
    results = [{"time": r[0], "tx": round(r[1]/1000000, 2), "rx": round(r[2]/1000000, 2)} for r in reversed(rows)]
    return jsonify(results)

@app.route('/api/device-info')
def get_device_info():
    """获取设备信息：型号、接口IP、公网IP"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT key, value FROM device_info")
    rows = cursor.fetchall()
    conn.close()
    
    info = {row[0]: row[1] for row in rows}
    return jsonify({
        'model': info.get('model', '未知'),
        'interface_ip': info.get('interface_ip', '-'),
        'public_ip': info.get('public_ip', '-')
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)