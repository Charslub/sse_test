import json
import time
import requests
from django.http import StreamingHttpResponse, JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt


def sse_stream_generator():
    """
    SSE流式数据生成器
    模拟实时数据推送，每隔1秒发送一条消息
    """
    count = 0
    while count < 20:  # 发送20条消息后结束
        count += 1
        
        # 模拟不同类型的数据
        if count % 3 == 0:
            data = {
                "type": "progress",
                "message": f"处理进度: {count * 5}%",
                "count": count,
                "timestamp": time.time()
            }
        elif count % 3 == 1:
            data = {
                "type": "status",
                "message": f"系统状态更新 - 第{count}次检查",
                "count": count,
                "timestamp": time.time()
            }
        else:
            data = {
                "type": "data",
                "message": f"实时数据推送 - 批次{count}",
                "count": count,
                "timestamp": time.time()
            }
        
        # 格式化为SSE格式
        yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
        
        # 暂停1秒
        time.sleep(1)
    
    # 发送结束信号
    end_data = {
        "type": "end",
        "message": "数据推送完成",
        "count": count,
        "timestamp": time.time()
    }
    yield f"data: {json.dumps(end_data, ensure_ascii=False)}\n\n"


@csrf_exempt
def sse_stream(request):
    """
    SSE流式接口
    返回Server-Sent Events格式的实时数据流
    """
    if request.method != 'GET':
        return JsonResponse({"error": "仅支持GET请求"}, status=405)
    
    response = StreamingHttpResponse(
        sse_stream_generator(),
        content_type='text/event-stream'
    )
    
    # 设置SSE必要的响应头
    response['Cache-Control'] = 'no-cache'

    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Headers'] = 'Cache-Control'
    
    return response


def custom_sse_generator(message_count=10, interval=1):
    """
    自定义SSE数据生成器
    允许指定消息数量和发送间隔
    """
    for i in range(1, message_count + 1):
        data = {
            "id": i,
            "type": "custom",
            "message": f"自定义消息 {i}/{message_count}",
            "progress": round((i / message_count) * 100, 2),
            "timestamp": time.time()
        }
        
        yield f"id: {i}\n"
        yield f"event: custom-message\n"
        yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
        
        if i < message_count:
            time.sleep(interval)


@csrf_exempt 
def sse_custom_stream(request):
    """
    自定义参数的SSE流式接口
    支持通过查询参数自定义消息数量和间隔
    """
    if request.method != 'GET':
        return JsonResponse({"error": "仅支持GET请求"}, status=405)
    
    # 获取查询参数
    message_count = int(request.GET.get('count', 10))
    interval = float(request.GET.get('interval', 1.0))
    
    # 限制参数范围
    message_count = min(max(message_count, 1), 100)  # 1-100之间
    interval = min(max(interval, 0.1), 10.0)  # 0.1-10秒之间
    
    response = StreamingHttpResponse(
        custom_sse_generator(message_count, interval),
        content_type='text/event-stream'
    )
    
    # 设置SSE必要的响应头
    response['Cache-Control'] = 'no-cache'

    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Headers'] = 'Cache-Control'
    
    return response


@csrf_exempt
def sse_test_page(request):
    """
    SSE测试页面
    返回一个简单的HTML页面用于测试SSE接口
    """
    html_content = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SSE流式接口测试</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }
        .test-section {
            margin-bottom: 30px;
            padding: 20px;
            border: 1px solid #ddd;
            border-radius: 5px;
            background-color: #fafafa;
        }
        button {
            background-color: #007bff;
            color: white;
            border: none;
            padding: 10px 20px;
            margin: 5px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
        }
        button:hover {
            background-color: #0056b3;
        }
        button:disabled {
            background-color: #6c757d;
            cursor: not-allowed;
        }
        .stop-btn {
            background-color: #dc3545;
        }
        .stop-btn:hover {
            background-color: #c82333;
        }
        .messages {
            height: 300px;
            overflow-y: auto;
            border: 1px solid #ccc;
            padding: 10px;
            margin-top: 10px;
            background-color: white;
            font-family: monospace;
            font-size: 12px;
        }
        .message {
            margin-bottom: 5px;
            padding: 3px;
            border-radius: 3px;
        }
        .message.progress { background-color: #d4edda; }
        .message.status { background-color: #d1ecf1; }
        .message.data { background-color: #fff3cd; }
        .message.custom { background-color: #e2e3e5; }
        .message.end { background-color: #f8d7da; }
        .message.alert { background-color: #f8d7da; }
        .message.metric { background-color: #d1ecf1; }
        .message.business { background-color: #d4edda; }
        .message.system { background-color: #e2e3e5; }
        .message.proxy_status { background-color: #d4edda; }
        .message.proxy_error { background-color: #f8d7da; }
        .message.connection_error { background-color: #f8d7da; }
        .message.timeout_error { background-color: #f8d7da; }
        .message.unknown_error { background-color: #f8d7da; }
        .message.proxy_end { background-color: #e2e3e5; }
        .controls {
            margin-bottom: 10px;
        }
        .controls input {
            margin: 0 5px;
            padding: 5px;
            border: 1px solid #ccc;
            border-radius: 3px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>SSE流式接口测试</h1>
        
        <div class="test-section">
            <h3>基础SSE流测试</h3>
            <p>测试基础的SSE流式接口，每秒推送一条消息，共20条消息</p>
            <button onclick="startBasicSSE()" id="basicBtn">开始基础流测试</button>
            <button onclick="stopBasicSSE()" class="stop-btn" id="basicStopBtn" disabled>停止</button>
            <div class="messages" id="basicMessages"></div>
        </div>
        
        <div class="test-section">
            <h3>自定义参数SSE流测试</h3>
            <p>支持自定义消息数量和发送间隔的SSE接口测试</p>
            <div class="controls">
                <label>消息数量: <input type="number" id="messageCount" value="5" min="1" max="100"></label>
                <label>间隔(秒): <input type="number" id="interval" value="0.5" min="0.1" max="10" step="0.1"></label>
            </div>
            <button onclick="startCustomSSE()" id="customBtn">开始自定义流测试</button>
            <button onclick="stopCustomSSE()" class="stop-btn" id="customStopBtn" disabled>停止</button>
            <div class="messages" id="customMessages"></div>
        </div>
        
        <div class="test-section">
            <h3>SSE代理转发测试</h3>
            <p>测试A服务代理转发B服务的SSE流式数据</p>
            <div class="controls">
                <label>B服务URL: 
                    <select id="targetUrlSelect" onchange="updateTargetUrl()" style="margin-right: 10px;">
                        <option value="/client/sse/b-service/">本地模拟B服务</option>
                        <option value="http://localhost:8001/api/sse/data/">真实B服务 (端口8001)</option>
                        <option value="custom">自定义URL</option>
                    </select>
                </label>
                <input type="text" id="targetUrl" value="/client/sse/b-service/" style="width: 350px;">
            </div>
            <div class="controls">
                <button onclick="checkBServiceHealth()" id="healthCheckBtn">检查B服务健康状态</button>
                <span id="healthStatus" style="margin-left: 10px; font-weight: bold;"></span>
            </div>
            <button onclick="startProxySSE()" id="proxyBtn">开始代理转发测试</button>
            <button onclick="stopProxySSE()" class="stop-btn" id="proxyStopBtn" disabled>停止</button>
            <div class="messages" id="proxyMessages"></div>
        </div>
    </div>

    <script>
        let basicEventSource = null;
        let customEventSource = null;
        let proxyEventSource = null;

        function addMessage(containerId, message, type = 'data') {
            const container = document.getElementById(containerId);
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            messageDiv.innerHTML = `[${new Date().toLocaleTimeString()}] ${message}`;
            container.appendChild(messageDiv);
            container.scrollTop = container.scrollHeight;
        }

        function startBasicSSE() {
            if (basicEventSource) {
                basicEventSource.close();
            }
            
            document.getElementById('basicBtn').disabled = true;
            document.getElementById('basicStopBtn').disabled = false;
            document.getElementById('basicMessages').innerHTML = '';
            
            addMessage('basicMessages', '开始连接SSE流...', 'status');
            
            basicEventSource = new EventSource('/client/sse/stream/');
            
            basicEventSource.onopen = function(event) {
                addMessage('basicMessages', 'SSE连接已建立', 'status');
            };
            
            basicEventSource.onmessage = function(event) {
                try {
                    const data = JSON.parse(event.data);
                    const message = `${data.type}: ${data.message} (${data.count})`;
                    addMessage('basicMessages', message, data.type);
                    
                    if (data.type === 'end') {
                        stopBasicSSE();
                    }
                } catch (e) {
                    addMessage('basicMessages', `解析数据错误: ${event.data}`, 'error');
                }
            };
            
            basicEventSource.onerror = function(event) {
                addMessage('basicMessages', 'SSE连接错误或已断开', 'end');
                stopBasicSSE();
            };
        }

        function stopBasicSSE() {
            if (basicEventSource) {
                basicEventSource.close();
                basicEventSource = null;
            }
            document.getElementById('basicBtn').disabled = false;
            document.getElementById('basicStopBtn').disabled = true;
            addMessage('basicMessages', 'SSE连接已关闭', 'end');
        }

        function startCustomSSE() {
            if (customEventSource) {
                customEventSource.close();
            }
            
            const count = document.getElementById('messageCount').value;
            const interval = document.getElementById('interval').value;
            
            document.getElementById('customBtn').disabled = true;
            document.getElementById('customStopBtn').disabled = false;
            document.getElementById('customMessages').innerHTML = '';
            
            addMessage('customMessages', `开始自定义SSE流 (数量: ${count}, 间隔: ${interval}s)...`, 'status');
            
            const url = `/client/sse/custom/?count=${count}&interval=${interval}`;
            customEventSource = new EventSource(url);
            
            customEventSource.onopen = function(event) {
                addMessage('customMessages', '自定义SSE连接已建立', 'status');
            };
            
            customEventSource.addEventListener('custom-message', function(event) {
                try {
                    const data = JSON.parse(event.data);
                    const message = `ID ${data.id}: ${data.message} (${data.progress}%)`;
                    addMessage('customMessages', message, 'custom');
                } catch (e) {
                    addMessage('customMessages', `解析数据错误: ${event.data}`, 'error');
                }
            });
            
            customEventSource.onerror = function(event) {
                addMessage('customMessages', '自定义SSE连接错误或已断开', 'end');
                stopCustomSSE();
            };
            
            // 自动关闭定时器
            setTimeout(() => {
                if (customEventSource && customEventSource.readyState === EventSource.OPEN) {
                    stopCustomSSE();
                }
            }, (parseInt(count) * parseFloat(interval) + 2) * 1000);
        }

        function stopCustomSSE() {
            if (customEventSource) {
                customEventSource.close();
                customEventSource = null;
            }
            document.getElementById('customBtn').disabled = false;
            document.getElementById('customStopBtn').disabled = true;
            addMessage('customMessages', '自定义SSE连接已关闭', 'end');
        }

        function startProxySSE() {
            if (proxyEventSource) {
                proxyEventSource.close();
            }
            
            const targetUrl = document.getElementById('targetUrl').value;
            
            document.getElementById('proxyBtn').disabled = true;
            document.getElementById('proxyStopBtn').disabled = false;
            document.getElementById('proxyMessages').innerHTML = '';
            
            addMessage('proxyMessages', `开始代理转发测试 (目标: ${targetUrl})...`, 'status');
            
            const proxyUrl = `/client/sse/proxy/?target_url=${encodeURIComponent(targetUrl)}`;
            proxyEventSource = new EventSource(proxyUrl);
            
            proxyEventSource.onopen = function(event) {
                addMessage('proxyMessages', 'SSE代理连接已建立', 'proxy_status');
            };
            
            proxyEventSource.onmessage = function(event) {
                try {
                    const data = JSON.parse(event.data);
                    let message = '';
                    
                    if (data.source === 'A服务代理') {
                        message = `🔗 ${data.message}`;
                    } else if (data.source === 'B服务') {
                        const serviceInfo = data.service ? `[${data.service}] ` : '';
                        const proxyInfo = data.proxy_by ? ' ✅已转发' : '';
                        message = `📊 ${serviceInfo}${data.message}${proxyInfo}`;
                    } else {
                        message = `${data.message}`;
                    }
                    
                    addMessage('proxyMessages', message, data.type);
                    
                    if (data.type === 'proxy_end' || data.type === 'end') {
                        setTimeout(() => stopProxySSE(), 1000);
                    }
                } catch (e) {
                    addMessage('proxyMessages', `解析数据错误: ${event.data}`, 'error');
                }
            };
            
            proxyEventSource.onerror = function(event) {
                addMessage('proxyMessages', 'SSE代理连接错误或已断开', 'proxy_error');
                stopProxySSE();
            };
        }

        function stopProxySSE() {
            if (proxyEventSource) {
                proxyEventSource.close();
                proxyEventSource = null;
            }
            document.getElementById('proxyBtn').disabled = false;
            document.getElementById('proxyStopBtn').disabled = true;
            addMessage('proxyMessages', 'SSE代理连接已关闭', 'proxy_end');
        }

        function updateTargetUrl() {
            const select = document.getElementById('targetUrlSelect');
            const input = document.getElementById('targetUrl');
            
            if (select.value === 'custom') {
                input.readOnly = false;
                input.focus();
            } else {
                input.value = select.value;
                input.readOnly = true;
            }
        }

        function checkBServiceHealth() {
            const targetUrl = document.getElementById('targetUrl').value;
            const healthStatus = document.getElementById('healthStatus');
            const healthBtn = document.getElementById('healthCheckBtn');
            
            healthBtn.disabled = true;
            healthStatus.textContent = '检查中...';
            healthStatus.style.color = '#007bff';
            
            let healthUrl;
            if (targetUrl.includes('localhost:8001')) {
                healthUrl = 'http://localhost:8001/health/';
            } else if (targetUrl.includes('/client/sse/b-service/')) {
                healthUrl = '/client/sse/b-service/';  // 本地模拟服务无健康检查，直接测试
            } else {
                // 尝试从SSE URL推导健康检查URL
                try {
                    const url = new URL(targetUrl);
                    healthUrl = `${url.protocol}//${url.host}/health/`;
                } catch (e) {
                    healthStatus.textContent = '无效的URL';
                    healthStatus.style.color = '#dc3545';
                    healthBtn.disabled = false;
                    return;
                }
            }
            
            fetch(healthUrl)
                .then(response => {
                    if (response.ok) {
                        return response.json();
                    }
                    throw new Error(`HTTP ${response.status}`);
                })
                .then(data => {
                    if (data.status === 'healthy' || data.service) {
                        healthStatus.textContent = `✅ ${data.service || 'B服务'}健康`;
                        healthStatus.style.color = '#28a745';
                    } else {
                        healthStatus.textContent = '⚠️ 服务状态异常';
                        healthStatus.style.color = '#ffc107';
                    }
                })
                .catch(error => {
                    if (targetUrl.includes('/client/sse/b-service/')) {
                        healthStatus.textContent = '✅ 本地模拟服务可用';
                        healthStatus.style.color = '#28a745';
                    } else {
                        healthStatus.textContent = `❌ 连接失败: ${error.message}`;
                        healthStatus.style.color = '#dc3545';
                    }
                })
                .finally(() => {
                    healthBtn.disabled = false;
                });
        }

        // 页面加载时初始化
        document.addEventListener('DOMContentLoaded', function() {
            updateTargetUrl();
        });

        // 页面卸载时关闭连接
        window.addEventListener('beforeunload', function() {
            if (basicEventSource) basicEventSource.close();
            if (customEventSource) customEventSource.close();
            if (proxyEventSource) proxyEventSource.close();
        });
    </script>
</body>
</html>
    """
    
    return HttpResponse(html_content, content_type='text/html; charset=utf-8')


# ==================== B服务健康检查接口 ====================

@csrf_exempt
def b_service_health(request):
    """
    B服务健康检查接口
    用于A服务检测B服务是否可用
    """
    if request.method != 'GET':
        return JsonResponse({"error": "仅支持GET请求"}, status=405)
    
    health_data = {
        "service": "B服务",
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0",
        "endpoints": {
            "sse_data": "/api/sse/data/",
            "health": "/health/"
        }
    }
    
    return JsonResponse(health_data)


# ==================== SSE代理转发功能 ====================

def b_service_sse_simulator():
    """
    模拟B服务的SSE流式数据生成器
    在实际项目中，这应该是一个独立的服务
    """
    count = 0
    services = ["用户服务", "订单服务", "支付服务", "库存服务", "通知服务"]
    
    while count < 15:  # 模拟15条来自B服务的消息
        count += 1
        service_name = services[count % len(services)]
        
        if count % 4 == 0:
            data = {
                "source": "B服务",
                "type": "alert",
                "service": service_name,
                "message": f"{service_name}告警: CPU使用率超过80%",
                "level": "warning",
                "count": count,
                "timestamp": time.time()
            }
        elif count % 4 == 1:
            data = {
                "source": "B服务", 
                "type": "metric",
                "service": service_name,
                "message": f"{service_name}指标: 响应时间 {50 + count * 10}ms",
                "level": "info",
                "count": count,
                "timestamp": time.time()
            }
        elif count % 4 == 2:
            data = {
                "source": "B服务",
                "type": "business",
                "service": service_name,
                "message": f"{service_name}业务事件: 新增{count * 3}个请求",
                "level": "success",
                "count": count,
                "timestamp": time.time()
            }
        else:
            data = {
                "source": "B服务",
                "type": "system",
                "service": service_name,
                "message": f"{service_name}系统: 内存使用率{40 + count * 2}%",
                "level": "info",
                "count": count,
                "timestamp": time.time()
            }
        
        yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
            
        time.sleep(0.8)  # B服务每0.8秒发送一条消息
    
    # B服务结束信号
    end_data = {
        "source": "B服务",
        "type": "end",
        "message": "B服务数据流结束",
        "level": "info",
        "count": count,
        "timestamp": time.time()
    }
    yield f"data: {json.dumps(end_data, ensure_ascii=False)}\n\n"


@csrf_exempt
def b_service_mock(request):
    """
    模拟B服务的SSE接口
    在实际项目中，这个接口应该在B服务中实现
    """
    if request.method != 'GET':
        return JsonResponse({"error": "仅支持GET请求"}, status=405)
    
    response = StreamingHttpResponse(
        b_service_sse_simulator(),
        content_type='text/event-stream'
    )
    
    # 设置SSE必要的响应头
    response['Cache-Control'] = 'no-cache'

    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Headers'] = 'Cache-Control'
    
    return response


def sse_proxy_generator(target_url, timeout=30):
    """
    SSE代理生成器 - 从B服务获取流式数据并转发
    
    Args:
        target_url: B服务的SSE接口URL
        timeout: 连接超时时间
    """
    try:
        # 建立到B服务的SSE连接
        headers = {
            'Accept': 'text/event-stream',
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive'
        }
        
        # 使用stream=True获取流式响应
        with requests.get(target_url, headers=headers, stream=True, timeout=timeout) as response:
            response.raise_for_status()
            
            # 发送连接成功的初始消息
            initial_data = {
                "source": "A服务代理",
                "type": "proxy_status",
                "message": f"已成功连接到B服务 ({target_url})",
                "level": "success",
                "timestamp": time.time()
            }
            yield f"data: {json.dumps(initial_data, ensure_ascii=False)}\n\n"
            
            # 使用缓冲区处理SSE数据流，避免行截断问题
            buffer = ""
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    # 手动解码，确保UTF-8编码正确处理
                    if isinstance(chunk, bytes):
                        chunk = chunk.decode('utf-8', errors='replace')
                    buffer += chunk
                    
                    # 按行分割数据
                    while '\n' in buffer:
                        line, buffer = buffer.split('\n', 1)
                        line = line.rstrip('\r')  # 移除可能的回车符
                        
                        if line:
                            # 检查是否是SSE数据行
                            if line.startswith('data: '):
                                try:
                                    # 解析B服务的数据
                                    json_data = line[6:]  # 移除 'data: ' 前缀
                                    if json_data.strip():  # 确保不是空数据
                                        data = json.loads(json_data)
                                        
                                        # 添加代理标识
                                        data['proxy_by'] = 'A服务'
                                        data['proxy_timestamp'] = time.time()
                                        
                                        # 转发数据
                                        yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
                                    
                                except json.JSONDecodeError:
                                    # 忽略解析错误，继续处理下一条数据
                                    pass
                            elif line.startswith(('event:', 'id:', 'retry:')):
                                # 转发其他SSE控制行
                                yield f"{line}\n"
                            elif line.strip() == '':
                                # 转发空行（SSE事件分隔符）
                                yield "\n"
                        
    except Exception:
        # 连接失败，结束代理
        pass
    
    finally:
        # 发送代理结束信号
        final_data = {
            "source": "A服务代理",
            "type": "proxy_end",
            "message": "A服务代理转发结束",
            "level": "info", 
            "timestamp": time.time()
        }
        yield f"data: {json.dumps(final_data, ensure_ascii=False)}\n\n"


@csrf_exempt
def sse_proxy_stream(request):
    """
    SSE代理转发接口
    从B服务获取SSE流式数据并转发给前端客户端
    """
    if request.method != 'GET':
        return JsonResponse({"error": "仅支持GET请求"}, status=405)
    
    # 获取B服务的URL（可以通过查询参数或配置文件指定）
    b_service_url = request.GET.get('target_url')
    
    if not b_service_url:
        # 默认使用本地模拟的B服务
        b_service_url = request.build_absolute_uri('/client/sse/b-service/')
    
    # 处理相对URL - 转换为绝对URL
    if b_service_url.startswith('/'):
        b_service_url = request.build_absolute_uri(b_service_url)
    
    response = StreamingHttpResponse(
        sse_proxy_generator(b_service_url),
        content_type='text/event-stream'
    )
    
    # 设置SSE必要的响应头
    response['Cache-Control'] = 'no-cache'

    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Headers'] = 'Cache-Control'
    
    return response
