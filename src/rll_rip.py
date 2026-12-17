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

import os
import sys
from shutil import rmtree
import re

def rll_rip(RllOi, argv, __file__):

    if len(argv) == 0:
        argv = ["-?"]

    match argv[0]:
        case "-list":
            try:
                spath = False
                bare = False
                if "-b" in argv:
                    bare = True
                if "-p" in argv:
                    spath = True
                temp = RllOi(warn=False)

                for i in temp.bi_lib_list:
                    if bare:
                        print(i)
                    else:
                        print(f"<sys> {i}")

                for i in os.listdir(str(temp.stdlib_path)):
                    m = i

                    if not spath:
                        m = os.path.splitext(i)[0]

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
                sys.exit(1)

        case "-search":
            try:
                module = os.path.splitext(argv[1])[0]
            except IndexError:
                print("Usage:")
                print("rll --rip -search <pkg>")
                sys.exit(1)

            if "-r" in argv:
                recurs = True
                modoth = []
            else:
                recurs = False

            modinf = {
                "exists": False,
                "bytes": 0,
                "lines": 0,
                "path": None,
                "type": None
            }

            temp = RllOi(warn=False)

            for i in temp.bi_lib_list:
                if i == module:
                    modinf = {
                        "exists": True,
                        "bytes": "N/A",
                        "lines": "N/A",
                        "path": "N/A",
                        "type": "Built-in Module"
                    }

            if not modinf["exists"]:
                try:
                    for i in os.listdir(str(temp.stdlib_path)):
                        name = os.path.splitext(i)[0]

                        if name == module:
                            filepath = os.path.join(str(temp.stdlib_path), i)

                            bt = "N/A"
                            ln = "N/A"

                            try:
                                with open(filepath, "rb") as f:
                                    x = f.read()

                                bt = len(x)
                                ln = len(re.findall(rb"\n", x))

                            except OSError:
                                pass

                            if os.path.isdir(filepath):
                                son = "Package"
                            else:
                                son = "Module"

                            modinf = {
                                "exists": True,
                                "bytes": bt,
                                "lines": ln,
                                "path": os.path.abspath(filepath),
                                "type": son
                            }

                            if modinf["type"] == "Package" and recurs:
                                for i in os.listdir(modinf["path"]):
                                    modoth.append(
                                        {
                                            "path": f"{modinf['path']}{os.sep}{i}",
                                            "name": i
                                        })
                                    modoth[-1]["type"]= "Package" if os.path.isdir(modoth[-1]["path"]) else "Module"

                            break

                except OSError:
                    pass

            if not modinf["exists"]:
                print(f"Cannot obtain information of module '{module}'")
                sys.exit(1)

            print(f"""\
Module '{module}' information:
 Module path: {modinf['path']}
 Module type: {modinf['type']}
 Module lines: {modinf['lines']}
 Module bytes: {modinf['bytes']}\
""")
            if recurs:
                if len(modoth) > 0:
                    print("\nSubmodules information:")
                for i in modoth:
                    print(f""" Submodule '{module}{os.sep}{i['name']}' information:
  Module path: {i['path']}
  Module type: {i['type']}
""")

        case "-install":
            import rll_rip_install

            url = "https://raw.githubusercontent.com/Nullscapes3301/rll_rip_test/refs/heads/main/"
#    "https://raw.githubusercontent.com/Nullscapes3301/rll_rip_test/refs/heads/main/"
            read_from = False
            auto = False
            if len(argv) == 1:
                rll_rip_install.error("Expected more arguments, try rll --rip -? to get help")
            for arg in argv[2:]:
                if read_from:
                    url = arg
                    read_from = False
                elif arg == "-from":
                    read_from = True
                elif arg == "-a":
                    auto = True
                elif arg == "-q":
                    class NoOut:
                        def write(self, text):
                            pass
                        def flush(self):
                            pass
                        def isatty(self):
                            return False
                        def writable(self):
                            return True
                    sys.stdout = NoOut()
                else:
                    rll_rip_install.error(f"Unknown console option: {arg}")

            tungtung = "y"
            if auto:
                try:
                    tungtung = RllOi(warn=False).manifest["ripinsdef"]
                except RuntimeError:
                    print(f"Warning: RLL manifest hasn't a default answer to quiestions so it will be {repr(tungtung)}")
            try:
                rll_rip_install.main(
                                package_name=argv[1],
                                rdir=RllOi(warn=False).stdlib_path,
                                base_url=url,
                                auto=auto,
                                default=tungtung
                                )
            except KeyboardInterrupt:
                rll_rip_install.abort("KeyboardInterrupt")

        case "-uninstall":
            temp = RllOi(warn=False)

            try:
                tungs = os.listdir(str(temp.stdlib_path))
            except:
                print("Cannot see the stdlib")
                sys.exit(1)

            try:
                module = os.path.splitext(argv[1])[0]
            except IndexError:
                print("Usage:")
                print("rll --rip -uninstall <pkg>")
                sys.exit(1)

            if f"{module}.rkll" in tungs:
                try:
                    module = f"{module}.rkll"
                    try:
                        os.remove(os.path.join(temp.stdlib_path, module))
                    except:
                        rmtree(os.path.join(temp.stdlib_path, module))
                except PermissionError:
                    print("Access denied.")
                    sys.exit(1)
                except:
                    print("Something failed while removing the module")
                    sys.exit(1)
            elif f"{module}.rdll" in tungs:
                try:
                    module = f"{module}.rdll"
                    try:
                        os.remove(os.path.join(temp.stdlib_path, module))
                    except:
                        rmtree(os.path.join(temp.stdlib_path, module))
                except PermissionError:
                    print("Access denied.")
                    sys.exit(1)
                except:
                    print("Something failed while removing the module")
                    sys.exit(1)
            elif module in tungs:
                try:
                    try:
                        os.remove(os.path.join(temp.stdlib_path, module))
                    except:
                        rmtree(os.path.join(temp.stdlib_path, module))
                except PermissionError:
                    print("Access denied.")
                    sys.exit(1)
                except:
                    print("Something failed while removing the module")
                    sys.exit(1)
            else:
                print("Cannot uninstall module because is not installed")
                sys.exit(1)

            print(f"Removed module {module} succesfully")
            print("Rest in peace.")

        case "-?":
            print("""\
RLL RIP Usage:
rll --rip <command> [ arg ]
-install <pkg> [ -q | -a | -from <url> ]      Install a package
                 -q                            Silent mode (Not recomended)
                 -a                            Auto mode
-uninstall <pkg>                              Uninstall a package
-search <pkg> [ -r ]                          Search for a module
                -r                             Recursive
-list [ -b | -p ]                             List installed modules
        -b                                     Without format
        -p                                     Don't hide extensions
-?                                            Show this message\
""")
        case _:
            print(f"Unknown option: {argv[0]}")
            print(f"If you need help, try \"{os.path.abspath(__file__)}\" --rip -?")