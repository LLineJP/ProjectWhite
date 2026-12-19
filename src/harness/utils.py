import urllib.error
import urllib.request
from typing import Any


def connection_check(url):
    try:
        with urllib.request.urlopen(url, timeout=1):
            return (True, None)
    except urllib.error.URLError as e:
        return (False, e)
    except ConnectionError as e:
        return (False, e)
    except TimeoutError as e:
        return (False, e)
    except ValueError as e:
        return (False, e)


def format_message(message, role, tool_calls: list | None = None) -> dict:
    response: dict[str, Any] = {"role": role, "content": message}
    if tool_calls:
        response["tool_calls"] = tool_calls
    return response
