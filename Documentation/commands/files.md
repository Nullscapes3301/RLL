# Relacionados con archivos

## open

`open` recibe dos argumentos obligatorios y uno opcional, el primer argumento es la ruta del archivo a abrir, el segundo es el modo y el tercero el texto a escribir en caso de que el modo sea de escritura.

| Modo | Tipo    | Descripcion                               |
|------|---------|-------------------------------------------|
| r    | Read    | Retorna el contenido del archivo          |
| w    | Write   | Escribe el contenido del tercer argumento |
| w+   | Write   | Añade el contenido al final del archivo   |

Si el modo es tipo

```regex
[rw]b\+?
```

Significa que en vez de retornar o escribir texto normal, retornara o escribira un array con numeros que
corresponden a un byte de texto, osea, binario.
Sin la b el archivo siempre se escribira/leera en utf-8.

Advertencia: abre en codificacion utf-8 cosa que es incambiable
