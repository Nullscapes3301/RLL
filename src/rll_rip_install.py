"""
Rock Like Lisp Programming Language
Copyright (C) 2026 Nullscapes

Repository: https://github.com/Nullscapes3301/RLL/

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import urllib.request
import urllib.error
import sys
import os

def wwget(url, timeout=60):
    print(f"Downloading '{url}' with a {timeout} seconds timeout")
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

def error(msg):
    print(f"Error: {msg}")
    sys.exit(1)

def testm(manifest):
    print("Validating manifest integrity...")
    if not isinstance(manifest, dict):
        error("Invalid manifest: Type of root isn't a dict")
    ekeys = {"pkgname": str, "pkgfiles": list, "pkgdir": bool}
    tmp = 0
    for key in manifest:
        if key in ekeys:
            tmp += 1
            if not isinstance(manifest[key], ekeys[key]):
                error(f"Key '{key}' isn't the expected type.")
            if isinstance(manifest[key], list):
                for i in manifest[key]:
                    if not isinstance(i, str):
                        error("Some specified file isn't an string")
        else:
            print(f"Warning: key '{key}' will be ignored")
    if tmp != len(ekeys):
        error("Could not find all the expected keys")
    print("Manifest integrity validated")

def main(args, RllOi):
    if len(args) == 0:
        print("Usage: rll --rip -install <pkg>")
        sys.exit(1)
    base_url = "https://raw.githubusercontent.com/Nullscapes3301/rll_rip_test/refs/heads/main/"
    package_name = args[0]
    def link(file):
        return f"{base_url}{package_name}/{file}"
    def wget(file):
        url = link(file)
        response = wwget(url)
        if isinstance(response, bytes):
            return response.decode("utf-8")
        elif isinstance(response, str):
            return response
        else:
            error("The download returns an unknown object")
    print(f"Installing {package_name} from {base_url}")
    import json
    rawmanifest = wget("rll_manifest.json")
    try:
        manifest = json.loads(rawmanifest)
    except json.JSONDecodeError:
        error("Could not decode the manifest")
    testm(manifest)
    pkgname = manifest["pkgname"]
    pkg_files = manifest["pkgfiles"]
    mk_dir = manifest["pkgdir"]
    rdir = RllOi(warn=False).stdlib_path

    if mk_dir:
        dir = os.path.join(
            rdir,
            pkgname
        )
    else:
        dir = rdir

    if not os.path.exists(rdir):
        error(f'Could not find the directory to install: "{dir}"')

    if mk_dir:
        try:
            os.makedirs(dir)
        except PermissionError:
            error("Couldn't create the directory: Access denied")
        except FileExistsError:
            error("The package is already installed")

    for file in pkg_files:
        try:
            if file.startswith("/"):
                file = file[1:]
            fil = os.path.join(dir, file)
            with open(fil, "w") as f:
                cont = wget(file)
                print(f'Saving "{file}" as "{fil}"')
                f.write(
                    cont
                )
                print(f'File "{file}" downloaded successfully as "{fil}"')
        except OSError as err:
            print(f"Error: {err}")
            print("Warning: saved files wouldn't be erased")
            r = input("Abort installation(y/N): ")
            if r == "N":
                continue
            else:
                error("Instalation aborted")

    print(f"¡Package {pkgname} installed successfully!")