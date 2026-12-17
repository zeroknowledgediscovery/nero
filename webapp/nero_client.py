"""Python client for NERO's existing PDF analysis API (standard library only)."""
import argparse
import getpass
from http.cookiejar import CookieJar
import json
import os
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

HOSTED_URL = "https://nero-gp7m2nymma-ue.a.run.app"


class NeroAPIError(RuntimeError):
    """The server or transport could not complete the request."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class NeroClient:
    """Use a named bearer key or reuse a password-authenticated session."""

    def __init__(self, base_url=HOSTED_URL, *, password=None, api_key=None, timeout=600):
        url = urlsplit(base_url)
        if (not url.hostname or url.username is not None or url.password is not None
                or url.query or url.fragment or url.path not in ("", "/")
                or not (url.scheme == "https" or
                        url.scheme == "http" and url.hostname in ("localhost", "127.0.0.1", "::1"))):
            raise ValueError("Use an HTTPS service URL, or HTTP on localhost.")
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        if api_key is not None and (password is not None or not isinstance(api_key, str) or
                                    not api_key.isascii() or not api_key or any(c.isspace() for c in api_key)):
            raise ValueError("Provide one credential: either an API key or a password.")
        self._api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._cookies = CookieJar()
        self._opener = build_opener(_NoRedirect(), HTTPCookieProcessor(self._cookies))
        if password is not None:
            self._request("/login", data=urlencode({"password": password}).encode("ascii"),
                          content_type="application/x-www-form-urlencoded", signing_in=True)

    def _request(self, path, *, data=None, content_type=None, signing_in=False):
        headers = {"Accept": "application/json"}
        if self._api_key is not None:
            headers["Authorization"] = "Bearer " + self._api_key
        if content_type is not None:
            headers["Content-Type"] = content_type
        req = Request(self.base_url + path, data=data, headers=headers)
        try:
            with self._opener.open(req, timeout=self.timeout) as res:
                if signing_in:
                    raise NeroAPIError("NERO sign-in failed. Check the app password and URL.")
                result = json.load(res)
                if not isinstance(result, dict):
                    raise NeroAPIError("NERO returned an unexpected JSON response.")
                return result
        except HTTPError as exc:
            with exc:
                if (signing_in and exc.code == 303 and exc.headers.get("Location") == "/"
                        and any(cookie.name == "nero_session" for cookie in self._cookies)):
                    return None
                try:
                    response = json.load(exc)
                    detail = response.get("detail") if isinstance(response, dict) else None
                except (UnicodeError, ValueError):
                    detail = None
            if exc.code == 401:
                raise NeroAPIError("NERO requires a valid API key or an enabled app password (HTTP 401).") from None
            raise NeroAPIError(f"NERO returned HTTP {exc.code}." + (f" {detail}" if isinstance(detail, str) else "")) from None
        except (URLError, TimeoutError, OSError) as exc:
            raise NeroAPIError(f"Could not reach NERO: {exc}") from None
        except (UnicodeError, ValueError):
            raise NeroAPIError("NERO returned invalid JSON.") from None

    def status(self):
        """Return service readiness, including classifier and cutoff availability."""
        return self._request("/api/status")

    def analyze_pdf(self, path):
        """Return the same analysis dictionary as the web app's JSON download."""
        with Path(path).open("rb") as fp:
            pdf = fp.read(40 * 1024 * 1024 + 1)
        if len(pdf) > 40 * 1024 * 1024:
            raise ValueError("PDF exceeds the 40 MiB maximum; the hosted limit may be lower.")
        boundary = uuid4().hex
        head = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; '
                'filename="document.pdf"\r\nContent-Type: application/pdf\r\n\r\n').encode("ascii")
        body = head + pdf + f"\r\n--{boundary}--\r\n".encode("ascii")
        return self._request("/api/analyze", data=body,
                             content_type=f"multipart/form-data; boundary={boundary}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="Path to a text-bearing PDF")
    parser.add_argument("--url", default=HOSTED_URL, help="NERO service origin")
    parser.add_argument("--timeout", type=float, default=600, help="Request timeout in seconds")
    parser.add_argument("--no-auth", action="store_true", help="Only for an unprotected local instance")
    args = parser.parse_args(argv)
    try:
        key = None if args.no_auth else os.environ.get("NERO_API_KEY")
        password = None if args.no_auth or key else os.environ.get("NERO_PASSWORD")
        if not args.no_auth and not (key or password):
            credential = getpass.getpass("NERO API key or app password: ")
            if credential.startswith("nero_k1_"):
                key = credential
            else:
                password = credential
        client = NeroClient(args.url, password=password, api_key=key, timeout=args.timeout)
        print(json.dumps(client.analyze_pdf(args.pdf), indent=2, allow_nan=False))
    except (NeroAPIError, OSError, ValueError) as exc:
        print(f"nero_client: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
