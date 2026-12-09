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

from rll_types import *
from rll_commands import Command

def _pytypes(vm):
    vm.globals["pytypes.pybuiltins.types.singletons.None"] = None
    vm.globals["pytypes.pybuiltins.types.singletons.True"] = True
    vm.globals["pytypes.pybuiltins.types.singletons.False"] = False
    vm.locals["pytypes.pybuiltins.types.classes.set"] = set
    vm.locals["pytypes.pybuiltins.types.classes.tuple"] = tuple

def _envenv(vm):
    import os
    vm.globals["env"] = vm.rllify(dict(os.environ))

def vanillamod(vm):
    vm.rll_eval(
        ["exec", rll_string("""
(import "rllsys")

(func "printf" "texts"
{
    (set "out" "")
    (for "i" texts
        (set "out" (join "" out i))
        (print "Out: " out)
    )
    (rllsys._io "stdout" "write" out)
})

(func "print" "texts"
{
    (append "\\n" texts)
    (call "printf" texts)
})
""")]
    )

def System32(vm):
    vm.locals["rllsys._io"] = Command(
        aevalname="rllsys._io",
        gevalnum=3,
        aevalcode="""
def main(op, command, arg):
    import sys
    match str(op):
        case "stdin":
            obj = sys.stdin
        case "stdout":
            obj = sys.stdout
        case _:
            raise ValueError(f"Unknown I/O operation: ")
    getattr(obj, str(command))(str(arg))
""")

bi_lib_list = {
    "pytypes": _pytypes,
    "env": _envenv,
    "rllsys": System32,
    "vanilla": vanillamod
}