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


global _vm
_vm = None

from rll_types import *

def __set__(vm):
    global _vm
    _vm = vm

def __unset__(vm):
    global _vm
    if vm is _vm:
        _vm = None

class Command(BaseRllObj):
    def __init__(
            self,
            aevalname,
            aeval=True,
            geval=0,
            aevalcode="",
            gevalnum=0
        ):
        self.__aevalname__ = aevalname
        """
        aevalname es el nombre del comando, por ejemplo "print" o "func"
        """
        self.__gevalnum__ = gevalnum
        """
        Cantidad de argumentos que espera el comando, es para el traceback de ArgumentsFault,
        no se usa ni siquiera para comparar, evitando que por ejemplo main(*args) se rompa,
        solo funciona en comandos builtin, no en funciones definidas por el usuario
        """
        self.__aeval__ = aeval
        """
        aeval es True si el codigo a ejecutar es Python, si es False el codigo es en RLL,
        es un atributo interno asi que rll_eval no tiene idea de su existencia
        """
        self.__geval__ = geval
        """
        geval identifica cuantos argumentos del inicio al fin cuales argumentos **SI** se evaluan
        por ejemplo 
        __geval__ = 1
        significa que (foo (print "Hola mundo!") (print "Adios mundo!"))
                      ~~~~~^^^^^^^^^^^^^^^^^^^^^~~~~~~~~~~~~~~~~~~~~~~~
        El __geval__ en 1 evita que el segundo tambien se evalue
        imrpimira "Hola mundo!" porque __geval__ hace que,
        en caso de que __geval__ sea igual a -1 significa que todos los argumentos se evaluan,
        en caso de que el codigo sea RLL(aeval=False) __geval__ indica cuantos argumentos lleva
        y como se llaman
        """
        self.__aevalcode__ = aevalcode
        """
        Codigo para ejecutar, al igual que __aeval__ es interno
        """
        self.__code__ = None
    def __call__(self, *largs):
        if self.__aeval__:
            dll = {
                "_vm": _vm,
                "Command": Command,
                "rll_number": rll_number,
                "rll_string": rll_string,
                "rll_array": rll_array,
                "rll_dict": rll_dict,
                "rll_malloc": rll_malloc,
                "RllType": RllType,
                "decimal": Decimal,
                "RllErrorMsg": RllErrorMsg,
                }

            if self.__code__ is None:
                self.__code__ = compile(
                    self.__aevalcode__,
                    self.__aevalname__,
                    "exec"
                )

            args = []

            """
            Tuve que meter una condicion especifica para cuando __geval__
            es 0 porque si no comandos como while se rompen y no funcionan
            NO QUITAR
            """

            if self.__geval__ != 0:
                for i in range(len(largs)):
                    if self.__geval__ == -1 or i < self.__geval__:
                        args.append(_vm.rll_eval(largs[i]))
                    else:
                        args.append(largs[i])
            else:
                args = largs

            exec(self.__code__, dll, dll)
            try:
                ret = dll["main"](*args)
            except TypeError as e:
                err = str(e)
                if "positional argument" in err or "were given" in err:
                    if len(args) == 1:
                        s = ""
                    else:
                        s = "s"
                    raise ArgumentsFault(f"Function {self.__aevalname__} got {len(args)} argument{s}, expected {self.__gevalnum__}")
                raise e
            if isinstance(ret, RllType):
                return ret
            else:
                return _vm.rllify(ret)
        else:
            _original_globals = _vm.globals.copy()
            try:
                if isinstance(self.__geval__, list): 
                    evaluated_args = [
                        _vm.rll_eval(arg) for arg in largs
                    ]

                    if int(len(evaluated_args)) != int(len(self.__geval__)):
                        if len(evaluated_args) == 1:
                            s = ""
                        else:
                            s = "s"
                        raise ArgumentsFault(f"Function {self.__aevalname__} got {len(evaluated_args)} argument{s}, expected {len(self.__geval__)}")

                    for r in range(len(self.__geval__)):
                        _vm.globals[str(self.__geval__[r])] = evaluated_args[r]
                elif isinstance(self.__geval__, str):
                    kwarg = []
                    for i in largs:
                        kwarg.append(i)
                    _vm.globals[self.__geval__] = _vm.rllify(kwarg)
                else:
                    raise TypeError("Invalid type for function arguments specification")
                ret = _vm.rll_eval(self.__aevalcode__)
            finally:
                for var in _vm.globals:
                    if isinstance(_vm.globals[var], rll_malloc):
                        _original_globals[var] = _vm.rllify(_vm.globals[var].__data__)
                _vm.globals.clear()
                _vm.globals.update(_original_globals)

            return ret

class DllCommand:
    def __init__(self, func):
        self.func = func
    def __call__(self, *rargs):
        args = []
        for arg in rargs:
            args.append(
                _vm.rllyfi(
                    _vm.rll_eval(arg)
                )
            )
        return _vm.rllify(self.func(*args))

commands = {

# io

"print": Command(
    geval=-1,
    aevalname="print",
    aevalcode="""
def main(*args):
    print(''.join(str(arg) for arg in args))
    """),

"printf": Command(
    geval=-1,
    aevalname="printf",
    aevalcode="""
def main(*args):
    print(''.join(str(arg) for arg in args), end="")
    """),

"input": Command(
    geval=-1,
    aevalname="input",
    gevalnum=1,
    aevalcode="""
def main(_prompt):
    return rll_string(input(_prompt))
    """),

"license": Command(
    geval=0,
    aevalname="license",
    aevalcode="""
def main():
    print(_vm.license)
"""
),

# funciones basicas

"pass": Command(
    geval=0,
    aevalname="pass",
    gevalnum=0,
    aevalcode="""
def main():
    pass
    """),

"exit": Command(
    geval=1,
    aevalname="exit",
    gevalnum=1,
    aevalcode="""
def main(_ExitCode=0):
    import sys
    sys.exit(int(_ExitCode))
    """),

"set": Command(
    geval=-1,
    aevalname="set",
    gevalnum=2,
    aevalcode="""
def main(_VarName, _Value):
    if str(_VarName) in _vm.builtin_globals:
        raise TypeError("Builtin variables are not modificable")
    _vm.globals[str(_VarName)] = _Value
    """),

"del": Command(
    geval=1,
    aevalname="del",
    gevalnum=1,
    aevalcode="""
def main(_VarName):
    if str(_VarName) in _vm.builtin_globals:
        raise TypeError("Builtin variables are not modificable")
    _vm.rll_eval(str(_VarName))   # si la variable no existe, esto lanzara un error
    del _vm.globals[_VarName]
"""
),

"delf": Command(
    geval=1,
    aevalname="delf",
    gevalnum=1,
    aevalcode="""
def main(_VarName):
    if str(_VarName) in _vm.builtin_globals:
        raise TypeError("Builtin variables are not modificable")
    if str(_VarName) not in _vm.locals:
        _vm.rll_eval([str(_VarName)])   # si la funcion no existe, esto lanzara un error y de paso
                                        # evitara que copie el mensaje de error
    del _vm.locals[_VarName]
"""
),

"func": Command(
    geval=2,
    aevalname="func",
    gevalnum=3,
    aevalcode="""
def main(_FuncName, _FuncVars, _FuncCode):
    _vm.locals[str(_FuncName)] = Command(aevalname=str(_FuncName), aeval=False, geval=_vm.rllyfi(_FuncVars), aevalcode=_FuncCode)
    """),

# Operadores matematicos

"+": Command(
    geval=-1,
    aevalname="+",
    gevalnum=2,
    aevalcode="""
def main(_Num1, _Num2):
    return rll_number(_Num1.__data__ + _Num2.__data__)
"""),

"-": Command(
    geval=-1,
    aevalname="-",
    gevalnum=2,
    aevalcode="""
def main(_Num1, _Num2):
    return rll_number(_Num1.__data__ - _Num2.__data__)
"""),

"*": Command(
    geval=-1,
    aevalname="*",
    gevalnum=2,
    aevalcode="""
def main(_Num1, _Num2):
    return rll_number(_Num1.__data__ * _Num2.__data__)
"""),

"/": Command(
    geval=-1,
    aevalname="/",
    gevalnum=2,
    aevalcode="""
def main(_Num1, _Num2):
    return rll_number(_Num1.__data__ / _Num2.__data__)
"""),

"//": Command(
    geval=-1,
    aevalname="//",
    gevalnum=2,
    aevalcode="""
def main(_Num1, _Num2):
    return rll_number(_Num1.__data__ // _Num2.__data__)
"""),

"%": Command(
    geval=-1,
    aevalname="%",
    gevalnum=2,
    aevalcode="""
def main(_Num1, _Num2):
    return rll_number(_Num1.__data__ % _Num2.__data__)
"""),

"**": Command(
    geval=-1,
    aevalname="**",
    gevalnum=2,
    aevalcode="""
def main(_Num1, _Num2):
    return rll_number(_Num1.__data__ ** _Num2.__data__)
"""),

"&": Command(
    geval=-1,
    aevalname="&",
    gevalnum=2,
    aevalcode="""
def main(_a, _b):
    a = bool(_a)
    b = bool(_b)
    return rll_number(a and b)
"""),

"^": Command(
    geval=-1,
    aevalname="^",
    gevalnum=2,
    aevalcode="""
def main(_a, _b):
    a = bool(_a)
    b = bool(_b)
    return rll_number(
        a != b # si, eso es un xor
    )
"""),

"|": Command(
    geval=-1,
    aevalname="|",
    gevalnum=2,
    aevalcode="""
def main(_a, _b):
    a = bool(_a)
    b = bool(_b)
    return rll_number(a or b)
"""),

"¬": Command(
    geval=-1,
    aevalname="¬",
    gevalnum=1,
    aevalcode="""
def main(_a):
    a = bool(_a)
    return rll_number(not a)
"""),

# Funciones

"len": Command(
    geval=1,
    aevalname="len",
    gevalnum=1,
    aevalcode="""
def main(_Skibidi):
    return rll_number(len(_Skibidi))
    """),

"type": Command(
    geval=-1,
    aevalname="type",
    gevalnum=1,
    aevalcode="""
def main(_o):
    return rll_string(
        _o.__name__
    )
    """),

# Comparacion

"==": Command(
    geval=-1,
    aevalname="==",
    gevalnum=2,
    aevalcode="""
def main(_a1, _b2):
    return rll_number(_a1 == _b2)
    """),

"!=": Command(
    geval=2,
    aevalname="!=",
    gevalnum=2,
    aevalcode="""
def main(_a1, _b2):
    return rll_number(_a1 != _b2)
    """),


"<=": Command(
    geval=2,
    aevalname="<=",
    gevalnum=2,
    aevalcode="""
def main(_a1, _b2):
    return rll_number(_a1 <= _b2)
    """),

">=": Command(
    geval=2,
    aevalname=">=",
    gevalnum=2,
    aevalcode="""
def main(_a1, _b2):
    return rll_number(_a1 >= _b2)
    """),


"<": Command(
    geval=2,
    aevalname="<",
    gevalnum=2,
    aevalcode="""
def main(_a1, _b2):
    return rll_number(_a1 < _b2)
    """),

">": Command(
    geval=2,
    aevalname=">",
    gevalnum=2,
    aevalcode="""
def main(_a1, _b2):
    return rll_number(_a1 > _b2)
    """),

# Listas

"getelem": Command(
    geval=-1,
    aevalname="getelem",
    gevalnum=2,
    aevalcode="""
def main(_IndexNum, _List):
    if not isinstance(_List, (rll_array, rll_dict, rll_string)):
        raise TypeError("getelem only works with arrays, dicts and strings")
    return _vm.rllify(_List[_IndexNum])
    """),

"setelem": Command(
    geval=-1,
    aevalname="setelem",
    gevalnum=3,
    aevalcode="""
def main(_IndexNum, _List, _Val):
    if not isinstance(_List, (rll_array, rll_dict)):
        raise TypeError("setelem only works with arrays and dicts")

    _List[_IndexNum] = _Val
    """),

"delelem": Command(
    geval=-1,
    aevalname="delelem",
    gevalnum=2,
    aevalcode="""
def main(_IndexNum, _List):
    if not isinstance(_List, (rll_array, rll_dict)):
        raise TypeError("setelem only works with arrays and dicts")
    del _List[_IndexNum]
    """),

"append": Command(
    geval=-1,
    aevalname="append",
    gevalnum=2,
    aevalcode="""
def main(_Data, _List):
    if not isinstance(_List, rll_array):
        raise TypeError(f"Cannot append elements to a {_List.__name__}")
    _List.__data__.append(_Data)
    return _List
    """),

"pop": Command(
    geval=1,
    aevalname="pop",
    gevalnum=1,
    aevalcode="""
def main(_list):
    return _vm.rllify(_list.__data__.pop())
    """),

"map": Command(
    geval=-1,
    aevalname="map",
    gevalnum=2,
    aevalcode="""
def main(_list, _func_name):
    ret = []
    for i in _list:
        ret.append(
            _vm.rll_eval(
                [str(_func_name), i]
            )
        )
    return _vm.rllify(ret)
"""
),

# Condicional

"if": Command(
    geval=1,
    aevalname="if",
    gevalnum=3,
    aevalcode="""
def main(_Conditional, _Block_if, _Block_else):
    if bool(_Conditional):
        return _vm.rll_eval(_Block_if)
    else:
        return _vm.rll_eval(_Block_else)
    """),

# Bucles

"while": Command(
    geval=0,
    aevalname="while",
    gevalnum=2,
    aevalcode="""
def main(_Condition, _Code):
    while bool(_vm.rll_eval(_Condition)):
        if bool(_vm.rll_eval(_Code)):
            break
"""
),

"for": Command(
    geval=2,
    aevalname="for",
    gevalnum=3,
    aevalcode="""
def main(_VarName, _IterVar, _IterCode):
    try:
        for i in _vm.rll_eval(_IterVar):
            i = _vm.rllify(i)
            _vm.globals[str(_VarName)] = i
            if bool(_vm.rll_eval(_IterCode)):
                break
    finally:
        del _vm.globals[str(_VarName)]
"""
),

# Tipos

"str": Command(
    geval=1,
    aevalname="str",
    gevalnum=1,
    aevalcode="""
def main(_TungSahur):
    return rll_string(str(_TungSahur))
    """),

"ord": Command(
    geval=1,
    aevalname="ord",
    gevalnum=1,
    aevalcode="""
def main(_char):
    return rll_number(
        ord(
            str(_char.__data__)
        )
    )
    """),

"chr": Command(
    geval=1,
    aevalname="chr",
    gevalnum=1,
    aevalcode="""
def main(_char):
    return rll_string(
        str(
            chr(
                int(_char.__data__)
            )
        )
    )
    """),

"dict": Command(
    geval=0,
    aevalname="dict",
    aevalcode="""
def main(*ast):
    d = {}
    for a in ast:
        try:
            key = _vm.rll_eval(a[0])
            value = _vm.rll_eval(a[1])
            d[key] = value
        except IndexError:
            raise SyntaxError(f"Expected a pair key-value, not {repr(a)}")
        except TypeError:
            raise TypeError(f"cannot use {self.__name__} as a dict key")
    return rll_dict(
        d
    )
    """),

"num": Command(
    geval=1,
    aevalname="num",
    gevalnum=1,
    aevalcode="""
def main(_TungSahur):
    return rll_number(_TungSahur)
    """),

"all": Command(
    geval=-1,
    aevalname="all",
    gevalnum=1,
    aevalcode="""
def main(iterlist):
    for i in iterlist:
        if not bool(i):
            return rll_number(0)
    return rll_number(1)
"""
),

"any": Command(
    geval=-1,
    aevalname="any",
    gevalnum=1,
    aevalcode="""
def main(iterlist):
    for i in iterlist:
        if bool(i):
            return rll_number(1)
    return rll_number(0)
"""
),

"lst": Command(
    geval=1,
    aevalname="lst",
    gevalnum=1,
    aevalcode="""
def main(_TungSahur):
    return rll_array(list(_TungSahur))
    """),

"list": Command(
    geval=-1,
    aevalname="list",
    aevalcode="""
def main(*elems):
    return rll_array(list(elems))
    """),

# importar

"exec": Command(
    geval=1,
    aevalname="exec",
    gevalnum=1,
    aevalcode="""
def main(_Code):
    rll_code = str(_Code)
    
    l = _vm.lexer(rll_code)
    code = _vm.parser(l)

    if len(code) == 1:
        return _vm.rll_eval(code[0])

    for p in code:
        _vm.rll_eval(p)
    """),

"call": Command(
    geval=-1,
    aevalname="call",
    gevalnum=2,
    aevalcode="""
def main(fname, args):
    return _vm.rll_eval([str(fname), *args])
"""
),

"import": Command(
    geval=1,
    aevalname="import",
    gevalnum=1,
    aevalcode=r"""
def main(_ModuleName):
    if str(_ModuleName) in _vm.bi_lib_list:
        _vm.rll_include(_ModuleName)
        return
    if _vm.stdlib_path is None:
        raise ImportError("Cannot see the stdlib")
    ttt = _vm.stdlib_path + "\\" + str(_ModuleName)
    _vm.rll_include(ttt)
    """),

"include": Command(
    geval=1,
    aevalname="include",
    gevalnum=1,
    aevalcode="""
def main(path):
    import os
    if _vm.focus is None:
        focus = "."
    else:
        focus = _vm.focus
    try:
        path = os.path.join(focus, str(path))
        _vm.focus = os.path.dirname(os.path.abspath(path))
        _vm.rll_include(path)
    finally:
        _vm.focus = focus
    """),

# otros

"raise": Command(
    geval=1,
    aevalname="raise",
    gevalnum=1,
    aevalcode="""
def main(_Message):
    raise RllErrorMsg(str(_Message))
"""
),

"try": Command(
    geval=0,
    aevalname="try",
    gevalnum=3,
    aevalcode="""
def main(_try, _e, _except):
    try:
        return _vm.rll_eval(_try)
    except Exception as e:
        _e = _vm.rll_eval(_e)
        key = str(_e)

        lol = rll_array(
            [
                rll_string(type(e).__name__),
                rll_string(str(e))
            ]
        )

        _vm.globals[key] = lol
        try:
            return _vm.rll_eval(_except)
        finally:
            del _vm.globals[key]
"""
),

"macro": Command(
    geval=1,
    aevalname="macro",
    gevalnum=2,
    aevalcode="""
def main(_MacroName, _MacroCode):
    _vm.locals[str(_MacroName)] = Command(
        aeval = False,
        geval = [],
        aevalcode = _MacroCode
    )
    """),

"join": Command(
    geval=-1,
    aevalname="join",
    aevalcode="""
def main(_code, *args):
    return rll_string(
        str(_code).join(str(x) for x in args)
    )
    """),

"concat": Command(
    geval=-1,
    aevalname="concat",
    aevalcode="""
def main(_code, *args):
    return rll_string(
        str(" ").join(str(x) for x in args)
    )
    """),

"joinl": Command(
    geval=-1,
    aevalname="joinl",
    gevalnum=2,
    aevalcode="""
def main(_code, arg):
    return rll_string(
        str(_code).join(str(x) for x in arg)
    )
    """),

"open": Command(
    geval=-1,
    aevalname="open",
    gevalnum=2,
    aevalcode="""
def main(_File, _Mode, _WriteThis=""):

    if _Mode == "rb":
        with open(str(_File), "rb") as f:
            return [rll_number(x) for x in f.read()]

    elif _Mode == "wb":
        with open(str(_File), "wb") as f:
            f.write(bytes(int(x) for x in _WriteThis))

    elif _Mode == "wb+":
        with open(str(_File), "ab") as f:
            f.write(bytes(int(x) for x in _WriteThis))

    elif _Mode == "r":
        return rll_string(open(str(_File), "r", encoding="utf-8").read())

    elif _Mode == "w":
        open(str(_File), "w", encoding="utf-8").write(str(_WriteThis))

    elif _Mode == "w+":
        open(str(_File), "a", encoding="utf-8").write(str(_WriteThis))

    else:
        raise ValueError("Must have exactly one of read/write/append mode and at most one plus")
"""
),

"malloc": Command(
    geval=1,
    aevalname="malloc",
    gevalnum=1,
    aevalcode="""
def main(bar):
    var = str(bar)
    if var in _vm.builtin_globals:
        raise TypeError("Builtin variables are not modificable")
    _vm.rll_eval(var) # si la variable no existe, esto lanzara un error
    _vm.globals[var] = rll_malloc(_vm.globals[var].__data__)
"""
),

"vars": Command(
    geval=0,
    aevalname="vars",
    aevalcode="""
def main():
    ret = {}
    for x in _vm.globals:
        ret[rll_string(x)] = _vm.globals[x]
    return rll_dict(ret)
"""
),

"funcs": Command(
    geval=0,
    aevalname="funcs",
    aevalcode="""
def main():
    ret = []
    for x in _vm.locals:
        ret.append(rll_string(str(x)))
    return rll_array(ret)
"""
),

# internos

"__ioos.os_call": Command(
    geval=-1,
    aevalname="__ioos.os_call",
    gevalnum=1,
    aevalcode="""
def main(__IoCode):
    import os
    return rll_number(
        os.system(str(__IoCode))
    )
"""
),

"__iorl.get_modules": Command(
    geval=0,
    aevalname="__iorl.get_modules",
    aevalcode="""
def main():
    return rll_array(
        rll_string(str(i)) for i in _vm.imports
    )
"""
),

"__iorl.get_ast": Command(
    geval=0,
    aevalname="__iorl.get_ast",
    aevalcode="""
def main():
    return rll_string(str(_vm.code))
"""
),

"__iowr.delete_humans": Command(
    geval=0,
    aevalname="__iowr.delete_humans",
    aevalcode="""
def main(*args):
    import time
    import random
    print("Killing humanity...")
    u = random.randint(1, 100)
    for n in range(0, u):
        print(f"    {n}%")
        time.sleep(1)
    raise  PermissionError("Activate God-Mode to complete this action.")
"""
),

}