#!/usr/bin/env python
"""
启动SSE服务
"""
import os
import sys
import subprocess

def start_service():
    """启动服务"""
    print("启动SSE流式接口服务...")
    
    # 设置环境变量
    os.environ['SERVICE_ROLE'] = 'full'
    os.environ['MODEL_MALL_ENV'] = 'development'
    
    # 服务配置
    port = os.environ.get('PORT', '8000')
    
    print(f"端口: {port}")
    print(f"测试页面: http://localhost:{port}/client/sse/test/")
    print("-" * 50)
    
    # 初始化数据库（如果需要）
    if not os.path.exists('db.sqlite3'):
        print("初始化数据库...")
        try:
            subprocess.run([sys.executable, 'manage.py', 'makemigrations'], check=True)
            subprocess.run([sys.executable, 'manage.py', 'migrate'], check=True)
        except:
            pass
    
    # 启动Django开发服务器
    try:
        subprocess.run([
            sys.executable, 'manage.py', 'runserver', f'0.0.0.0:{port}'
        ], check=True)
    except KeyboardInterrupt:
        print("\n服务已停止")

if __name__ == '__main__':
    start_service()