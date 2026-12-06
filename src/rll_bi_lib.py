def _pytypes(vm):
    vm.globals["pytypes.pybuiltins.types.singletons.None"] = None
    vm.globals["pytypes.pybuiltins.types.singletons.True"] = True
    vm.globals["pytypes.pybuiltins.types.singletons.False"] = False
    vm.locals["pytypes.pybuiltins.types.classes.set"] = set
    vm.locals["pytypes.pybuiltins.types.classes.tuple"] = tuple

bi_lib_list = {
    "pytypes": _pytypes
}