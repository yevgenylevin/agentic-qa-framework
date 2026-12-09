from urllib.parse import urljoin, urlsplit


def main() -> None:

    base_url = "https://example.com/api/v1/"

    endpoints = [
        "users",
        "/users",
        "users/42",
        "../health",
        "https://other.com/users",
        "//other.com/users",
        "",
    ]

    print("=== URL construction comparison ===")

    for endpoint in endpoints:

        concatenated_url = (
            f"{base_url.rstrip('/')}/"
            f"{endpoint.lstrip('/')}"
        )

        joined_url = urljoin(base_url, endpoint)

        print(f"\nEndpoint: {endpoint!r}")
        print(f"Concatenation: {concatenated_url}")
        print(f"urljoin:       {joined_url}")

    print("\n=== URL structure inspection ===")

    urls = [
        "https://example.com/api/v1",
        "http://localhost:5000",
        "example.com/api",
        "ftp://example.com",
        "https://example.com/users?active=true#results",
        "/users/42",
        "//other.com/users",
    ]

    for url in urls:

        parsed = urlsplit(url)

        print(f"\nURL: {url!r}")
        print(f"Scheme:   {parsed.scheme!r}")
        print(f"Netloc:   {parsed.netloc!r}")
        print(f"Path:     {parsed.path!r}")
        print(f"Query:    {parsed.query!r}")
        print(f"Fragment: {parsed.fragment!r}")


if __name__ == "__main__":
    main()