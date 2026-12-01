# Tratamiento basico de listas

## getelem

`getelem` funciona solo con listas, dicts y strings, sirve para obtener en los datos a partir de indices en base 1, recibe dos argumentos, un numero de indice y un tipo permitido.

```rll
(print (getelem 2 (list 10 20 30) ) )
```

salida:

```text
20
```

```rll
(set "test"
    (dict
        ("a" 1)
        ("b" 2)
    )
)
(print (getelem "a" test ) )
```

salida:

```text
1
```

## setelem

Funciona igual que `getelem` solo que este recibe un tercer argumento como el nuevo valor del indice

## delelem

Recibe un indice o clave y junto con el objeto que se quiere mutar. Por ejemplo

```rll
(set "x" [1 2 3] )
(print x)
(delelem 1 x)
(print x)
```

imprime

```text
[1 2 3]
[2 3]
```

Pero ojo, no retorna el valor

## append

recibe dos argumentos, un dato para añadir *al final de la lista* y la lista. Este comando retorna la lista con el nuevo valor ademas de modificar la lista original, por ejemplo

```rll
(set "x" (list 10 20 30) )
(print (append 40 x) )
(print x)
```

salida:

```text
[10 20 30 40]
[10 20 30 40]
```

## pop

funciona practicamente igual que el pop de python, recibe un unico argumento que es una lista, le quita y retorna el ultimo elemento, por ejemplo:

```rll
(set "x" (list 1 2 3) )
(print x)
(print (pop x) )
(print x)
```

salida:

```rll
[1 2 3]
3
[1 2]
```

## map

Recibe como primer argumento una lista y como segundo en texto el nombre de la funcion a aplicar,
en cada elemento ejecuta la funcion y le pasa ese unico argumento, añade el resultado al array que
va a devolver, por ejemplo

```rll
(func "test" ["num"]
    (+ num 1)
)

(set "x"
    [
        2
        7
        3
        5743
        57
        456
        23
        46
        32
        2346
        324
        6324
        324
        2346
        3415
    ]
)

(set "k"
    (map x "test")
)

(print
"Original: " x "
Mapped: " k
)
```

Imprimira:

```text
Original: [2 7 3 5743 57 456 23 46 32 2346 324 6324 324 2346 3415]
Mapped: [3 8 4 5744 58 457 24 47 33 2347 325 6325 325 2347 3416]
```

Pero si la funcion no existe **Y** *la lista esta vacia*, retornara una lista vacia

## any

Recibe una lista, itera en todos sus elementos y si al menos uno es verdadero, retorna 1

## all

Recibe una lista, itera en todos sus elementos y si al menos uno es falso, returna 0
