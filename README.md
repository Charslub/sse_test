# SSE流式接口项目

一个简单的Server-Sent Events (SSE) 流式接口演示项目。

## 快速启动

```bash
python start.py
```

访问: http://localhost:8000/client/sse/test/

## 功能

- **基础SSE流**: 每秒推送消息，共20条
- **自定义SSE流**: 可配置消息数量和间隔
- **代理转发**: A服务代理转发B服务的SSE数据

## 测试

1. 访问测试页面
2. 测试不同的SSE功能
3. 观察代理转发效果

## 技术栈

- Django 5.1
- SQLite
- Server-Sent Events
- JavaScript EventSource
