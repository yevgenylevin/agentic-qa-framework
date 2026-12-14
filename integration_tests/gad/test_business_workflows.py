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


def test_author_can_publish_update_and_soft_delete_article(authenticated_gad, gad_environment):
    suffix = uuid4().hex
    title = f"QA lifecycle draft {suffix}"
    body = "Synthetic content for the article lifecycle regression."
    updated_title = f"QA lifecycle revised {suffix}"
    updated_body = "Revised synthetic content for the same article."

    page = authenticated_gad.page
    articles = ArticlesPage(page)
    detail = ArticleDetailPage(page)

    with gad_environment.client() as reader:
        with reader.get("/api/articles", params={"title": title}) as response:
            assert response.status_code == 200
            assert response.json() == []

        articles.goto()
        articles.open_creation_form()
        creation = articles.publish(title, body)
        assert creation.status == 201
        # The publish redirect can invalidate the browser's response body.
        with reader.get("/api/articles", params={"title": title}) as response:
            assert response.status_code == 200
            (published_by_title,) = response.json()
        article_id = published_by_title["id"]
        assert type(article_id) is int

        article_url = detail.url_pattern(article_id, allow_creation_message=True)
        expect(page).to_have_url(article_url)
        expect(detail.title).to_have_text(title)
        expect(detail.body).to_have_text(body)

        article_path = f"/api/articles/{article_id}"
        with reader.get(article_path) as response:
            assert response.status_code == 200
            published = response.json()
        assert published["id"] == article_id
        assert published["title"] == title
        assert published["body"] == body
        assert published["user_id"] == authenticated_gad.user_id

        detail.open_editor()
        expect(detail.edit_title).to_have_value(title)
        expect(detail.edit_body).to_have_value(body)
        update = detail.update(article_id, updated_title, updated_body)
        assert update.status == 200
        expect(page).to_have_url(article_url)
        expect(detail.title).to_have_text(updated_title)
        expect(detail.body).to_have_text(updated_body)

        with reader.get(article_path) as response:
            assert response.status_code == 200
            updated = response.json()
        assert updated["id"] == article_id
        assert updated["title"] == updated_title
        assert updated["body"] == updated_body
        assert updated["user_id"] == authenticated_gad.user_id

        before_dismissal = gad_environment.database_fingerprint(timeout=5)
        confirmation = ("confirm", f"Are you sure that you want to delete item #{article_id}?")
        dismissed = detail.dismiss_deletion()
        assert (dismissed.type, dismissed.message) == confirmation
        expect(page).to_have_url(article_url)
        expect(detail.title).to_have_text(updated_title)
        expect(detail.body).to_have_text(updated_body)
        with reader.get(article_path) as response:
            assert response.status_code == 200
            assert response.json() == updated
        assert gad_environment.database_fingerprint(timeout=5) == before_dismissal

        accepted, deletion = detail.confirm_deletion(article_id)
        assert (accepted.type, accepted.message) == confirmation
        assert deletion.status == 200
        expect(page).to_have_url(f"{gad_environment.base_url}/articles.html")

        with reader.get(article_path) as response:
            assert response.status_code == 404
        with reader.get("/api/articles", params={"title": updated_title}) as response:
            assert response.status_code == 200
            assert response.json() == []

        expect(articles.titles.first).to_be_visible()
        search = articles.search(updated_title)
        assert search.json() == []
        expect(page.get_by_test_id("no-results")).to_have_text("No data")
        expect(articles.article_card(article_id)).to_have_count(0)


def test_article_ownership_is_enforced_across_authenticated_users(authenticated_gad_accounts, gad_environment):
    author = authenticated_gad_accounts()
    other = authenticated_gad_accounts()
    assert author.browser.user_id != other.browser.user_id
    assert author.browser.page.context is not other.browser.page.context
    assert author.client is not other.client

    for user in (author.browser, other.browser):
        expect(user.page.get_by_test_id("hello")).to_have_text(f"Hi {user.email.reveal()}!")

    suffix = uuid4().hex
    title = f"QA shared article {suffix}"
    body = "Synthetic article written by the first user."
    updated_title = f"QA shared article revised {suffix}"
    updated_body = "The original author updated this synthetic article."

    author_page = author.browser.page
    other_page = other.browser.page
    articles = ArticlesPage(author_page)
    author_detail = ArticleDetailPage(author_page)
    other_detail = ArticleDetailPage(other_page)
    controls = ("edit", "article-title-edit", "delete")

    articles.goto()
    articles.open_creation_form()
    creation = articles.publish(title, body)
    assert creation.status == 201

    with gad_environment.client() as reader:
        # The publish redirect can invalidate the browser's response body.
        with reader.get("/api/articles", params={"title": title}) as response:
            assert response.status_code == 200
            (original,) = response.json()
        article_id = original["id"]
        assert type(article_id) is int
        assert original["title"] == title
        assert original["body"] == body
        assert original["user_id"] == author.browser.user_id
        article_path = f"/api/articles/{article_id}"

        expect(author_page).to_have_url(author_detail.url_pattern(article_id, allow_creation_message=True))
        expect(author_detail.title).to_have_text(title)
        for control in controls:
            expect(author_page.get_by_test_id(control)).to_be_visible()

        other_page.goto(f"/article.html?id={article_id}", wait_until="domcontentloaded")
        expect(other_page).to_have_url(other_detail.url_pattern(article_id))
        expect(other_detail.title).to_have_text(title)
        expect(other_detail.body).to_have_text(body)
        for control in controls:
            expect(other_page.get_by_test_id(control)).to_be_hidden()

        before_rejections = gad_environment.database_fingerprint(timeout=5)
        attempted_update = {
            "title": f"QA unauthorized revision {suffix}",
            "body": "The second user attempted to replace this content.",
            "user_id": original["user_id"],
            "date": original["date"],
            "image": original["image"],
        }
        with other.client.put(article_path, json=attempted_update) as response:
            assert response.status_code == 401
        with other.client.delete(article_path) as response:
            assert response.status_code == 401
        with reader.get(article_path) as response:
            assert response.status_code == 200
            assert response.json() == original
        assert gad_environment.database_fingerprint(timeout=5) == before_rejections

        author_detail.open_editor()
        assert author_detail.update(article_id, updated_title, updated_body).status == 200
        expect(author_detail.title).to_have_text(updated_title)
        expect(author_detail.body).to_have_text(updated_body)

        with reader.get(article_path) as response:
            assert response.status_code == 200
            updated = response.json()
        assert updated["id"] == article_id
        assert updated["user_id"] == author.browser.user_id
        assert updated["title"] == updated_title
        assert updated["body"] == updated_body

    other_page.reload(wait_until="domcontentloaded")
    expect(other_page).to_have_url(other_detail.url_pattern(article_id))
    expect(other_detail.title).to_have_text(updated_title)
    expect(other_detail.body).to_have_text(updated_body)
    for control in controls:
        expect(other_page.get_by_test_id(control)).to_be_hidden()

    for user in (author.browser, other.browser):
        user.page.goto("/welcome", wait_until="domcontentloaded")
        expect(user.page.get_by_test_id("hello")).to_have_text(f"Hi {user.email.reveal()}!")
