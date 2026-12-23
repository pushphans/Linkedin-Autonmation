"""Tool stubs: external integrations (Playwright, Gmail) are not configured yet."""


class ToolUnavailableError(RuntimeError):
    """Raised when an external tool is not installed/configured."""


def search_jobs(query: str, location: str = "") -> list:
    raise ToolUnavailableError("search_jobs requires Playwright (not installed)")


def apply_job_on_linkedin(job: dict, resume: dict) -> dict:
    raise ToolUnavailableError("apply_job_on_linkedin requires Playwright (not installed)")


def send_email_via_gmail(to: str, subject: str, body: str) -> dict:
    raise ToolUnavailableError("send_email_via_gmail requires the Gmail API (not configured)")


def search_gmail(query: str) -> list:
    raise ToolUnavailableError("search_gmail requires the Gmail API (not configured)")


def find_linkedin_profiles(company: str) -> list:
    raise ToolUnavailableError("find_linkedin_profiles requires Playwright (not installed)")


def send_linkedin_dm(profile_url: str, message: str) -> dict:
    raise ToolUnavailableError("send_linkedin_dm requires Playwright (not installed)")
