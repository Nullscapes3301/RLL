# RLL syntax

La sintaxis de RLL es algo diferente a Lisp o lenguajes tipo lisp, RLL.

## LLamadas a funciones

Llamar a una funcion es tan simple como en Lisp, se hace asi:

```rll
(funcion argumento1 argumento2 argumento3)
```

El texto justo atras del parentesis izquierdo representa el nombre de la funcion, lo demas representa los argumentos que se le pasan a la funcion, hay funciones que pueden recibir una cantidad infinita de argumentos(como por ejemplo `print`) o otras reciben una cantidad limitada(como por ejemplo `type`).

No todas las funciones ejecutan automaticamente todos los argumentos, por ejemplo `if` evalua la condicion antes de ejecutar cualquier de sus dos argumentos.

## Tipos de datos

RLL solo acepta cinco tipos de datos:

* String
* Number
* Array
* Dict

Para los detalles sobre los tipos consulte /Documentation/types/

## Arreglos de comandos

Los arreglos de comandos son sintaxis exclusiva de RLL que corresponde a una coleccion de comandos que se ejecutan uno tras otro.

Se representa con las llaves {}.

Es especialmente util con comandos como if porque al evaluarlos se ejecutan varios, en cambio poner un solo comando, obiamente, no va a ejecutar varios comandos.

```rll
(if (== errorlevel 1) (pass) { (print "Ha ocurrido un error, cerrando programa") (exit 1) } )
```

El if va a evaluar esa expresion de arreglo de comandos y los ejecutara en orden, en cambio si se pusieran como argumentos fuera del arreglo daria error.
Por defecto los arreglos retornan 0 pero si quieres que retorne algo se usa el comando `return` que solo existe dentro de estos arreglos para que retornen algo.
Peeeeeeero no el return solo puede estar en la raiz del arreglo, si esta por ejemplo dentro de un `if` te va a dar error.
`return` no detiene la ejecucion del array, solo actualiza el valor a retornar, si quiere detener el array se usa `break` directamente en la raiz, `break` acepta un unico argumento que usara de condicional para saber si terminar el arreglo o no.

## Comentarios

Los comentarios son como en Lisp, son de una sola linea y usan el simbolo ;, por ejemplo:

```rll
(func "semisuma" ["a" "b"] (/ (+ a b)  2 ) ) ; crear funcion
(print (semisuma 1 1) ) ; llamarla
```

## Funciones del usuario

El usuario puede crear funciones personalizadas con el comando `func`, su sintaxis es la siguiente:

```ej-lispl
(func "nombre_de_la_funcion" ["argumento1" "argumento2"] { (print argumento1 ) } )
```

Despues de declararla se puede llamar, la lista representa los argumentos que recibe la funcion se tienen que especificar, no es posible hacer argumentos opcionales como en Python ni tampoco es posible no especificarlos como en, no se, no se me ocurren ejemplos, si no pones un argumento da error, si pasas de mas tambien da error. La funcion retorna lo que retorna el bloque de codigo de la funcion.
Ejemplo:

```rll
(func "saludar" ["nombre"] (print "Hola " nombre "!") )
(saludar "Antonio")
(func "semisuma" ["n1" "n2"] (/ (+ n1 n2) 2) )
(print (semisuma 10 20) )
(func "raise" ["error" "mensaje"] { (print error ": " mensaje) (exit 1) } )
(raise "NoneError" "No ha pasado nada")
```

Tambien es posible definir `macros` que devuelven un valor pero **no reciben argumentos**

```rll
(macro "saludar" (print "Hola mundo!") )
(saludar)
```

Que le pasa a las variables?
Todas las variables **creadas** adentro de una funcion programada en RLL van a ser borradas inmediatamente, y las que **ya existian** van a recuperar el valor que tenian antes de llamar a la funcion, pero entonces, como cambio un valor? mallocear, en RLL existe la funcion especial `malloc` que hace que una variable no recupere su valor original al salir de la funcion a cambio de no poder obtener su valor despues de mallocear.
Advertencia: **malloc no reserva memoria dinamica ni nada asi a diferencia de lo que podria sugerir el nombre**.
Despues de mallocear una variable NO SE PUEDE OBTENER SU VALOR, si tratas de acceder a una variable previamente malloceada el programa dara error.
Es perfectamente posible mallocear variables fuera de la funcion pero eso no lo considero buena idea y mucho menos buena practica, dentro de una funcion tiene sentido pero fuera de una haras que la variable sea inaccesible por todo el resto del codigo a menos que la des-mallocees.
Se puede des-mallocear una variable cambiando su valor con por ejemplo set, eso provocara que la variable obtenga un nuevo valor y vuelva a ser accesible pero deje de estar malloceada.
Por ejemplo:

```rll
(set "var" 0 )
(macro "f1" (set "var" 1) )
(macro "f2" { (set "var" 1) (malloc "var") } )
(f1)
(print var)
(f2)
(print var)
```

salida:

```text
0
1
```

Pero si quieres tener argumentos infinitos como los comandos builtin, en ves de declarar los argumentos 
con una lista.
Lo haces directamente con un string, al llamar a la funcion la variable con ese nombre recibira el valor
de una lista que contiene todos los argumentos dados, si no se otorgo ningun argumentos la lista estara
vacia.

```rll
(func "sum" "nums"
{
    (set "r" 0)
    (for "n" nums
        (set "r"
            (+ r n)
        )
    )
    (return r)
})
```
