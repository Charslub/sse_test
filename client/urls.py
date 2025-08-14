from django.urls import path
from django.http import HttpResponse
from client.views import user_views, model_views, cart_views, test_views
from client.views.cart_views import CartView

# 简单的favicon处理
def favicon_view(request):
    return HttpResponse(status=204)

urlpatterns = [
    # 基础接口
    path('favicon.ico', favicon_view, name='favicon'),
    path(r'client/login/', user_views.login, name='client_login'),
    path(r'client/register/', user_views.register, name='client_register'),
    path(r'models/', model_views.get_model_list, name='get_model_list'),
    path(r'carts/', CartView.as_view(), name='cart_operations'),
    
    # SSE接口
    path(r'client/sse/test/', test_views.sse_test_page, name='sse_test_page'),
    path(r'client/sse/stream/', test_views.sse_stream, name='sse_stream'),
    path(r'client/sse/custom/', test_views.sse_custom_stream, name='sse_custom_stream'),
    path(r'client/sse/proxy/', test_views.sse_proxy_stream, name='sse_proxy_stream'),
    path(r'client/sse/b-service/', test_views.b_service_mock, name='b_service_mock'),
    
    # B服务接口
    path(r'api/sse/data/', test_views.b_service_mock, name='b_service_data'),
    path(r'health/', test_views.b_service_health, name='b_service_health'),
]
