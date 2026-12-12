import urllib.request
import urllib.error
import sys

def wget(url, timeout=60):
    print(f"Downloading '{url}' with a {timeout} seconds timeout...")
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return response.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print("Error: The requested file could not be found.")
        elif e.code == 403:
            print("Error: You don't have permission to download this file.")
        elif e.code >= 500:
            print("Error: The server is experiencing problems.")
        else:
            print("Error: The download could not be completed.")
        sys.exit(1)
    except urllib.error.URLError:
        print("Error: Could not connect to the server. Please check your internet connection.")
        sys.exit(1)
    except TimeoutError:
        print("Error: The server took too long to respond.")
        sys.exit(1)

def error(message):
    print(f"""\
{message}.
This is not a error from RLL RIP, its an error of the server.
Please comunicate to the master of the server to fix the problem.\
""")
    sys.exit(1)

def main(args):
    if len(args) == 0:
        print("Usage: rll --rip -install <pkg>")
        sys.exit(1)
    base_url = "https://google.com/"
    package_name = args[1]
    def link(file):
        return f"{base_url}{package_name}/{file}"
    print(f"Installing {package_name} from {base_url}")
    import json
    wget(link(...))
    ...
