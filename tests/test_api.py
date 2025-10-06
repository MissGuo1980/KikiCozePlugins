# tests/test_api.py
import json


class TestCozeAPI:
    """Coze API 测试"""

    def test_index(self, client):
        """测试根路径"""
        response = client.get('/')
        assert response.status_code == 200
        data = response.get_json()
        assert 'message' in data

    def test_health_check(self, client):
        """测试健康检查"""
        response = client.get('/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'

    def test_webhook_empty_data(self, client):
        """测试空数据的 webhook 请求"""
        # 空字典是有效的 JSON，应该返回 200
        response = client.post('/coze/webhook',
                               data=json.dumps({}),
                               content_type='application/json')

        # 修正：空数据应该返回 200，因为 JSON 格式正确
        assert response.status_code == 200
        data = response.get_json()
        # 由于城市参数缺失，业务逻辑失败
        assert data['success'] == False
        assert data['error_code'] == 'MISSING_CITY'

    def test_webhook_only_plugin(self, client):
        """测试只有插件名称的请求"""
        payload = {"plugin": "weather"}
        response = client.post('/coze/webhook',
                               data=json.dumps(payload),
                               content_type='application/json')

        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] == False
        assert data['error_code'] == 'MISSING_CITY'

    def test_webhook_unknown_plugin(self, client):
        """测试未知插件的 webhook 请求"""
        payload = {
            "plugin": "unknown_plugin",
            "data": {"city": "北京"}  # 提供有效的城市参数
        }
        response = client.post('/coze/webhook',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] == False
        assert '未知插件' in data['message']

    def test_webhook_weather_success(self, client):
        """测试成功的天气 webhook 请求"""
        payload = {
            "plugin": "weather",
            "data": {"city": "北京"}
        }
        response = client.post('/coze/webhook',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] == True
        assert '北京' in data['message']

    def test_webhook_weather_missing_city(self, client):
        """测试缺少城市参数的天气 webhook 请求"""
        payload = {
            "plugin": "weather",
            "data": {}  # 缺少城市参数
        }
        response = client.post('/coze/webhook',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] == False
        assert data['error_code'] == 'MISSING_CITY'

    def test_webhook_invalid_json(self, client):
        """测试无效 JSON 格式"""
        response = client.post('/coze/webhook',
                               data="invalid json",
                               content_type='application/json')

        # 修正：无效 JSON 应该返回 400
        assert response.status_code == 400
        data = response.get_json()
        assert data['success'] == False
        assert '无效的 JSON 格式' in data['message']

    def test_webhook_wrong_content_type(self, client):
        """测试错误的 Content-Type"""
        response = client.post('/coze/webhook',
                               data=json.dumps({"test": "data"}),
                               content_type='text/plain')

        # 错误的 Content-Type 应该返回 400
        assert response.status_code == 400
        data = response.get_json()
        assert data['success'] == False

    def test_direct_weather_query_success(self, client):
        """测试直接天气查询成功"""
        test_data = {"city": "上海"}
        response = client.post('/weather/query',
                               data=json.dumps(test_data),
                               content_type='application/json')

        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] == True
        assert '上海' in data['message']

    def test_direct_weather_query_missing_city(self, client):
        """测试直接天气查询缺少城市参数"""
        test_data = {}
        response = client.post('/weather/query',
                               data=json.dumps(test_data),
                               content_type='application/json')

        # 这里应该返回 400，因为参数验证失败
        assert response.status_code == 400
        data = response.get_json()
        assert data['success'] == False
        assert '城市参数不能为空' in data['message']

    def test_direct_weather_query_invalid_json(self, client):
        """测试直接天气查询无效 JSON"""
        response = client.post('/weather/query',
                               data="invalid json",
                               content_type='application/json')

        # 无效 JSON 应该返回 400
        assert response.status_code == 400
        data = response.get_json()
        assert data['success'] == False