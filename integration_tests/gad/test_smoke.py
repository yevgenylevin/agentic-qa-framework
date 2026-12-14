import re
from urllib.parse import SplitResult, parse_qs, urlsplit

from playwright.sync_api import Response, expect

ARTICLE_TITLE = "Myth: Testing is only for finding bugs"


def _matches_get(response: Response, origin: SplitResult, path: str, **query: str) -> bool:
    url = urlsplit(response.request.url)
    params = parse_qs(url.query)
    return (
        response.request.method == "GET"
        and response.status == 200
        and (url.scheme, url.netloc, url.path) == (origin.scheme, origin.netloc, path)
        and all(params.get(name) == [value] for name, value in query.items())
    )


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
    guest_page.goto("/", wait_until="domcontentloaded")
    guest_page.get_by_role("link").filter(
        has=guest_page.get_by_role("heading", name="Articles", exact=True)
    ).click()
    expect(guest_page).to_have_url(re.compile(r"/articles\.html$"))
    origin = urlsplit(guest_page.url)
    other_article = guest_page.get_by_role("link", name="Myth: Testing can be done by anyone", exact=True)
    expect(other_article).to_be_visible()

    guest_page.get_by_test_id("search-input").fill(ARTICLE_TITLE)
    with guest_page.expect_response(
        lambda response: _matches_get(response, origin, "/api/articles", q=ARTICLE_TITLE)
    ) as search:
        guest_page.get_by_test_id("search-button").click()
    (result,) = [entry for entry in search.value.json() if entry["title"] == ARTICLE_TITLE]
    article_id = result["id"]
    card = guest_page.get_by_test_id(f"article-{article_id}")
    article = card.get_by_role("link", name=ARTICLE_TITLE, exact=True)
    expect(card).to_have_count(1)
    expect(article).to_be_visible()
    expect(other_article).to_have_count(0)
    article.click()
    expect(guest_page).to_have_url(re.compile(rf"/article\.html\?id={article_id}$"))
    expect(guest_page.get_by_text(ARTICLE_TITLE, exact=True)).to_be_visible()


def test_guest_can_sort_filtered_books_and_open_the_intended_card(guest_page):
    guest_page.goto("/book-shop/books.html", wait_until="domcontentloaded")
    origin = urlsplit(guest_page.url)
    # Catalog cards and the details panel have no test IDs or named landmarks.
    cards = guest_page.locator("#books-container .book-card")
    titles = cards.get_by_role("heading", level=4)
    original_book = cards.get_by_role("heading", name="Walls of a Shifting City", exact=True)
    expect(original_book).to_be_visible()

    search_term = "Chronicles"
    guest_page.get_by_test_id("search-input").fill(search_term)
    with guest_page.expect_response(
        lambda response: _matches_get(response, origin, "/api/books", q=search_term)
    ) as search:
        guest_page.get_by_test_id("search-button").click()
    matches = search.value.json()
    searched_titles = [book["title"] for book in matches]
    expect(titles).to_have_text(searched_titles)
    expect(original_book).to_have_count(0)

    with guest_page.expect_response(
        lambda response: _matches_get(
            response, origin, "/api/books", q=search_term, _sort="title", _order="ASC"
        )
    ):
        guest_page.get_by_test_id("sorting-select").select_option("title ASC")
    sorted_titles = sorted(searched_titles, key=str.casefold)
    assert sorted_titles != searched_titles
    expect(titles).to_have_text(sorted_titles)

    book_title = "Team Code Chronicles"
    (book,) = [entry for entry in matches if entry["title"] == book_title]
    heading = guest_page.get_by_role("heading", name=book_title, exact=True)
    selected_card = cards.filter(has=heading)
    expect(selected_card).to_have_count(1)
    # This heading is the pointer target in GAD, with no link or button role.
    with guest_page.expect_response(
        lambda response: _matches_get(response, origin, f"/api/books/{book['id']}")
    ):
        selected_card.get_by_role("heading", name=book_title, exact=True).click()
    details = guest_page.locator("#book-details-placeholder")
    expect(details.get_by_role("heading", name=book_title, exact=True)).to_be_visible()
    expect(details.get_by_role("img", name=book_title, exact=True)).to_be_visible()


def test_guest_can_browse_books_and_must_sign_in_to_view_orders(guest_page):
    guest_page.goto("/", wait_until="domcontentloaded")
    guest_page.get_by_role("link").filter(
        has=guest_page.get_by_role("heading", name="Book Shop", exact=True)
    ).click()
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
    prompt.get_by_role("link", name="login", exact=True).click()
    expect(guest_page).to_have_url(re.compile(r"/login/?\?redirectURL=/book-shop/orders\.html$"))
    login_form = guest_page.locator("form").filter(
        has=guest_page.get_by_role("heading", name="Login", exact=True)
    )
    expect(login_form.get_by_placeholder("Enter User Email", exact=True)).to_be_editable()
    password = login_form.get_by_placeholder("Enter Password", exact=True)
    expect(password).to_be_editable()
    expect(password).to_have_attribute("type", "password")
    keep_signed_in = login_form.get_by_role("checkbox", name="keep me sign in", exact=True)
    expect(keep_signed_in).not_to_be_checked()
    keep_signed_in.check()
    expect(keep_signed_in).to_be_checked()
    expect(login_form.get_by_role("button", name="LogIn", exact=True)).to_be_enabled()


def test_guest_article_search_returns_no_results(guest_page):
    guest_page.goto("/articles.html", wait_until="domcontentloaded")
    origin = urlsplit(guest_page.url)

    search_input = guest_page.get_by_test_id("search-input")
    search_button = guest_page.get_by_test_id("search-button")

    search_input.fill(ARTICLE_TITLE)

    with guest_page.expect_response(
        lambda response: _matches_get(response, origin, "/api/articles", q=ARTICLE_TITLE)
    ):
        search_button.click()

    article = guest_page.get_by_role(
        "link", name=ARTICLE_TITLE, exact=True
    )
    expect(article).to_be_visible()

    search_term = "qa-nonexistent-article-938271"

    search_input.fill(search_term)

    with guest_page.expect_response(
        lambda response: _matches_get(response, origin, "/api/articles", q=search_term)
    ) as response_info:
        search_button.click()

    response = response_info.value

    assert response.json() == []
    expect(article).not_to_be_visible()


def test_guest_article_pagination_preserves_page_size_and_rendered_results(guest_page):
    guest_page.goto("/articles.html", wait_until="domcontentloaded")
    origin = urlsplit(guest_page.url)
    titles = guest_page.get_by_test_id(re.compile(r"^article-\d+-title$"))
    current_page = guest_page.get_by_test_id("current-page")
    per_page = guest_page.get_by_test_id("per-page-select")
    expect(titles).to_have_count(6)
    expect(current_page).to_have_text("1")

    pagination = {"_limit": "3", "_sort": "date", "_order": "DESC"}
    with guest_page.expect_response(
        lambda response: _matches_get(response, origin, "/api/articles", _page="1", **pagination)
    ) as first:
        per_page.select_option("3")
    first_articles = first.value.json()
    assert len(first_articles) == 3
    first_titles = [article["title"] for article in first_articles]
    expect(titles).to_have_text(first_titles)

    with guest_page.expect_response(
        lambda response: _matches_get(response, origin, "/api/articles", _page="2", **pagination)
    ) as second:
        guest_page.get_by_test_id("next-button").click()
    second_articles = second.value.json()
    assert len(second_articles) == 3
    assert {article["id"] for article in first_articles}.isdisjoint(
        article["id"] for article in second_articles
    )
    expect(current_page).to_have_text("2")
    expect(titles).to_have_text([article["title"] for article in second_articles])

    with guest_page.expect_response(
        lambda response: _matches_get(response, origin, "/api/articles", _page="1", **pagination)
    ):
        guest_page.get_by_test_id("prev-button").click()
    expect(current_page).to_have_text("1")
    expect(per_page).to_have_value("3")
    expect(titles).to_have_text(first_titles)
