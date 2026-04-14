"""Derive browser allowed_domains from the mock panel base URL (security + browser-use extensions)."""

from __future__ import annotations

import os
from urllib.parse import urlparse


def build_allowed_domain_patterns(base_url: str) -> list[str]:
    """
    Patterns for BrowserProfile.allowed_domains so navigation stays on the panel
    (and bundled extensions still work).

    See browser_use BrowserProfile docs: list entries can be full URL prefixes or globs.
    """
    base = (base_url or "").strip().rstrip("/")
    parsed = urlparse(base if "://" in base else f"http://{base}")
    scheme = parsed.scheme or "http"
    host = parsed.hostname or "127.0.0.1"
    port = parsed.port
    if port:
        netloc = f"{host}:{port}"
    else:
        netloc = host

    origin = f"{scheme}://{netloc}"
    patterns: list[str] = [origin]

    # Common dev alias
    if host == "127.0.0.1" and port:
        patterns.append(f"http://localhost:{port}")
    if host == "localhost" and port:
        patterns.append(f"http://127.0.0.1:{port}")

    # browser-use loads helper extensions
    patterns.append("chrome-extension://*")

    extra = (os.environ.get("BROWSER_EXTRA_ALLOWED_DOMAIN_PATTERNS") or "").strip()
    if extra:
        patterns.extend(p.strip() for p in extra.split(",") if p.strip())

    # Dedupe while preserving order
    seen: set[str] = set()
    out: list[str] = []
    for p in patterns:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out
