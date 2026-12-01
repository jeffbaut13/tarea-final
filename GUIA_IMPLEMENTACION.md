# Declaración de uso de inteligencia artificial

## Identificación del proyecto
* **Proyecto:** Cazador de Contraseñas
* **Curso:** Programación (213023)
* **Estudiante:** Jefersson Andres Bautista Vega

## Propósito y alcance del uso
Durante el desarrollo de este proyecto utilicé un asistente de inteligencia artificial (GitHub Copilot / modelos de lenguaje) como herramienta de apoyo técnico para estructurar, depurar y refinar el código en Python. Definí desde el inicio los requisitos funcionales de la guía de aprendizaje, establecí la arquitectura orientada a objetos, supervisé cada iteración y asumí la responsabilidad total sobre la validación y sustentación del producto final.

## Usos específicos en el desarrollo
Empleé la herramienta de asistencia para las siguientes tareas puntuales:

* **Estructuración POO:** Apoyo en la implementación de la jerarquía de clases (`Contrasena`, `Cofre` y sus subclases, y `JuegoCazador`), aplicando abstracción, encapsulamiento, herencia, polimorfismo, sobrecarga y excepciones personalizadas.
* **Ajuste de reglas y balanceo:** Implementación de la generación aleatoria equilibrada en `Contrasena.generar()` (80 % de intentos válidos garantizando las cuatro categorías de caracteres sin repetición y 20 % con reemplazo aleatorio para conservar la activación real de `ContrasenaInvalidaError` y el `CofreMaldito`) y asignación aleatoria de cofres positivos (`Común`, `Raro` y `Legendario`) en `JuegoCazador`.
* **Interfaz y compatibilidad:** Construcción de la interfaz gráfica monocromática en `Tkinter` con ventanas modales personalizadas (`ModalPersonalizado`) y respaldo de ejecución en modo consola.
* **Depuración y pruebas:** Verificación de sintaxis, cumplimiento de estilo PEP 8 y ejecución de pruebas controladas sobre entradas no numéricas, longitudes fuera de rango (8 a 20 caracteres) y actualización del puntaje acumulado.

## Verificación y autoría
Ningún fragmento sugerido por la inteligencia artificial fue incorporado sin revisión previa. Verifiqué personalmente la lógica de negocio, ejecuté las pruebas funcionales tanto en interfaz gráfica como en consola y comprobé el cumplimiento de cada criterio de la guía de aprendizaje y de la retroalimentación docente. Comprendo a cabalidad el funcionamiento de cada clase y método implementado para su sustentación en el video.
