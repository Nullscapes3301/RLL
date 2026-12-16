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

def _envenv(vm):
    import os
    vm.globals["env"] = vm.rllify(dict(os.environ))

def vanillamod(vm):
    vm.rll_eval(
        ["exec", rll_string("""

(func "__iorl.color" ["color"]
    (getelem color (dict
        ("reset" "\\033[0m")
        ("negro" "\\033[1;90m")
        ("rojo" "\\033[1;91m")
        ("verde" "\\033[1;92m")
        ("amarillo" "\\033[1;93m")
        ("azul" "\\033[1;94m")
        ("magenta" "\\033[1;95m")
        ("cyan" "\\033[1;96m")
        ("blanco" "\\033[1;97m")
        ("negrita" "\\033[1m")
        ("cursiva" "\\033[3m")
        ("subrayado" "\\033[4m")
)))
        
(import "rllsys")

(func "printf" "texts"
{
    (rllsys._io "stdout" "write"
        (call "concat" texts)
    )
})

(func "print" "texts"
{
    (append "\\n" texts)
    (call "printf" texts)
})

(func "input" ["p"]
{
    (printf p)
    (set "ua"
        (rllsys._io "stdin" "readline" 0)
    )
    (return ua)
})

(macro "pass" 0)

(func "¬" ["a"]
    (if a
        0
        1
    )
)

(set "..." 0)

(func "!=" ["a" "b"]
    (¬ (== a b))
)

(func "istype" ["value" "type"]
    (== (type value) type)
)

(func "sum" ["nums"]
{
    (set "r" 0)
    (for "n" nums
        (set "r"
            (+ r n)
        )
    )
    (return r)
})

(func "nop" "nargs" (pass))

(func "lst" ["list"]
{
    (set "l" [])
    (for "i" list
        (append i l)
    )
    (return l)
})

(func "map" ["iter" "func"]
{
    (set "ret" [])
    (for "i" iter
    {
        (append
            (call func [i])
            ret
        )
    })
    (return ret)
})

(func "joinl" ["sep" "list"]
{
    (set "ret" "")
    (for "i" list
    {
        (set "ret" (join sep ret i))
    })
    (return ret)
})

(func "concat" "args"
    (joinl "" args)
)

(func "pop" ["list"]
{
    (return (getelem -1 list))
    (delelem -1 list)
})

(func ">=" ["a" "b"]
    (| (== a b) (> a b))
)

(func "<=" ["a" "b"]
    (| (== a b) (< a b))
)
""")]
    )

def System32(vm):
    vm.locals["rllsys._io"] = Command(
        geval=-1,
        gevalnum=2,
        gevalmin=True,
        aevalname="rllsys._io",
        aevalcode="""
def main(op, command, arg=rll_number(0)):
    import sys
    obj = None
    match str(op):

        case "stdin":

            match str(command):
                case "write":
                    raise ValueError("Stdin isn't writable")
                case "read":
                    if not isinstance(arg, rll_number):
                        raise TypeError(f"Expected a number, not a {arg.__name__}")

                    if int(arg) == 0:
                        result = sys.stdin.read()
                    else:
                        result = sys.stdin.read(int(arg))

                    return rll_string(result)
                case "readline":
                    result = sys.stdin.readline()
                    result = result.removesuffix("\\n").removesuffix("\\r")
                    return rll_string(result)
                case "readable":
                    return rll_number(1)
                case "writable":
                    return rll_number(0)
                case "close":
                    sys.stdin.close()
                case _:
                    raise ValueError(f"Unknown operation for stdin: {command}")

        case "stdout":

            match str(command):
                case "write":
                    if not isinstance(arg, rll_string):
                        raise TypeError(f"Expected a string, not a {arg.__name__}")
                    sys.stdout.write(str(arg))
                case "read":
                    raise ValueError("Stdout isn't readable")
                case "readable":
                    return rll_number(0)
                case "readline":
                    raise ValueError("Stdout isn't readable")
                case "writable":
                    return rll_number(1)
                case "close":
                    sys.stdout.close()
                case _:
                    raise ValueError(f"Unknown operation for stdout: {command}")
    
        case _:
            raise ValueError(f"Unknown I/O operation: {op}")
""")

bi_lib_list = {
    "env": _envenv,
    "rllsys": System32,
    "vanilla": vanillamod
}