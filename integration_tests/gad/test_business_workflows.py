from datetime import datetime, timezone
from uuid import uuid4

from playwright.sync_api import expect

from exercises.gad.pages.articles import ArticlesPage
from exercises.gad.pages.article_detail import ArticleDetailPage


def test_api_published_article_and_update_are_visible_to_reader(
    synthetic_account,
    guest_page,
    gad_environment,
):
    suffix = uuid4().hex[:12]
    original_title = f"QA original {suffix}"
    updated_title = f"QA updated {suffix}"

    original_body = "Original article content for integration testing."
    updated_body = "Updated article content verified independently."

    author = synthetic_account.client

    before_creation = gad_environment.database_fingerprint(
        timeout=5
    )

    payload = {
        "title": original_title,
        "body": original_body,
        "date": datetime.now(timezone.utc).isoformat(
            timespec="milliseconds"
        ).replace("+00:00", "Z"),
    }

    # Arrange: publish using the authenticated API.
    with author.post("/api/articles", json=payload) as response:
        assert response.status_code == 201
        article_id = response.json()["id"]

    assert type(article_id) is int

    article_path = f"/api/articles/{article_id}"

    after_creation = gad_environment.database_fingerprint(
        timeout=5
    )

    assert after_creation != before_creation

    # Independently verify the published server-side record.
    with gad_environment.client() as reader:
        with reader.get(article_path) as response:
            assert response.status_code == 200
            published = response.json()

    assert published["id"] == article_id
    assert published["title"] == original_title
    assert published["body"] == original_body
    assert published["user_id"] == synthetic_account.user_id

    # Act: an anonymous reader discovers the article.
    articles = ArticlesPage(guest_page)
    articles.goto()

    expect(articles.titles.first).to_be_visible()

    articles.search(original_title)

    expect(articles.titles).to_have_text([original_title])

    articles.article_link(
        original_title,
        article_id=article_id,
    ).click()

    detail = ArticleDetailPage(guest_page)

    expect(guest_page).to_have_url(
        detail.url_pattern(article_id)
    )

    expect(detail.title).to_have_text(original_title)
    expect(detail.body).to_have_text(original_body)

    # Modify the same record through the author's API.
    with author.patch(
        article_path,
        json={
            "title": updated_title,
            "body": updated_body,
        },
    ) as response:
        assert response.status_code == 200

    after_update = gad_environment.database_fingerprint(
        timeout=5
    )

    assert after_update != after_creation

    # Verify that the record retained its identity and owner.
    with gad_environment.client() as reader:
        with reader.get(article_path) as response:
            assert response.status_code == 200
            updated = response.json()

    assert updated["id"] == article_id
    assert updated["user_id"] == synthetic_account.user_id
    assert updated["title"] == updated_title
    assert updated["body"] == updated_body
    assert updated["date"] == published["date"]

    # Reload the reader's existing article page.
    guest_page.reload(wait_until="domcontentloaded")

    expect(detail.title).to_have_text(updated_title)
    expect(detail.body).to_have_text(updated_body)

    # Verify search consistency after the update.
    articles.goto()
    expect(articles.titles.first).to_be_visible()

    old_results = articles.search(original_title)
    assert old_results.json() == []
    expect(articles.titles).to_have_count(0)

    new_results = articles.search(updated_title)

    assert [
        item["id"] for item in new_results.json()
    ] == [article_id]

    expect(articles.titles).to_have_text([updated_title])
    expect(
        articles.article_card(article_id)
    ).to_be_visible()
