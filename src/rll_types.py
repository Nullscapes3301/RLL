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

_vm = None

def getvm(vm):
    global _vm
    _vm = vm

def notvm():
    global _vm
    _vm = None

from decimal import Decimal, DivisionByZero

class BaseRllObj:pass

class RllErrorMsg(Exception):pass
class ArgumentsFault(Exception):pass

class clr:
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

class Manifest(BaseRllObj):
    def __init__(self, man):
        self.__dict__.update(man)
    def __getitem__(self, key):
        return getattr(self, str(key))
    def keys(self):
        return self.__dict__.keys()
    def __setitem__(self, key, value):
        setattr(self, str(key), value)
    def __delitem__(self, key):
        del self.__dict__[key]
    def __iter__(self):
        # Advertencia: no poner
        # return iter(self)
        # xd
        return iter(self.__dict__)

class RllType(BaseRllObj):
    def __init__(self, name, rdata):
    
        self.__types__ = [
            str,
            list,
            dict,
            Decimal
        ]

        if isinstance(rdata, RllType):
            rdata = rdata.__data__

        if type(rdata) not in self.__types__:
            raise ValueError(f"Invalid data type included at a RllType, expected {str} or {list} or {Decimal} or {dict}, {type(rdata)} founded")

        self.__data__ = rdata
        self.__name__ = name

    def __repr__(self):
        return repr(self.__data__)
    
    def __str__(self):
        return repr(self)

    def __int__(self):
        return int(self.__data__)

    def __len__(self):
        return len(self.__data__)

    def __bool__(self):
        dat = self.__data__
        if dat == "":
            return False
        elif dat == []:
            return False
        elif dat == Decimal("0"):
            return False
        elif dat == {}:
            return False
        else:
            return True
    
    def __getitem__(self, index):
        if isinstance(self.__data__, dict):
            return self.__data__[index]
        else:
            if index > 0:
                return self.__data__[int(index)-1]
            elif index == 0:
                raise IndexError("Invalid index: 0 (if you are trying to get the first element use 1 instead of 0)")
            else:
                return self.__data__[int(index)]

    def __setitem__(self, key, value):
        if isinstance(self.__data__, dict):
            k = key
        else:
            key = int(key)
            if key > 0:
                k = int(key)-1
            elif key == 0:
                raise IndexError("Invalid index: 0 (if you are trying to get the first element use 1 instead of 0)")
            else:
                k = int(key)
        self.__data__[k] = value

    def __delitem__(self, key):
        if isinstance(self.__data__, dict):
            k = key
        else:
            key = int(key)
            if key > 0:
                k = int(key)-1
            elif key == 0:
                raise IndexError("Invalid index: 0 (if you are trying to get the first element use 1 instead of 0)")
            else:
                k = int(key)
        del self.__data__[k]

    def __iter__(self):
        return iter(self.__data__)

    def __eq__(self, unself):
        return self.__data__ == unself

    def __ne__(self, unself):
        return self.__data__ != unself

    def __lt__(self, unself):
        return self.__data__ < unself

    def __le__(self, unself):
        return self.__data__ <= unself

    def __gt__(self, unself):
        return self.__data__ > unself

    def __ge__(self, unself):
        return self.__data__ >= unself


    def __add__(self, unself):
        return self.__data__ + unself

    def __sub__(self, unself):
            return self.__data__ - unself

    def __mul__(self, unself):
            return self.__data__ * unself

    def __pow__(self, unself):
        return self.__data__ ** unself

    def __truediv__(self, unself):
            return Decimal(self.__data__ / unself)

    def __floordiv__(self, unself):
            return int(self.__data__ // unself)

    def __mod__(self, unself):
            return self.__data__ % unself

    def __hash__(self):
        try:
            return hash(self.__data__)
        except TypeError:
            raise TypeError(f"cannot use {self.__name__} as a dict key")

class rll_array(RllType):
    def __init__(self, data):
        super().__init__("array", data)
    def __repr__(self):
        if self.__data__ == []:
            return "[]"     # Se pone explicitamente para evitar que ante un array vacio quite el
                            # ultimo caracter que es "[" y termine mostrando unicamente "]"
        ret = "["
        for x in self.__data__:
            ret += (repr(x) + " ")
        ret = ret[:-1] # quitar el espacio que sobra
        ret += "]"
        return ret
    def __pypy__(self):
        ret = []
        for elem in self.__data__:
            ret.append(
                _vm.rllyfi(elem)
            )
        return ret
class rll_string(RllType):
    def __init__(self, data):
        super().__init__("string", data)
    def __mul__(self, unself):
        return rll_string(self.__data__ * int(unself))
    def __str__(self):
        return self.__data__
    def __repr__(self):
        return f'"{self.__data__}"'
    def __pypy__(self):
        return self.__data__
class rll_number(RllType):
    def __init__(self, rdata):
        if isinstance(rdata, bool):
            rdata = int(rdata)
        super().__init__("number", Decimal(str(rdata)))
    def __repr__(self):
        return str(self.__data__)
    def __iter__(self):
        return iter(str(self.__data__))
    def __pypy__(self):
        try:
            return int(self.__data__)
        except:
            return float(str(self.__data__))
class rll_dict(RllType):
    def __init__(self, data):
        super().__init__("dict", data)
    def __repr__(self):
        ret = "(dict "
        for x in self.__data__.keys():
            ret += ("(" + repr(x) + " " + repr(self.__data__[x]) + ")" + " ")
        ret = ret[:-1] # quitar el espacio extra
        ret += ")"
        return ret
    def __pypy__(self):
        ret = {}
        for key in self.__data__:
            ret[
                _vm.rllyfi(key)
            ] = _vm.rllyfi(
                self.__data__[key]
            )
        return ret
class rll_malloc(RllType):
    def __init__(self, data):
        super().__init__("malloced", data)
