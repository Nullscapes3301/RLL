# Manejo de errores

## raise

Recibe un unico argumento que es el mensaje para enviar como mensaje de error, por ejemplo

```rll
(if (== "array" (type algo ) ) (pass) (raise "Tipo no soportado") )
```

## try

Recibe tres argumentos, el codigo a intentar, el nombre de la variable donde se guardaran dos datos
del error, el primer elemento es el nombre del error, y el segundo su mensaje.
Va a retornar el resultado del bloque que se termino ejecutando, por ejemplo

```rll
(try (pritn) "e"
    { (print "Error: " (getelem 1 e)) (print "Message: " (getelem 2 e)) }
)
```

Va a imprimir

```text
Error: NameError
Message: name 'pritn' is not defined
```
