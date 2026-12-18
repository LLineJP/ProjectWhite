import urllib.error
import urllib.request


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


def format_message(message, role):
    response = {"role": role, "content": message}
    return response
