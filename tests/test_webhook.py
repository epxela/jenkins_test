# tests/test_webhook.py
import json
from app.webhook_server import app

def test_webhook_push_ok(tmp_path, monkeypatch):
    # Cambiar el directorio de trabajo para no ensuciar el proyecto real
    monkeypatch.chdir(tmp_path)

    client = app.test_client()

    payload = {
        "ref": "refs/heads/develop",
        "pusher": {"name": "tester"},
        "repository": {"full_name": "usuario/repo"},
        "commits": [{"id": "abc123"}]
    }

    response = client.post(
        "/webhook/github",
        data=json.dumps(payload),
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "push"
        }
    )

    assert response.status_code == 200

    # Verificar que se creó el archivo de log
    log_file = tmp_path / "push_events.log"
    assert log_file.exists()

    content = log_file.read_text()
    assert "usuario/repo" in content
