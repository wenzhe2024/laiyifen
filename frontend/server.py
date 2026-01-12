#!/usr/bin/env python3
"""
简单的HTTP服务器用于服务前端静态文件
"""
import http.server
import socketserver
import os
from pathlib import Path

PORT = 3000
DIRECTORY = Path(__file__).parent / "public"

os.chdir(DIRECTORY)

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # 添加CORS头
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_GET(self):
        # 默认访问index.html
        if self.path == '/':
            self.path = '/index.html'
        return super().do_GET()

with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
    print("="*60)
    print("来伊份智能招标系统 - 前端服务")
    print("="*60)
    print(f"\n✅ 前端服务已启动")
    print(f"📍 访问地址: http://localhost:{PORT}")
    print(f"📂 服务目录: {DIRECTORY}")
    print(f"\n按 Ctrl+C 停止服务")
    print("="*60)
    print()
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n服务已停止")

