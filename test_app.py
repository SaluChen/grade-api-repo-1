import pytest
from app import app


@pytest.fixture
def client():
    """建立 Flask 測試用戶端"""
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_health_endpoint(client):
    """測試 1：/health 健康檢查應回傳 HTTP 200 與 status: ok"""
    response = client.get("/health")
    data = response.get_json()
    assert response.status_code == 200
    assert data["status"] == "ok"
    assert "version" in data


def test_grade_normal_passing(client):
    """測試 2（正常值）：88 分應為等第 A 且及格"""
    response = client.get("/grade?score=88")
    data = response.get_json()
    assert response.status_code == 200
    assert data["score"] == 88
    assert data["grade"] == "A"
    assert data["passed"] is True


def test_grade_upper_boundary(client):
    """測試 3（邊界值）：90 分與 100 分皆應為 A+"""
    res_90 = client.get("/grade?score=90").get_json()
    res_100 = client.get("/grade?score=100").get_json()
    assert res_90["grade"] == "A+" and res_90["passed"] is True
    assert res_100["grade"] == "A+" and res_100["passed"] is True


def test_grade_lower_boundary_and_fail(client):
    """測試 4（邊界值）：60 分應為 C 且及格，0 分與 59 分應為 F 且不及格"""
    res_60 = client.get("/grade?score=60").get_json()
    res_59 = client.get("/grade?score=59").get_json()
    res_0 = client.get("/grade?score=0").get_json()
    assert res_60["grade"] == "C" and res_60["passed"] is True
    assert res_59["grade"] == "F" and res_59["passed"] is False
    assert res_0["grade"] == "F" and res_0["passed"] is False


def test_grade_missing_parameter(client):
    """測試 5（無效輸入）：缺少 score 查詢參數應回傳 HTTP 400"""
    response = client.get("/grade")
    assert response.status_code == 400


def test_grade_out_of_range_and_non_integer(client):
    """測試 6（無效輸入）：超出 0~100 範圍或非整數應回傳 HTTP 400"""
    assert client.get("/grade?score=101").status_code == 400
    assert client.get("/grade?score=-5").status_code == 400
    assert client.get("/grade?score=abc").status_code == 400