class HttpTransportError(Exception):
    """Base exception for supported HTTP transport failures."""


class HttpTimeoutError(HttpTransportError):
    """Base exception for HTTP operations that exceed their timeout."""


class HttpConnectionError(HttpTransportError):
    """Base exception for failures establishing or securing an HTTP connection."""


class HttpConnectTimeoutError(HttpTimeoutError):
    """Raised when establishing an HTTP connection exceeds its timeout."""


class HttpReadTimeoutError(HttpTimeoutError):
    """Raised when waiting for HTTP response data exceeds the read timeout."""


class HttpSSLError(HttpConnectionError):
    """Raised when an SSL/TLS error prevents a secure HTTP connection."""