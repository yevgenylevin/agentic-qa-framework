
# cURL API Testing

cURL provides command-line HTTP inspection, exploratory testing,
negative testing and independent API diagnostics.

## Prerequisites

- Running local QA Training API.
- cURL available on the command line.

On Windows PowerShell, use curl.exe explicitly to avoid conflicts
with PowerShell aliases.

## Health verification

```powershell
curl.exe -sS http://127.0.0.1:5050/health
curl.exe -v http://127.0.0.1:5050/health
```

## Response inspection

```powershell
curl.exe -sS -i http://127.0.0.1:5050/items
```

Useful options:

| Option | Purpose |
|---|---|
| -sS | Suppress progress while displaying errors |
| -i | Include response headers |
| -v | Display detailed request and response diagnostics |
| -X | Specify the HTTP method |
| -H | Set a request header |
| --data-binary | Send request body data |
| -w | Display transfer metrics |
| --fail | Return an error for HTTP 400 or higher |
| --fail-with-body | Return an error while preserving the response body |

## Resource lifecycle

Create a resource:

```powershell
@'
{
    "name": "cURL Test Item",
    "quantity": 10,
    "status": "active"
}
'@ | curl.exe -sS -i -X POST http://127.0.0.1:5050/items -H "Content-Type: application/json" --data-binary '@-'
```

Expected status: HTTP 201 Created.

Read the returned resource ID and Location header.
Use the actual ID in subsequent requests.

```powershell
$itemId = Read-Host "Enter the created resource ID"
$itemUrl = "http://127.0.0.1:5050/items/$itemId"

curl.exe -sS -i $itemUrl
```

Replace the resource:

```powershell
@'
{
    "name": "cURL Updated Item",
    "quantity": 20,
    "status": "active"
}
'@ | curl.exe -sS -i -X PUT $itemUrl -H "Content-Type: application/json" --data-binary '@-'
```

Partially update the resource:

```powershell
@'
{
    "quantity": 25
}
'@ | curl.exe -sS -i -X PATCH $itemUrl -H "Content-Type: application/json" --data-binary '@-'
```

List, delete and verify deletion:

```powershell
curl.exe -sS -i http://127.0.0.1:5050/items
curl.exe -sS -i -X DELETE $itemUrl
curl.exe -sS -i $itemUrl
```

Expected deletion status: HTTP 204 No Content.

Expected subsequent retrieval status: HTTP 404 Not Found.

## HTTP status versus process exit code

An HTTP error response does not necessarily produce a nonzero
cURL process exit code.

Using the previously deleted resource:

```powershell
curl.exe -sS $itemUrl
$LASTEXITCODE

curl.exe -sS --fail $itemUrl
$LASTEXITCODE

curl.exe -sS --fail-with-body $itemUrl
$LASTEXITCODE
```

Expected exit codes for these requests:

- Default behavior: 0.
- With --fail: 22.
- With --fail-with-body: 22.

Connection failures are distinct from HTTP application errors.

## Negative testing

The practical exercises verified:

- Malformed JSON: HTTP 400.
- Invalid payload: HTTP 400.
- Unsupported media type: HTTP 415.
- Unsupported method: HTTP 405.
- Missing resource: HTTP 404.

## Transfer metrics

```powershell
curl.exe -sS -o NUL -w 'HTTP: %{http_code}\nTotal: %{time_total}s\n' http://127.0.0.1:5050/health
```

Individual transfer measurements are diagnostic observations,
not performance benchmarks.

## Final state verification

```powershell
curl.exe -sS http://127.0.0.1:5050/items
```

Expected on an isolated, cleaned test instance: an empty JSON array.

cURL complements the automated Python regression suite and
requires no additional Python dependencies.

## Authentication and authorization on loopback

Run this PowerShell sequence against your dedicated API on
`127.0.0.1:5050`, using the synthetic credentials for viewer `101`.
The commands disable cURL startup configuration and bypass proxies for
this loopback run. The access token is captured in memory.

```powershell
$baseUrl = 'http://127.0.0.1:5050'
$curlOptions = @('-q', '--noproxy', '*', '-sS')
try {
    $basicUser = Read-Host 'Viewer Basic username'
    $basicPassword = [System.Net.NetworkCredential]::new(
        '', (Read-Host 'Viewer Basic password' -AsSecureString)
    ).Password
    $apiKey = [System.Net.NetworkCredential]::new(
        '', (Read-Host 'Viewer API key' -AsSecureString)
    ).Password
    $staticBearer = [System.Net.NetworkCredential]::new(
        '', (Read-Host 'Viewer static Bearer token' -AsSecureString)
    ).Password
    $basicPair = "${basicUser}:$basicPassword"

    curl.exe @curlOptions -i --basic --user $basicPair "$baseUrl/auth/basic/me"
    curl.exe @curlOptions -i -H "X-API-Key: $apiKey" "$baseUrl/auth/api-key/me"
    curl.exe @curlOptions -i -H "Authorization: Bearer $staticBearer" "$baseUrl/auth/bearer/me"

    $issued = curl.exe @curlOptions --fail -X POST --basic --user $basicPair "$baseUrl/auth/token" |
        ConvertFrom-Json
    if ($LASTEXITCODE -ne 0 -or -not $issued.access_token) {
        throw 'Token issuance failed.'
    }
    $jwtHeader = "Authorization: Bearer $($issued.access_token)"

    curl.exe @curlOptions -i -H $jwtHeader "$baseUrl/auth/jwt/me"
    curl.exe @curlOptions -i -H $jwtHeader "$baseUrl/auth/resources/1"
    curl.exe @curlOptions -i -H $jwtHeader "$baseUrl/auth/resources/2"
    curl.exe @curlOptions -i -X DELETE -H $jwtHeader "$baseUrl/auth/resources/1"
    curl.exe @curlOptions -i -X POST -H $jwtHeader "$baseUrl/auth/token/revoke"
    curl.exe @curlOptions -i -H $jwtHeader "$baseUrl/auth/jwt/me"
} finally {
    Remove-Variable -Name basicUser,basicPassword,basicPair,apiKey,staticBearer,issued,jwtHeader `
        -ErrorAction SilentlyContinue
}
```

Expect `200` for the three static identity calls, JWT identity and the
owned resource. The foreign read and viewer deletion return `403`. Revocation
returns an empty `204`, and the final identity request returns `401` with
a Bearer challenge. If the sequence is interrupted before revocation,
restart the local API or let the token expire after 300 seconds.

Enter credential values at prompts to keep literal values out of ordinary
command history. PowerShell expands variables into native process arguments,
which process monitors and diagnostic tools can inspect. Avoid `--verbose`,
`--trace`, transcripts and printing the captured issuance response. Variable
cleanup reduces accidental reuse and leaves no guarantee of memory erasure.
