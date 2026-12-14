import re
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import Response, expect

ARTICLE_TITLE = "Myth: Testing is only for finding bugs"


def test_application_is_available_at_pinned_version(gad_environment):
    with gad_environment.client() as client, client.get("/api/about") as response:
        assert response.status_code == 200
        assert response.json()["version"] == "v2.9.0"


def test_default_dataset_and_reference_data(gad_dataset):
    gad_dataset.verify()


def test_guest_can_retrieve_public_article(gad_environment):
    with gad_environment.client() as client, client.get(
        "/api/articles", params={"title": ARTICLE_TITLE}
    ) as response:
        assert response.status_code == 200
        records = response.json()
        assert isinstance(records, list)
        (article,) = records
        assert type(article["id"]) is int
        assert article["title"] == ARTICLE_TITLE
        assert isinstance(article["body"], str) and article["body"].strip()

    with gad_environment.client() as client, client.get(f"/api/articles/{article['id']}") as response:
        assert response.status_code == 200
        detail = response.json()
        assert detail["id"] == article["id"]
        assert detail["title"] == article["title"]


def test_synthetic_reader_has_a_working_bearer_session(synthetic_account):
    with synthetic_account.client.get("/api/login") as response:
        assert response.status_code == 200
    assert synthetic_account.role_id == 2


def test_guest_can_search_and_open_an_article(guest_page):
    guest_page.goto("/articles.html", wait_until="domcontentloaded")
    origin = urlsplit(guest_page.url)

    def filtered_articles(response: Response) -> bool:
        url = urlsplit(response.request.url)
        return (
            response.request.method == "GET" and response.status == 200
            and (url.scheme, url.netloc, url.path) == (origin.scheme, origin.netloc, "/api/articles")
            and parse_qs(url.query).get("q") == [ARTICLE_TITLE]
        )

    guest_page.get_by_test_id("search-input").fill(ARTICLE_TITLE)
    with guest_page.expect_response(filtered_articles):
        guest_page.get_by_test_id("search-button").click()
    article = guest_page.get_by_role("link", name=ARTICLE_TITLE, exact=True)
    expect(article).to_be_visible()
    expect(guest_page.get_by_role("link", name="Myth: Testing can be done by anyone", exact=True)).to_have_count(0)
    article.click()
    expect(guest_page).to_have_url(re.compile(r"/article\.html\?id=\d+$"))
    expect(guest_page.get_by_text(ARTICLE_TITLE, exact=True)).to_be_visible()


def test_guest_can_browse_books_and_must_sign_in_to_view_orders(guest_page):
    guest_page.goto("/book-shop/dashboard.html", wait_until="domcontentloaded")
    guest_page.get_by_role("link").filter(
        has=guest_page.get_by_role("heading", name="Books", exact=True)
    ).click()
    expect(guest_page.get_by_role("heading", name="Walls of a Shifting City", exact=True)).to_be_visible()
    guest_page.goto("/book-shop/dashboard.html", wait_until="domcontentloaded")
    guest_page.get_by_role("link").filter(
        has=guest_page.get_by_role("heading", name="Orders", exact=True)
    ).click()
    prompt = guest_page.get_by_role("cell").filter(has_text="You are not authenticated")
    expect(prompt).to_be_visible()
    expect(prompt.get_by_role("link", name="login", exact=True)).to_have_attribute(
        "href", re.compile(r"^/login\??.*redirectURL=/book-shop/orders\.html$")
    )




def test_guest_article_search_returns_no_results(guest_page):
    guest_page.goto("/articles.html", wait_until="domcontentloaded")
    origin = urlsplit(guest_page.url)

    def filtered_articles(response: Response, search_term: str) -> bool:
        url = urlsplit(response.request.url)
        return (
            response.request.method == "GET"
            and response.status == 200
            and (url.scheme, url.netloc, url.path)
            == (origin.scheme, origin.netloc, "/api/articles")
            and parse_qs(url.query).get("q") == [search_term]
        )

    search_input = guest_page.get_by_test_id("search-input")
    search_button = guest_page.get_by_test_id("search-button")

    search_input.fill(ARTICLE_TITLE)

    with guest_page.expect_response(
        lambda response: filtered_articles(response, ARTICLE_TITLE)
    ):
        search_button.click()

    article = guest_page.get_by_role(
        "link", name=ARTICLE_TITLE, exact=True
    )
    expect(article).to_be_visible()

    search_term = "qa-nonexistent-article-938271"

    search_input.fill(search_term)

    with guest_page.expect_response(
        lambda response: filtered_articles(response, search_term)
    ) as response_info:
        search_button.click()

    response = response_info.value

    assert response.json() == []
    expect(article).not_to_be_visible()
