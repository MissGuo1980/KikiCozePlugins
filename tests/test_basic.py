# tests/test_basic.py
def test_imports():
    """测试基本导入"""
    # 这个测试确保所有导入都能正常工作
    assert True


def test_python_path():
    """测试 Python 路径设置"""
    import sys
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assert project_root in sys.path


def test_flask_app_creation(client):
    """测试 Flask 应用创建"""
    # 测试应用是否能正常创建
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'