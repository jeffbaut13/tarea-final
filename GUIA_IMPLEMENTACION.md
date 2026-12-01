# Declaración de uso de inteligencia artificial

## Proyecto

**Cazador de Contraseñas**  
Curso: Programación  
Estudiante: Jeffersson Andres Bautista Vega

## Herramienta y propósito de uso

Durante el desarrollo se utilizó un asistente de inteligencia artificial como
apoyo técnico para implementar, revisar y corregir el programa. Su participación
no se limitó a una auditoría final: también propuso y produjo cambios de código
a partir de los requisitos y las decisiones indicadas por el estudiante.

El estudiante definió el objetivo del proyecto, comunicó los requisitos
académicos y funcionales, tomó las decisiones sobre el comportamiento esperado,
revisó las propuestas, solicitó ajustes y mantuvo la responsabilidad sobre la
revisión y entrega del trabajo.

## Usos concretos

La herramienta se utilizó para:

- Apoyar la estructuración e implementación en Python de las clases, reglas del
  juego, validaciones, excepciones, cofres, acumulación de puntos e interfaz.
- Analizar observaciones recibidas sobre la generación de contraseñas, la
  frecuencia del Cofre Maldito, la asignación de cofres y el balance del puntaje.
- Modificar la generación para que el 80 % de los intentos construya una
  contraseña que cumple las reglas y el 20 % restante conserve generación
  aleatoria con reemplazo, permitiendo resultados inválidos.
- Cambiar la selección del cofre positivo para que cada contraseña válida pueda
  abrir al azar un cofre Común (+10), Raro (+25) o Legendario (+50), sin que la
  longitud determine el premio.
- Revisar errores de ejecución y compatibilidad, entre ellos la ausencia de
  Tkinter en una instalación de Python, y apoyar la conservación del modo
  consola alternativo.
- Ejecutar comprobaciones de sintaxis, diagnósticos estáticos y pruebas
  controladas de las ramas válidas e inválidas, los cofres y la actualización
  del puntaje.

## Supervisión y verificación

La inteligencia artificial se usó como asistente de programación y auditoría
iterativa; sus propuestas no se consideraron correctas de manera automática.
El estudiante indicó los cambios deseados y revisó el comportamiento solicitado
frente a la guía académica y la retroalimentación docente. Las decisiones
funcionales —incluida la probabilidad 80/20 y la asignación aleatoria de cofres
positivos— se incorporaron tras ser solicitadas y confirmadas por el estudiante.

Las pruebas técnicas reportadas se ejecutaron con generación determinista
controlada para verificar los dos caminos de generación, validación en
longitudes de 8 a 20, resultados de cofres y puntajes. No se realizó una nueva
comprobación visual de la interfaz gráfica en esa verificación.

El estudiante conserva la responsabilidad de comprender, revisar, explicar y
presentar el código y sus resultados.
