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
    print(f"Error: {msg}", file=sys.stderr)
    sys.exit(1)

def testm(manifest):
    print("Validating manifest integrity...")
    if not isinstance(manifest, dict):
        error("Invalid manifest: Type of root isn't a dict")
    ekeys = {"pkgname": str, "pkgfiles": list, "pkgdir": bool, "pkginfo": str}
    tmp = 0
    for key in manifest:
        if key in ekeys:
            print(f"Checking key '{key}'")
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

def abort(msg):
    print(f"Error: {msg}")
    print("Warning: saved files wouldn't be erased")
    print("Warning: if not aborted the program will continue anyway")
    if sys.rll_auto_pkg:
        r = sys.rll_def_ret
        print(f"Abort installation(y/N): {r}")
    else:
        r = input("Abort installation(y/N): ")
    if r.upper() != "N":
        error("Instalation aborted")

def main(package_name:str, rdir:str, base_url:str|None, auto:bool, default:str):
    if base_url is None:
        error("The installer doesn't have an specified URL to download.")
    if rdir is None:
        error("The installer doesn't have an specified directory to download.")
    if auto:
        print(f"Auto-mode activated, all inputs (except confirmation of installation) will be answered '{default}' by the system.")
    sys.rll_auto_pkg = auto
    sys.rll_def_ret = default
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
    print(f"Installing {package_name} from {base_url} inside {rdir}")
    import json
    rawmanifest = wget("rll_manifest.json")
    try:
        manifest = json.loads(rawmanifest)
    except json.JSONDecodeError:
        error("Could not decode the manifest")
    del rawmanifest
    testm(manifest)
    pkgname = manifest["pkgname"]
    pkg_files = manifest["pkgfiles"]
    mk_dir = manifest["pkgdir"]
    pkf_info = manifest["pkginfo"]

    print( "Module information:")
    print(f"  Specified module name: {pkgname}")
    print( "Module description:")
    print()
    tmp = pkf_info.split("\n")
    for line in tmp:
        print(f"    {line}")
    print()
    print(f"  Package files:")
    for file in pkg_files:
        print(f"   File: {file}")
    print( "End of module information")

    del tmp

    if mk_dir:
        print("Warning: A individual directory will be created to contain the package")
        dir = os.path.join(
            rdir,
            pkgname
        )
    else:
        dir = rdir

    if auto:
        r = "Y"
        print("Install module(Y/n): y")
    else:
        r = input("Install module(Y/n): ")
    if not r == "Y":
        error("Installation canceled.")
    del r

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
            if file.strip() == "":
                print("Warning: Ignored null file")
                continue
            while file[0] in ["/", "\\", os.sep]:
                print(f"Warning: Deleted the first character of filename: '{file}'")
                file = file[1:]
            fil = os.path.join(dir, file)
            if os.path.isabs(file): # Usar fil crea una abspath y esto siempre saltaria
                abort(f"File is an absolute path: {file}")

            import re
            parts = re.split(r"\/", file)
            if ".." in parts:
                abort(f"Path has some parent directory: {file}")

            parent = os.path.dirname(fil)
            if parent and not os.path.exists(parent):
                print(f"Creating directories: {parent}")
                os.makedirs(parent, exist_ok=True)

            with open(fil, "w") as f:
                cont = wget(file)
                print(f'Saving "{file}" as "{fil}"')
                f.write(
                    cont
                )
                print(f'File "{file}" downloaded successfully as "{fil}"')
        except OSError as err:
            abort(err)

    print(f"¡Package {pkgname} installed successfully!")