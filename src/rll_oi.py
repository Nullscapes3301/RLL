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


import sys
import copy
import os
import rll_vars as rll_vars
from lexer import lexer
from parser import parser
from rll_commands import __set__,__unset__,commands,DllCommand
from rll_types import *
from ctypes import CDLL, c_char_p
import json

__all__ = ["RllOi"]

def colored():
    from rll_types import clr
    clr.reset = "\033[0m"
    clr.negro = "\033[1;90m"
    clr.rojo = "\033[1;91m"
    clr.verde = "\033[1;92m"
    clr.amarillo = "\033[1;93m"
    clr.azul = "\033[1;94m"
    clr.magenta = "\033[1;95m"
    clr.cyan = "\033[1;96m"
    clr.blanco = "\033[1;97m"
    clr.negrita = "\033[1m"
    clr.cursiva = "\033[3m"
    clr.subrayado = "\033[4m"

def uncolor():
    from rll_types import clr
    clr.negro = clr.reset
    clr.rojo = clr.reset
    clr.verde = clr.reset
    clr.amarillo = clr.reset
    clr.azul = clr.reset
    clr.magenta = clr.reset
    clr.cyan = clr.reset
    clr.blanco = clr.reset
    clr.negrita = clr.reset
    clr.cursiva = clr.reset
    clr.subrayado = clr.reset

class FormatError(Exception):pass

class RllOi: # RLL Official Interpreter
    def __init__(
            self,
            prompt="(pass)",
            file="<¿?>",
            abspath=True,
            warn=True,
            rr=False,
            vanilla=True,
            rec=False
    ):
        self.rec = rec
        self.prompt = prompt
        self.raiseerr = rr
        self.vanilla = vanilla
        from rll_bi_lib import bi_lib_list as bll
        self.bi_lib_list = bll

        if abspath:
            self.file = os.path.abspath(file)
        else:
            self.file = file

        self.ofile = copy.deepcopy(self.file) # original file
  
        self.selffile = os.path.join(os.path.abspath(__file__))
        self.selfdir  = os.path.dirname(self.selffile)
        self.manifest_path = os.path.join(os.path.dirname(self.selffile),"manifest.json")

        try:
            with open(self.manifest_path, "r", encoding="utf-8") as f:
                self.manifest = Manifest(json.loads(f.read()))
        except (FileNotFoundError, json.JSONDecodeError):
            if warn: print(f"{clr.rojo}Warning: ¡RLL is running without manifest!{clr.reset}")
            class Umanifest:
                def __getitem__(tmp, key):
                    raise RuntimeError("Cannot read manifest")
                def __delitem__(self, key):
                    raise RuntimeError("Cannot read manifest")
                def __setitem__(tmp, key, value):
                    raise RuntimeError("Cannot read manifest")
                def __getattr__(tmp, key):
                    raise RuntimeError("Cannot read manifest")
            self.manifest = Umanifest()
            self.manifest_path = None

        if isinstance(self.manifest, dict):
            self.manifest = Manifest(**self.manifest)

        self.actual = None
        """
        actual es la ultima instruccion evaluada
        """
        self.locals = copy.deepcopy(commands)
        """
        locals contiene los comandos, no algo como variables locales
        """
        self.globals = copy.deepcopy(rll_vars.vars)
        """
        globals contiene las variables globales del interprete
        """

        self.focus = os.path.dirname(os.path.abspath(self.file)) if self.file else os.getcwd()
        """
        focus contiene la carpeta desde la que un modulo puede incluir desde rutas relativas
        (se edita en (include) )
        """

        self.builtin_locals = copy.deepcopy(self.locals)
        self.builtin_globals = copy.deepcopy(self.globals)

        self.imports = []
        """
        imports son los modulos importados para evitar abrir uno dos veces
        """

        try:
            self.stdlib_path = self.manifest.stdlib.replace("´", self.selfdir)
        except (RuntimeError, AttributeError):
            self.stdlib_path = None
        else:
            self.globals["stdlib_path"] = rll_string(self.stdlib_path)
        self.globals["__file__"] = rll_string(str(self.file))

        self.parser = parser
        self.lexer = lexer

        self.license = f"""\
MIT License

Rock Like Lisp Programming Language v {self.globals["__version__"]}
Copyright (c) 2026 Nullscapes

Repository: {clr.cyan}https://github.com/Nullscapes3301/RLL/{clr.reset}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

{clr.negrita}THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.{clr.reset}\
"""
        
        os.environ["RLL_INJECTION"] = "1"
        os.environ["RLL_VERSION"]   = str(self.globals["__version__"])

    def __call__(self):
        exit_code = 0
        self.actual = "<root>"

        __set__(self)
        getvm(self)

        class NoneError(BrokenPipeError): pass  # Error imposible de obtener hecho para que se
                                                # pueda aislar la ejecucion sin quitar el try.
                                                # Hereda especificamente BrokenPipeError porque
                                                # es una excepcion muy poco comun.

        try:
            global a
            if self.vanilla:
                self.prompt = f'(import "vanilla") {self.prompt}'
            self.l = self.lexer(self.prompt)
            self.code = self.parser(self.l)
            for a in self.code:
                self.rll_eval(a)
                self.actual = "<root>"
        except SystemExit:
            raise
        except BaseException as err: # **NO PONER EXCEPTION, DEJAR BASEEXCEPTION**
            if self.raiseerr:
                raise
            msg = type(err).__name__
            if isinstance(err, RllErrorMsg):
                msg = "Raised error"
            if self.actual != "<root>":
                act = f"\n\n{clr.verde}At place:{clr.reset}\n    {clr.rojo}{self.actual}"

                son = "~"
                rs = False
                for char in self.actual[1:]:
                    if char == ")":
                        son += "~"
                        break
                    elif char == " ":
                        rs = True
                    son += "~" if rs else "^"

                act += f"\n    {clr.rojo}{son}{clr.reset}"
            else:
                act=""
            print(f"""\
{clr.rojo}Fatal Error:{clr.reset}
    {msg}

{clr.amarillo}Error message:{clr.reset}
    {err}\
{act}\
""", file=sys.stderr)
            exit_code =  1
        finally:
            __unset__(self)
            notvm()

        if self.rec:
            return exit_code
        sys.exit(exit_code)

    def rllify(self, typed):
        if isinstance(typed, RllType):
            return typed
        elif isinstance(typed, str):
            return rll_string(typed)
        elif isinstance(typed, (int, float, Decimal) ):
            return rll_number(Decimal(str(typed)))
        elif isinstance(typed, dict):
            ret = {}
            for key in typed:
                ret[self.rllify(key)] = self.rllify(typed[key])
            return rll_dict(ret)
        elif isinstance(typed, (list, tuple)):
            son = []
            for elem in typed:
                son.append(self.rllify(elem))
            return rll_array(son)
        else:
            return rll_number(0)

    def rllyfi(self, typed):
        if not hasattr(typed, "__pypy__"):
            return typed
        return typed.__pypy__()

    def rll_include(self, _ModuleName):
        # stdlib_path no se usa aqui, se usa dentro del comando import
        #  que incluye archivos desde la stdlib.
        _ModuleName = str(_ModuleName)
        if _ModuleName in self.imports:
            return

        if _ModuleName in self.bi_lib_list:
            self.bi_lib_list[_ModuleName](self)
            self.imports.append(_ModuleName)
            return

        module_path = _ModuleName
        stdlib_path = self.stdlib_path
        if stdlib_path is not None:
            stdlib_path = os.path.abspath(stdlib_path)
        if not os.path.isabs(module_path):
            external_path = os.path.abspath(
                os.path.join(self.focus, module_path)
            )
        else:
            external_path = os.path.abspath(module_path)
        module_path = external_path
        if os.path.isdir(module_path):
            old = module_path
            module_path = os.path.join(
                module_path,
                "__init__.rkll"
            )
            if (not os.path.exists(module_path)) and os.path.exists(old):
                return
            del old
        elif not module_path.endswith((".rkll", ".rdll")):
            old = module_path
            if os.path.isfile(old + ".rkll"):
                module_path = old + ".rkll"
            elif os.path.isfile(old + ".rdll"):
                module_path = old + ".rdll"
        if not os.path.isfile(module_path):
            nn = os.path.basename(_ModuleName)
            for ext in (".rkll", ".rdll"):
                if nn.endswith(ext):
                    nn = nn[:-len(ext)]
                    break
            raise ModuleNotFoundError(
                f"No module named '{nn}'"
            )
        if module_path.endswith(".rkll"):
            with open(module_path, encoding="utf-8") as file:
                rll_code = file.read()
        else:
            rll_code = None
        _ModuleName = module_path

        self.imports.append(_ModuleName)
        if rll_code is None:
            dll = CDLL(_ModuleName)
            funcs = (c_char_p * 256).in_dll(dll, "_rll_funcs")
            for func in funcs:
                if func is None:
                    break
                func = func.decode()
                self.locals[func] = DllCommand(getattr(dll, func))
        else:
            l = self.lexer(rll_code)
            code = self.parser(l)

            self.globals["__imod__"] = rll_number( int( self.globals["__imod__"]) + 1 )
            oldf = self.file
            self.file = os.path.abspath(_ModuleName)
            self.globals["__file__"] = rll_string(self.file)

            try:
                for p in code:
                    self.rll_eval(p)
            except:
                self.imports.pop()
                raise
            finally:
                self.globals["__imod__"] = rll_number( int(self.globals["__imod__"]) - 1 )
                self.file = oldf
                self.globals["__file__"] = rll_string(self.file)

    def rll_eval(self, code):
        """
        rll_eval es por lejos la funcion mas importante de RLL,
        permite evaluar y ejecutar codigo **YA PARSEADO**, funciona de la siguiente manera:
        Si recibe una lista:
            lee el primer elemento y lo ejecuta de locals pasandole los argumentos que le siguen,
            si la funcion es codigo RLL, no pasa nada porque la funcion se ocupara
        Si recibe un RllType:
            Retorna el RllType
        Si no:
            Levanta ValueError
        """
        if isinstance(code, list):
            opcode = code[0]
            args = code[1:]

            if opcode == "progn":
                tungs = ""
                if len(args) > 0:
                    tungs = "..."
                old = self.actual # En caso de un error en el comando, que no se restaure
                self.actual = f"{{{tungs}}}"
            else:
                tungs = ""
                if len(args) > 0:
                    tungs = " ..."
                old = self.actual # En caso de un error en el comando, que no se restaure
                self.actual = f"({opcode}{tungs})"

            # Manejar los bloques de comandos(el parser les pone como progn)
            if opcode == "progn":
                ret = rll_number(0)
                for i in args:
                    # Manejar el comando return que no esta puesto dentro de locals porque es exclusivo
                    # de ciertas funciones
                    if isinstance(i, list) and (i[0] == "return" or i[0] == "break"):
                        try:
                            if i[0] == "return":
                                ret = self.rll_eval(i[1])
                                # Ese continue es muy intencional, fue puesto con la intencion de que return
                                # en los arreglos de comandos NO TERMINEN AUTOMATICAMENTE EL ARREGLO, es un
                                # comportamiento completamente intencional y documentado. No corresponde a
                                # ningun error
                                continue
                            if i[0] == "break":
                                if bool(self.rll_eval(i[1])):
                                    self.actual = old
                                    return ret
                                continue # Quitarlo provocara NameError
                        except IndexError:
                            args = i[1:]
                            if len(args) == 1:
                                s = ""
                            else:
                                s = "s"
                            raise ArgumentsFault(f"Function {i[0]} got {len(args)} argument{s}, expected 1")

                    self.rll_eval(i)

                self.actual = old
                return ret

            if opcode not in self.locals:
                self.actual = old
                raise NameError(f"name '{opcode}' is not defined")

            ret = self.locals[opcode](*args)
            self.actual = old
            return ret

        elif isinstance(code, RllType):
            if isinstance(code, rll_malloc):
                raise ValueError("You cannot accede to the value of a malloced variable")
            return code

        elif code in self.globals:
            val = self.globals[code]
            if isinstance(val, rll_malloc):
                raise ValueError("You cannot accede to the value of a malloced variable")
            return val

        else:
            raise NameError(f"name '{code}' is not defined")

if __name__ == "__main__":
    print("RLL Interpreter musn't be run directly, use the rll command instead.")
    sys.exit(1)