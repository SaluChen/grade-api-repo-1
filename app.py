from flask import Flask, jsonify, request

app = Flask(__name__)

# 應用程式版本號（步驟 7 情境 A 將升級此版本號以驗證自動部署）
APP_VERSION = "1.1.0"


def calculate_grade(score: int) -> str:
    """依據百分制分數回傳對應等第"""
    if score >= 90:
        return "A+"
    if score >= 80:
        return "Z"
    if score >= 70:
        return "B"
    if score >= 60:
        return "C"
    return "F"


@app.route("/health", methods=["GET"])
def health_check():
    """健康檢查端點：供部署後驗證 systemd / Gunicorn 服務狀態"""
    return jsonify({
        "service": "Software Engineering Grade API",
        "status": "ok",
        "version": APP_VERSION
    }), 200


@app.route("/grade", methods=["GET"])
def grade_endpoint():
    """
    成績計算端點：接收查詢參數 score
    呼叫範例：GET /grade?score=88
    """
    raw_score = request.args.get("score")
    if raw_score is None:
        return jsonify({"error": "缺少必要參數 score，範例：/grade?score=88"}), 400

    try:
        numeric_score = int(raw_score)
    except ValueError:
        return jsonify({"error": "score 必須為整數"}), 400

    if numeric_score < 0 or numeric_score > 100:
        return jsonify({"error": "score 必須介於 0 到 100 之間"}), 400

    grade = calculate_grade(numeric_score)
    return jsonify({
        "score": numeric_score,
        "grade": grade,
        "passed": numeric_score >= 60,
        "version": APP_VERSION
    }), 200


if __name__ == "__main__":
    # 僅供開發測試使用；正式環境請由 Gunicorn + systemd 啟動
    app.run(host="0.0.0.0", port=8000, debug=False)