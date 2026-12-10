from flask import Flask, Response, jsonify, request

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "qa-training-api"
    }), 200


@app.get("/users/1")
def get_user():
    return jsonify({
        "id": 1,
        "username": "qa_user",
        "active": True,
        "roles": ["tester", "viewer"]
    }), 200


@app.get("/headers")
def get_headers():
    allowed_headers = (
        "Accept",
        "User-Agent",
        "X-Environment",
        "X-Request-ID",
    )
    received_headers = {}

    for name in allowed_headers:
        value = request.headers.get(name)

        if value is not None:
            received_headers[name] = value

    return jsonify(received_headers), 200


@app.get("/invalid-json")
def invalid_json():
    return Response(
        '{"id": 1, "username": }',
        status=200,
        mimetype="application/json"
    )


@app.get("/plain-text")
def plain_text():
    return Response(
        "Service is available",
        status=200,
        mimetype="text/plain"
    )


@app.get("/empty")
def empty_response():
    return "", 204


@app.get("/mislabelled-json")
def mislabelled_json():
    return Response(
        '{"status": "healthy"}',
        status=200,
        mimetype="text/plain"
    )


@app.get("/problem")
def problem():
    return Response(
        '{"title": "Bad Request", "status": 400}',
        status=400,
        mimetype="application/problem+json"
    )