import subprocess
import time

# 启动采集器
collector = subprocess.Popen(['python', 'collector.py'])
print("采集器已启动...")

# 启动 Web 服务
app = subprocess.Popen(['python', 'app.py'])
print("Web 服务已启动...")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    # 按 Ctrl+C 时同时关闭两个子进程
    collector.terminate()
    app.terminate()
    print("已停止所有服务")