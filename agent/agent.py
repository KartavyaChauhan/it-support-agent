"""Browser-use agent: NL IT request → real browser automation."""

from __future__ import annotations

import os

from browser_use import Agent, BrowserProfile

from agent.browser_scope import build_allowed_domain_patterns
from agent.llm_config import build_llms
from agent.tasks import build_agent_task


async def run_nl_task(
    nl_request: str,
    *,
    base_url: str | None = None,
    max_steps: int = 40,
) -> str | None:
    """
    Run one natural-language IT task against the admin panel in a real browser.

    Returns the agent's final text summary when available.
    """
    base = (base_url or os.environ.get("IT_ADMIN_BASE_URL", "http://127.0.0.1:5000")).rstrip(
        "/"
    )
    llm, fallback_llm = build_llms()

    admin_password = os.environ.get("ADMIN_PASSWORD", "admin123")
    sensitive_data: dict[str, str] = {"admin_password": admin_password}

    headless = os.environ.get("BROWSER_HEADLESS", "").lower() in ("1", "true", "yes")
    allowed = build_allowed_domain_patterns(base)
    profile = BrowserProfile(headless=headless, allowed_domains=allowed)

    task = build_agent_task(nl_request, base)
    agent = Agent(
        task=task,
        llm=llm,
        fallback_llm=fallback_llm,
        browser_profile=profile,
        sensitive_data=sensitive_data,
        max_actions_per_step=4,
    )
    history = await agent.run(max_steps=max_steps)
    return history.final_result()
