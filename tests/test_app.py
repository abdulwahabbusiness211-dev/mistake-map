import sqlite3

import pytest

import app as mistakemap


@pytest.fixture()
def client(tmp_path, monkeypatch):
    database = tmp_path / "test-mistakemap.db"
    monkeypatch.setenv("DATABASE_PATH", str(database))
    mistakemap._submission_times.clear()
    application = mistakemap.create_app()
    application.config.update(TESTING=True, PROPAGATE_EXCEPTIONS=False, SECRET_KEY="test-secret")

    def trigger_test_error():
        raise RuntimeError("intentional test exception")

    application.add_url_rule("/__test-error", "test_error", trigger_test_error)
    with application.test_client() as test_client:
        yield test_client
    mistakemap._submission_times.clear()


def payload(**overrides):
    data = {
        "subject": "math",
        "topic": "fractions",
        "question_text": "What is one half plus one half?",
        "wrong_answer": "1/4",
        "correct_answer": "1",
        "reasoning": "I added the denominators.",
    }
    data.update(overrides)
    return data


def post_submission(client, data=None, ip="198.51.100.10"):
    return client.post(
        "/submit",
        data=data or payload(),
        headers={"X-Forwarded-For": ip},
        follow_redirects=False,
    )


def test_home_and_submission_form_load(client):
    assert client.get("/").status_code == 200
    assert b"Share a common" in client.get("/submit").data


def test_valid_submission_is_anonymous_and_appears_on_home(client, tmp_path, monkeypatch):
    response = post_submission(client)
    assert response.status_code == 302
    page = client.get("/")
    assert b"What is one half plus one half?" in page.data
    assert b"1/4" in page.data

    database = tmp_path / "test-mistakemap.db"
    with sqlite3.connect(database) as connection:
        columns = {row[1] for row in connection.execute("PRAGMA table_info(mistakes)")}
    assert "ip" not in columns
    assert "ip_address" not in columns


@pytest.mark.parametrize(
    "overrides",
    [
        {"subject": "history"},
        {"topic": ""},
        {"question_text": ""},
        {"wrong_answer": ""},
        {"correct_answer": ""},
        {"wrong_answer": "visit https://example.com"},
        {"reasoning": "email me at learner@example.com"},
        {"topic": "x" * 51},
        {"question_text": "x" * 501},
        {"wrong_answer": "x" * 201},
        {"correct_answer": "x" * 201},
        {"reasoning": "x" * 501},
    ],
)
def test_invalid_submission_is_rejected(client, overrides):
    response = post_submission(client, payload(**overrides))
    assert response.status_code == 400


def test_topic_page_groups_normalized_wrong_answers(client):
    assert post_submission(client, payload(wrong_answer="1/2")).status_code == 302
    assert post_submission(
        client, payload(wrong_answer="1-2"), ip="198.51.100.11"
    ).status_code == 302

    page = client.get("/topic/math/fractions")
    assert page.status_code == 200
    assert b"Top 5 wrong answers" in page.data
    assert b"2" in page.data


def test_search_finds_subject_topic_and_question(client):
    post_submission(client)
    assert b"fractions" in client.get("/search?q=fractions").data
    assert b"one half" in client.get("/search?q=one%20half").data


def test_unknown_topic_and_invalid_subject_return_404(client):
    assert client.get("/topic/math/unknown-topic").status_code == 404
    assert client.get("/topic/history/fractions").status_code == 404
    assert client.get("/this-route-does-not-exist").status_code == 404


def test_rate_limit_allows_ten_and_rejects_eleventh(client):
    for number in range(10):
        response = post_submission(client, payload(topic=f"topic-{number}"), ip="203.0.113.20")
        assert response.status_code == 302
    blocked = post_submission(client, payload(topic="topic-11"), ip="203.0.113.20")
    assert blocked.status_code == 429


def test_submission_text_is_html_escaped(client):
    post_submission(client, payload(wrong_answer="<script>alert(1)</script>"))
    page = client.get("/")
    assert b"<script>alert(1)</script>" not in page.data
    assert b"&lt;script&gt;" in page.data


def test_health_endpoint_returns_minimal_status(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_about_page_loads(client):
    assert client.get("/about").status_code == 200


def test_server_error_uses_friendly_page(client):
    response = client.get("/__test-error")
    assert response.status_code == 500
    assert b"Something went wrong" in response.data
