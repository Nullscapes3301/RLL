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

class color:
    reset = "\033[0m"
    negro = "\033[1;90m"
    rojo = "\033[1;91m"
    verde = "\033[1;92m"
    amarillo = "\033[1;93m"
    azul = "\033[1;94m"
    magenta = "\033[1;95m"
    cyan = "\033[1;96m"
    blanco = "\033[1;97m"
    negrita = "\033[1m"
    cursiva = "\033[3m"
    subrayado = "\033[4m"

def wwget(url, timeout=60):
    print(f"Downloading {color.cyan}\"{url}\"{color.reset} with a {timeout} seconds timeout")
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
    print(f"{color.rojo}Error: {msg}{color.reset}", file=sys.stderr)
    sys.exit(1)

def warn(msg):
    print(f"{color.amarillo}Warning: {msg}{color.reset}")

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
            warn(f"key '{key}' will be ignored")
    if tmp != len(ekeys):
        error("Could not find all the expected keys")
    printc("Manifest integrity validated", clr=color.verde)

def abort(msg):
    warn(msg)
    warn("saved files wouldn't be erased")
    warn("if not aborted the program will continue anyway")
    r = input(f"{color.amarillo}Abort installation(y/N): {color.reset}")
    if r.upper() != "N":
        error("Instalation aborted")

def printc(*text, clr=None):
    if clr is None:
        print(*text)
    else:
        print(f"{clr}{' '.join(text)}{color.reset}")

def main(package_name:str, rdir:str, base_url:str|None):
    if base_url is None:
        error("The installer doesn't have an specified URL to download.")
    if rdir is None:
        error("The installer doesn't have an specified directory to download.")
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
    printc(f"Installing \"{package_name}\" from {color.cyan}\"{base_url}\"{color.reset} inside \"{rdir}\"", clr=color.cyan)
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
    print(f" Specified module name: {color.negrita}{pkgname}{color.reset}")
    print( " Module description:")
    tmp = pkf_info.split("\n")
    for line in tmp:
        printc(f"  {line}", clr=color.negrita)
    del tmp
    print(f" Package files:")
    for file in pkg_files:
        print(f"   File: {file}")
    print( "End of module information")

    if mk_dir:
        warn("A individual directory will be created to contain the package")
        dir = os.path.join(
            rdir,
            pkgname
        )
    else:
        dir = rdir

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
                warn("ignored null file")
                continue
            while file[0] in ["/", "\\", os.sep]:
                warn(f"Deleted the first character of filename: '{file}'")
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
                printc(f'File "{file}" downloaded successfully as "{fil}"', clr=color.verde)
        except OSError as err:
            abort(err)

    printc(f"¡Package {pkgname} installed successfully!", clr=color.verde)