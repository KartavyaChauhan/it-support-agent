"""Natural-language task assembly for the browser agent."""

PANEL_BROWSER_RULES = """
You control a real Chromium browser. Complete the request using ONLY the web UI:
click, type into inputs, select dropdown options, and read visible page text.
Do not use HTTP clients, curl, or direct server APIs to change user data.
Prefer stable element ids from the page (e.g. #username-input, #reset-password-btn).
If a green success alert appears, read it carefully — it may contain a temporary password.
"""


def build_agent_task(nl_request: str, base_url: str) -> str:
    """Full task string passed to browser-use Agent."""
    base = base_url.rstrip("/")
    return f"""{PANEL_BROWSER_RULES}

Target application: mock IT Admin Panel at {base}

Steps you MUST follow:
1) Navigate to {base}/login
2) Log in as IT administrator:
   - Type "admin" into the field #username-input
   - Type the password into #password-input using this exact placeholder (it will be filled in securely): <secret>admin_password</secret>
   - Click #login-submit-btn (button text "Log In")
3) Wait until you see the dashboard (#page-heading-dashboard).
4) Complete this IT support request using the UI only:
   {nl_request}

5) When the request is fully done (including reading any success flash on the page), call done with a short summary of actions taken and any important messages shown to the admin.
"""
