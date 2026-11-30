# Cazador de Contraseñas

Juego en Python que genera contraseñas aleatorias, valida sus reglas y asigna
puntos según el cofre obtenido. Si la contraseña no cumple las reglas, se abre
un Cofre Maldito y se descuentan puntos.

## Requisitos

- Python 3.10 o posterior.
- Tkinter para ejecutar la interfaz gráfica. Si Tkinter no está disponible, el
  programa se ejecuta en modo consola.

## Clonar el proyecto por SSH

La clave SSH pública de tu cuenta de GitHub debe estar configurada en GitHub.
Luego, ejecuta:

```bash
git clone git@github.com:jeffbaut13/tarea-final.git
cd tarea-final
```

## Iniciar el juego

Desde la carpeta del proyecto, ejecuta:

```bash
python3 cazador_contrasenas.py
```

En Windows también puedes usar:

```powershell
py cazador_contrasenas.py
```

Cuando Tkinter está instalado, se abre la interfaz gráfica. Si Python muestra
un error relacionado con `_tkinter`, esa instalación no incluye Tkinter y el
programa utiliza automáticamente el modo consola. Para usar la ventana gráfica,
instala o selecciona una distribución de Python que incluya Tkinter.
