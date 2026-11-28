# Documentacion del manifiesto

El manifiesto contiene configuarcion basica de RLL, contiene dos claves esenciales, no es obligatorio
tenerlo pero no tenerlo afecta cosas como por ejemplo:

* No se podra localizar la stdlib y el comando import no funcionara
* La repl nunca se iniciara cuando RLL se ejecuta sin argumentos

Las claves esenciales son:

| Clave   | Descripcion                                          | Valor(defecto) |
|---------|------------------------------------------------------|----------------|
| stdlib  | Ruta de la stdlib                                    | ´/Lib          |
| replab  | Iniciar la repl cuando RLL se ejecuta sin argumentos | true           |

Recuerda:

* El caracter ´ lo reemplaza por otra cosa dependiendo del contexto
