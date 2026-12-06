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

from rll_oi import RllOi
from sys import argv
import sys
from rll_vars import vars
import os
import urllib
import urllib.request
import json

import rll_vars as rll_vars

opcode = argv[1] if len(argv) > 1 else None

def wget(url):
    with urllib.request.urlopen(url) as response:
        return response.read()

try:
    oi = RllOi(warn = False)
    if opcode is None and (oi.manifest["replab"].lower() == "true"):
        opcode = "--repl"
except Exception:
    opcode = None

match opcode:
    case "--help"|"--?"|None:
        print("""\
Usage: rll [ option | file ] [ args ]
Options:
--help                              Show this message
--?                                 Show this message
--version                           Show RLL version
--repl [ -q ]                       Start the RLL repl
         -q                          No banner at the beginning of the REPL
--sm [-b]                           Show installed modules
      -b                             Show modules without format
--n                                 Nothing
--N                                 Nothing but exit with code 1
--license                           Show the license
--c <command>                       Execute RLL code in terminal
--x                                 Show RLL manifest
--m                                 Show the messsage of the manifest
--t                                 Delete a key of manifest
--w <key> <content>                 Modify a manifest key\
""")

    case "--sm":
        try:
            bare = False
            if "-b" in argv:
                bare = True
            temp = RllOi(warn=False)

            for i in temp.bi_lib_list:
                if bare:
                    print(i)
                else:
                    print(f"<sys> {i}")

            for i in os.listdir(str(temp.stdlib_path)):
                m = i

                if i.endswith(".rkll"):
                    m = i[:-5]

                path = os.path.join(str(temp.stdlib_path), i)

                if bare:
                    print(m)
                else:
                    if os.path.isdir(path):
                        print(f"<pkg> {m}")
                    else:
                        print(f"<mod> {m}")

        except FileNotFoundError:
            print("No library to see")
            exit(1)

    case "--c":
        temp = RllOi(
            prompt=argv[2] if len(argv) > 2 else "",
            file="<cmd>",
            abspath=False
        )
        sys.exit(temp())
        
    case "--version":
        print(f"RLL {vars['__version__']}")

    case "--license":
        temp = RllOi(warn=False)
        print(temp.license)
        exit()

    case "--n":
        sys.exit()

    case "--N":
        sys.exit(1)

    case "--repl":
        from rll_types import *
        import sys
        oi = RllOi(file="<rll-repl>",abspath=False)
        oi.globals["__argv__"] = rll_array([])
        oi.globals["__ps1__"] = rll_string(">>> ")
        oi.globals["__ps2__"] = rll_string("... ")
        def os(string):
            tt = oi.lexer(string)
            num = 0
            for x in tt:
                if x[0] == "char":
                    if x[1] in ["(", "[", "{"]:
                        num += 1
                    elif x[1] in [")", "]", "}"]:
                        num -= 1
            return num > 0
        if "-q" in argv:
            pass
        else:
            print(f"{clr.negrita}{clr.magenta}RLL {oi.globals['__version__']} on {sys.platform} by {oi.globals['__author__']}")
            print(f"Type '(license)' for more information.{clr.reset}")
        exitc = 0
        while True:
            try:

                try: tung = input(f"{clr.magenta}{oi.globals['__ps1__']}{clr.reset}")
                except KeyError:
                    oi.globals["__ps1__"] = rll_string(">>> ")
                    oi.globals["__ps2__"] = rll_string("... ")
                    tung = input(oi.globals["__ps1__"])

                if os(tung):
                    while True:

                        try: tng = input(f"{clr.magenta}{oi.globals['__ps2__']}{clr.reset}")
                        except KeyError:
                            oi.globals["__ps2__"] = rll_string("... ")
                            tng = input(oi.globals["__ps2__"])

                        if tng.strip() == "":
                            break
                        tung += "\n" + tng

                oi.prompt = tung
                oi() # __call__ ejecuta el prompt
                exitc = 0
            except EOFError:
                break
            except KeyboardInterrupt:
                exitc += 1
                if exitc > 5:
                    # Si te enojas y te da pereza escribir (exit) puedes
                    # descargar tu ira en presionar ctrl+c seis veces
                    # para no retenerte en la repl para siempre
                    raise SystemExit(0)
                print(f"{clr.rojo}KeyboardInterrupt{clr.reset}")

    case "--m":
        temp = RllOi()
        try:
            print(temp.manifest.message)
        except:
            print("No message in manifest")
            sys.exit(1)
        sys.exit()

    case "--x":
        temp = RllOi()
        print("Warning: ¡RLL uses the character ´ to replace by something else!")
        try:
            for key in temp.manifest:
                print(f'"{key}" -> "{temp.manifest[key]}"')
        except RuntimeError as err:
            print(err)
            sys.exit(1)
        sys.exit()

    case "--w":
        tmp = RllOi()
        wwww = tmp.manifest
        wwwww = tmp.manifest_path
        try:
            wwww[argv[2]] = argv[3]
        except IndexError:
            print("Not enough arguments")
            sys.exit(1)
        except Exception as err:
            print(err)
            sys.exit(1)
        with open(wwwww, "w", encoding="utf-8") as f:
            json.dump(dict(wwww), f)
        print(f"Changed key '{argv[2]}' -> '{argv[3]}'")

    case "--t":
        tmp = RllOi()
        wwww = tmp.manifest
        wwwww = tmp.manifest_path
        try:
            del wwww[argv[2]]
        except IndexError:
            print("Not enough arguments")
            sys.exit(1)
        except KeyError:
            print("Unexistent key")
            sys.exit(1)
        with open(wwwww, "w", encoding="utf-8") as f:
            json.dump(dict(wwww), f)
            print(f"Deleted key: {argv[2]}")

    case _:
        if os.path.isfile(opcode):
            e = open(os.path.abspath(opcode), "r", encoding="utf-8").read()
            RllOi(
                prompt=e,
                file=opcode
            )()
        else:
            if opcode.startswith("--"):
                print(f"Unknown option: {opcode}")
                print(f"If you need help, try \"{os.path.abspath(__file__)} --help\" or \"{os.path.abspath(__file__)} --?\"")
            else:
                print(f"\"{opcode}\" no such file or directory")
            sys.exit(1)