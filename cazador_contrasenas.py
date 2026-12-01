"""Juego interactivo para generar y validar contraseñas aleatorias.

El jugador elige una longitud entre 8 y 20 caracteres. El programa equilibra la
generación para obtener contraseñas válidas en el 80 % de los intentos y
mantiene un 20 % de intentos aleatorios defectuosos. Las contraseñas válidas
cumplen las reglas de mayúsculas, minúsculas, dígitos, caracteres especiales y
ausencia de repeticiones, y abren al azar un cofre positivo (Común, Raro o
Legendario); las inválidas abren un Cofre Maldito y restan puntos. La aplicación
conserva el puntaje y el historial hasta que el jugador reinicia o sale.

La lógica del dominio está separada de la interfaz Tkinter. La arquitectura
orientada a objetos utiliza abstracción, encapsulamiento, herencia,
polimorfismo, sobrecarga y excepciones personalizadas.
"""

from __future__ import annotations

import random
import string
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from tkinter import Misc as TkMisc
    from tkinter import Frame as TkFrame
    from tkinter import StringVar as TkStringVar
    from tkinter import Widget as TkWidget
    from tkinter.ttk import Button as TtkButton
    from tkinter.ttk import Style as TtkStyle

try:
    import tkinter as tk
    from tkinter import ttk
except ImportError as error:
    TKINTER_DISPONIBLE = False
    ERROR_TKINTER = error

    class _TkinterNoDisponible:
        """Provee bases de clase para mantener disponible el modo consola."""

        Tk = object
        Toplevel = object

    tk = _TkinterNoDisponible()
    ttk = _TkinterNoDisponible()
else:
    TKINTER_DISPONIBLE = True
    ERROR_TKINTER = None


TOKENS_TEMA = {
    "bg_app": "#0A0A0B",
    "bg_surface": "#141416",
    "bg_elevated": "#1E1E22",
    "border": "#2D2D33",
    "border_focus": "#73737C",
    "text_primary": "#F4F4F5",
    "text_secondary": "#A1A1AA",
    "text_muted": "#71717A",
    "btn_primary_bg": "#E4E4E7",
    "btn_primary_fg": "#0A0A0B",
    "btn_primary_hover": "#FFFFFF",
    "btn_secondary_bg": "#27272A",
    "btn_secondary_fg": "#F4F4F5",
    "btn_secondary_hover": "#3F3F46",
    "row_even": "#141416",
    "row_odd": "#1A1A1E",
    "row_select": "#32323A",
}


# EXCEPCIÓN PERSONALIZADA / "HERENCIA"
class ErrorJuegoCazador(Exception):
    """Clase base para las excepciones propias del dominio del juego.

    Args:
        mensaje: Descripción del error que se mostrará al usuario.

    Returns:
        None.

    Raises:
        None.

    Returns:
        None.
    """


class DatoNoNumericoError(ErrorJuegoCazador):
    """Indica que la longitud ingresada no es un número entero válido.

    Args:
        mensaje: Explicación del formato entero y rango permitido.

    Returns:
        None.

    Raises:
        None.
    """

    def __init__(self, mensaje: str) -> None:
        """Inicializa el error asociado a un dato no numérico.

        Args:
            mensaje: Explicación del formato entero y rango permitido.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(mensaje)


class LongitudInvalidaError(ErrorJuegoCazador):
    """Indica que una longitud entera está fuera del rango permitido.

    Args:
        mensaje: Explicación del valor recibido y el rango permitido.

    Returns:
        None.

    Raises:
        None.
    """

    def __init__(self, mensaje: str) -> None:
        """Inicializa el error asociado a una longitud fuera de rango.

        Args:
            mensaje: Explicación del valor recibido y el rango permitido.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(mensaje)


class ContrasenaInvalidaError(ErrorJuegoCazador):
    """Describe una contraseña generada que incumple reglas de validación.

    Attributes:
        mensaje: Resumen de las reglas incumplidas.
        contrasena: Texto generado que no superó la validación.
        reglas_incumplidas: Lista con el detalle de cada incumplimiento.

    Args:
        mensaje: Resumen de las reglas incumplidas.
        contrasena: Texto generado que no superó la validación.
        reglas_incumplidas: Detalle de cada regla incumplida.

    Returns:
        None.

    Raises:
        None.
    """

    def __init__(
        self,
        mensaje: str,
        contrasena: str,
        reglas_incumplidas: list[str],
    ) -> None:
        """Inicializa el error y conserva los datos de validación.

        Args:
            mensaje: Resumen de las reglas incumplidas.
            contrasena: Texto generado que no superó la validación.
            reglas_incumplidas: Detalle de cada regla incumplida.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.contrasena = contrasena
        self.reglas_incumplidas = list(reglas_incumplidas)


# ENCAPSULAMIENTO
class Contrasena:
    """Genera y valida una contraseña usando el alfabeto establecido.

    Attributes:
        LONGITUD_MINIMA: Menor longitud aceptada para una contraseña.
        LONGITUD_MAXIMA: Mayor longitud aceptada para una contraseña.
        CARACTERES_ESPECIALES: Los 17 símbolos definidos en la guía académica.
        ALFABETO: Letras, dígitos y símbolos disponibles para la generación.

    Args:
        longitud: Longitud inicial opcional para la contraseña.

    Returns:
        None.

    Raises:
        LongitudInvalidaError: Si la longitud no está entre 8 y 20.
    """

    LONGITUD_MINIMA = 8
    LONGITUD_MAXIMA = 20
    PROBABILIDAD_VALIDA = 0.80
    CARACTERES_ESPECIALES = "¿¡?=)(/¨*+-%&$#!."
    ALFABETO = (
        string.ascii_uppercase
        + string.ascii_lowercase
        + string.digits
        + CARACTERES_ESPECIALES
    )

    def __init__(self, longitud: int = LONGITUD_MINIMA) -> None:
        """Crea una contraseña vacía con una longitud inicial validada.

        Args:
            longitud: Número de caracteres entre 8 y 20.

        Returns:
            None.

        Raises:
            LongitudInvalidaError: Si la longitud no es un entero entre 8 y 20.
        """
        self.__validar_longitud(longitud)
        self.__longitud: int = longitud
        self.__texto: str = ""

    @property
    def longitud(self) -> int:
        """Devuelve la longitud configurada para la contraseña.

        Args:
            None.

        Returns:
            Longitud como entero.

        Raises:
            None.
        """
        return self.__longitud

    @property
    def texto(self) -> str:
        """Devuelve el texto generado para esta contraseña.

        Args:
            None.

        Returns:
            Contraseña generada, o una cadena vacía antes de generarla.

        Raises:
            None.
        """
        return self.__texto

    def __validar_longitud(self, longitud: int) -> None:
        """Comprueba que la longitud sea un entero dentro del rango del juego.

        Args:
            longitud: Valor de longitud que se comprobará.

        Returns:
            None.

        Raises:
            LongitudInvalidaError: Si el valor no es un entero entre 8 y 20.
        """
        if (
            not isinstance(longitud, int)
            or isinstance(longitud, bool)
            or not self.LONGITUD_MINIMA <= longitud <= self.LONGITUD_MAXIMA
        ):
            raise LongitudInvalidaError(
                f"Longitud recibida: {longitud!r}. "
                f"Debe estar entre {self.LONGITUD_MINIMA} y "
                f"{self.LONGITUD_MAXIMA} caracteres."
            )

    # [SOBRECARGA] El argumento opcional ofrece generación con longitud nueva.
    def generar(self, longitud: int | None = None) -> str:
        """Genera una contraseña balanceando intentos válidos y defectuosos.

        En el 80 % de los intentos garantiza todas las reglas mediante una
        selección aleatoria de cada categoría, caracteres adicionales únicos y
        mezcla aleatoria. En el resto conserva la selección aleatoria con
        reemplazo, permitiendo que ocurran incumplimientos de forma natural.
        Las contraseñas válidas abrirán un cofre positivo elegido al azar:
        Común, Raro o Legendario.

        Args:
            longitud: Longitud opcional que reemplaza la configuración actual.

        Returns:
            La contraseña aleatoria recién generada.

        Raises:
            LongitudInvalidaError: Si la longitud recibida está fuera de rango.
        """
        if longitud is not None:
            self.__validar_longitud(longitud)
            self.__longitud = longitud
        if random.random() < self.PROBABILIDAD_VALIDA:
            caracteres = [
                random.choice(string.ascii_uppercase),
                random.choice(string.ascii_lowercase),
                random.choice(string.digits),
                random.choice(self.CARACTERES_ESPECIALES),
            ]
            restantes = [
                caracter
                for caracter in self.ALFABETO
                if caracter not in caracteres
            ]
            caracteres.extend(
                random.sample(
                    restantes,
                    k=self.__longitud - len(caracteres),
                )
            )
            random.shuffle(caracteres)
            self.__texto = "".join(caracteres)
        else:
            self.__texto = "".join(
                random.choices(self.ALFABETO, k=self.__longitud)
            )
        return self.__texto

    def validar(self) -> bool:
        """Evalúa las seis reglas obligatorias de una contraseña.

        Args:
            None.

        Returns:
            True si la contraseña cumple todas las reglas.

        Raises:
            ContrasenaInvalidaError: Si incumple una o más reglas.
        """
        reglas_incumplidas: list[str] = []
        if len(self.__texto) < self.LONGITUD_MINIMA:
            reglas_incumplidas.append(
                f"Debe tener al menos {self.LONGITUD_MINIMA} caracteres."
            )
        if not any(caracter.isupper() for caracter in self.__texto):
            reglas_incumplidas.append(
                "Debe contener al menos una letra mayúscula."
            )
        if not any(caracter.islower() for caracter in self.__texto):
            reglas_incumplidas.append(
                "Debe contener al menos una letra minúscula."
            )
        if not any(caracter.isdigit() for caracter in self.__texto):
            reglas_incumplidas.append("Debe contener al menos un número.")
        if not any(
            caracter in self.CARACTERES_ESPECIALES
            for caracter in self.__texto
        ):
            reglas_incumplidas.append(
                "Debe contener al menos un carácter especial permitido."
            )

        vistos: set[str] = set()
        repetidos: list[str] = []
        repetidos_agregados: set[str] = set()
        for caracter in self.__texto:
            if caracter in vistos and caracter not in repetidos_agregados:
                repetidos.append(caracter)
                repetidos_agregados.add(caracter)
            vistos.add(caracter)
        if repetidos:
            caracteres = ", ".join(repr(caracter) for caracter in repetidos)
            reglas_incumplidas.append(
                f"Contiene caracteres repetidos: {caracteres}."
            )

        if reglas_incumplidas:
            detalle = "\n".join(f"• {regla}" for regla in reglas_incumplidas)
            raise ContrasenaInvalidaError(
                f"La contraseña no cumple las reglas:\n{detalle}",
                self.__texto,
                reglas_incumplidas,
            )
        return True

    def __str__(self) -> str:
        """Devuelve el texto actual de la contraseña.

        Args:
            None.

        Returns:
            Contraseña generada, o una cadena vacía antes de generarla.

        Raises:
            None.
        """
        return self.__texto


# ABSTRACCIÓN, La clase base define el contrato de apertura de los cofres.
class Cofre(ABC):
    """Representa la interfaz común de los cofres del juego.

    Args:
        tipo: Nombre visible del cofre.
        puntos: Puntaje que se suma o resta al abrirlo.
        descripcion: Mensaje descriptivo que acompaña el resultado.

    Raises:
        None.

    Returns:
        None.
    """

    def __init__(self, tipo: str, puntos: int, descripcion: str) -> None:
        """Inicializa el estado privado compartido por los cofres.

        Args:
            tipo: Nombre visible del cofre.
            puntos: Puntaje que se suma o resta al abrirlo.
            descripcion: Mensaje descriptivo que acompaña el resultado.

        Returns:
            None.

        Raises:
            None.
        """
        self.__tipo = tipo
        self.__puntos = puntos
        self.__descripcion = descripcion

    @property
    def tipo(self) -> str:
        """Devuelve el nombre del cofre.

        Args:
            None.

        Returns:
            Nombre visible del cofre.

        Raises:
            None.
        """
        return self.__tipo

    @property
    def puntos(self) -> int:
        """Devuelve el puntaje asociado al cofre.

        Args:
            None.

        Returns:
            Puntos positivos o negativos.

        Raises:
            None.
        """
        return self.__puntos

    @property
    def descripcion(self) -> str:
        """Devuelve el mensaje descriptivo del cofre.

        Args:
            None.

        Returns:
            Descripción de apertura.

        Raises:
            None.
        """
        return self.__descripcion

    @abstractmethod
    def abrir(self) -> dict[str, str | int]:
        """Abre el cofre según la implementación concreta.

        Args:
            None.

        Returns:
            Diccionario con el tipo, puntos y mensaje de apertura.

        Raises:
            NotImplementedError: Si una subclase no implementa el contrato.
        """

    def __str__(self) -> str:
        """Devuelve el nombre y puntaje del cofre.

        Args:
            None.

        Returns:
            Representación legible del cofre.

        Raises:
            None.
        """
        return f"{self.tipo} ({self.puntos:+d} puntos)"


# HERENCIA / "POLIMORFISMO"
class CofreComun(Cofre):
    """Cofre de nivel común que otorga diez puntos.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """

    def __init__(self) -> None:
        """Inicializa un cofre común con su puntaje y descripción.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__("Común", 10, "¡Abriste un Cofre Común!")

    def abrir(self) -> dict[str, str | int]:
        """Abre el cofre común y devuelve el resultado.

        Args:
            None.

        Returns:
            Datos del cofre y mensaje de apertura.

        Raises:
            None.
        """
        return {
            "tipo": self.tipo,
            "puntos": self.puntos,
            "mensaje": self.descripcion,
        }


class CofreRaro(Cofre):
    """Cofre de nivel raro que otorga veinticinco puntos.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """

    def __init__(self) -> None:
        """Inicializa un cofre raro con su puntaje y descripción.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__("Raro", 25, "¡Abriste un Cofre Raro!")

    def abrir(self) -> dict[str, str | int]:
        """Abre el cofre raro y devuelve el resultado.

        Args:
            None.

        Returns:
            Datos del cofre y mensaje de apertura.

        Raises:
            None.
        """
        return {
            "tipo": self.tipo,
            "puntos": self.puntos,
            "mensaje": self.descripcion,
        }


class CofreLegendario(Cofre):
    """Cofre de nivel legendario que otorga cincuenta puntos.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """

    def __init__(self) -> None:
        """Inicializa un cofre legendario con su puntaje y descripción.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__("Legendario", 50, "¡Abriste un Cofre Legendario!")

    def abrir(self) -> dict[str, str | int]:
        """Abre el cofre legendario y devuelve el resultado.

        Args:
            None.

        Returns:
            Datos del cofre y mensaje de apertura.

        Raises:
            None.
        """
        return {
            "tipo": self.tipo,
            "puntos": self.puntos,
            "mensaje": self.descripcion,
        }


class CofreMaldito(Cofre):
    """Cofre que resta veinte puntos por una contraseña inválida.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """

    def __init__(self) -> None:
        """Inicializa un cofre maldito con su penalización.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(
            "Maldito",
            -20,
            "¡Cofre Maldito! Se restaron 20 puntos.",
        )

    def abrir(self) -> dict[str, str | int]:
        """Abre el cofre maldito y devuelve el resultado de penalización.

        Args:
            None.

        Returns:
            Datos del cofre y mensaje de penalización.

        Raises:
            None.
        """
        return {
            "tipo": self.tipo,
            "puntos": self.puntos,
            "mensaje": self.descripcion,
        }


# ENCAPSULAMIENTO
class JuegoCazador:
    """Administra rondas, puntaje e historial del juego.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """

    def __init__(self) -> None:
        """Crea una sesión nueva sin rondas ni puntaje acumulado.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self.__puntaje_inicial = 0
        self.__puntaje = 0
        self.__ronda = 0
        self.__historial: list[dict[str, object]] = []

    @property
    def puntaje_inicial(self) -> int:
        """Devuelve el saldo con el que inició la sesión.

        Args:
            None.

        Returns:
            Puntaje inicial, siempre cero.

        Raises:
            None.
        """
        return self.__puntaje_inicial

    @property
    def puntaje(self) -> int:
        """Devuelve el puntaje acumulado actual.

        Args:
            None.

        Returns:
            Puntaje actual de la sesión.

        Raises:
            None.
        """
        return self.__puntaje

    @property
    def ronda(self) -> int:
        """Devuelve el número de rondas válidamente iniciadas.

        Args:
            None.

        Returns:
            Número de ronda actual.

        Raises:
            None.
        """
        return self.__ronda

    @property
    def historial(self) -> list[dict[str, object]]:
        """Devuelve una copia del historial para proteger el estado interno.

        Args:
            None.

        Returns:
            Copia de los registros de las rondas jugadas.

        Raises:
            None.
        """
        return [registro.copy() for registro in self.__historial]

    # [SOBRECARGA] Permite acumular el puntaje mediante ``juego += cofre``.
    def __iadd__(self, cofre: Cofre) -> "JuegoCazador":
        """Suma al puntaje los puntos del cofre recibido.

        Args:
            cofre: Cofre que determina los puntos que se sumarán.

        Returns:
            La instancia actualizada del juego.

        Raises:
            TypeError: Si el argumento no es una instancia de Cofre.
        """
        if not isinstance(cofre, Cofre):
            raise TypeError("Solo se pueden acumular puntos de una instancia de Cofre.")
        self.__puntaje += cofre.puntos
        return self

    def validar_entrada_longitud(self, valor_crudo: str) -> int:
        """Convierte y valida el campo de longitud ingresado por el usuario.

        Args:
            valor_crudo: Texto escrito en el campo de longitud.

        Returns:
            Longitud validada como entero.

        Raises:
            DatoNoNumericoError: Si el valor está vacío o no es un entero.
            LongitudInvalidaError: Si el entero no está entre 8 y 20.
        """
        mensaje_formato = (
            "Entrada inválida: debe ingresar un valor numérico entero "
            "entre 8 y 20 caracteres."
        )
        if not isinstance(valor_crudo, str):
            raise DatoNoNumericoError(mensaje_formato)
        valor = valor_crudo.strip()
        if not valor:
            raise DatoNoNumericoError(mensaje_formato)
        try:
            longitud = int(valor)
        except ValueError as exc:
            raise DatoNoNumericoError(mensaje_formato) from exc
        if not Contrasena.LONGITUD_MINIMA <= longitud <= Contrasena.LONGITUD_MAXIMA:
            raise LongitudInvalidaError(
                f"Longitud recibida: {longitud}. El rango permitido es de "
                f"{Contrasena.LONGITUD_MINIMA} a "
                f"{Contrasena.LONGITUD_MAXIMA} caracteres."
            )
        return longitud

    def determinar_cofre_valido(self) -> Cofre:
        """Selecciona al azar uno de los cofres positivos disponibles.

        Las contraseñas válidas abren al azar un cofre Común, Raro o
        Legendario; la generación busca casos válidos el 80 % de las veces y
        mantiene intentos defectuosos aleatorios el 20 % restante.

        Args:
            None.

        Returns:
            Instancia aleatoria de CofreComun, CofreRaro o CofreLegendario.

        Raises:
            None.
        """
        return random.choice(
            [CofreComun(), CofreRaro(), CofreLegendario()]
        )

    def jugar_ronda(self, valor_longitud: str) -> dict[str, object]:
        """Genera y valida una contraseña, elige un cofre y registra la ronda.

        Las contraseñas válidas abren al azar un cofre positivo (Común, Raro o
        Legendario). El generador produce casos válidos en el 80 % de los
        intentos y conserva un 20 % de intentos defectuosos, que pueden abrir
        el Cofre Maldito.

        Args:
            valor_longitud: Longitud escrita por el usuario.

        Returns:
            Registro de la ronda, resultado del cofre y posible excepción.

        Raises:
            DatoNoNumericoError: Si la entrada no es un entero.
            LongitudInvalidaError: Si la longitud no está entre 8 y 20.
        """
        longitud = self.validar_entrada_longitud(valor_longitud)
        self.__ronda += 1
        puntaje_anterior = self.__puntaje
        contrasena = Contrasena(longitud)
        contrasena.generar()

        try:
            contrasena.validar()
            cofre = self.determinar_cofre_valido()
            resultado_cofre = cofre.abrir()
            self += cofre
            valida = True
            excepcion: ContrasenaInvalidaError | None = None
            reglas_incumplidas: list[str] = []
        except ContrasenaInvalidaError as exc:
            cofre = CofreMaldito()
            resultado_cofre = cofre.abrir()
            self += cofre
            valida = False
            excepcion = exc
            reglas_incumplidas = list(exc.reglas_incumplidas)

        registro: dict[str, object] = {
            "ronda": self.__ronda,
            "longitud": longitud,
            "contrasena": contrasena.texto,
            "tipo_cofre": cofre.tipo,
            "puntos_cofre": cofre.puntos,
            "puntaje_anterior": puntaje_anterior,
            "puntaje_acumulado": self.__puntaje,
            "valida": valida,
            "reglas_incumplidas": reglas_incumplidas,
        }
        self.__historial.append(registro.copy())
        registro["excepcion"] = excepcion
        registro["mensaje_cofre"] = resultado_cofre["mensaje"]
        return registro

    def obtener_resumen(self) -> dict[str, object]:
        """Resume las rondas, el puntaje y los cofres abiertos.

        Args:
            None.

        Returns:
            Diccionario con rondas, puntajes y conteos por tipo de cofre.

        Raises:
            None.
        """
        tipos = ("Común", "Raro", "Legendario", "Maldito")
        conteo = {tipo: 0 for tipo in tipos}
        for registro in self.__historial:
            tipo_cofre = registro["tipo_cofre"]
            if isinstance(tipo_cofre, str):
                conteo[tipo_cofre] += 1
        return {
            "rondas_jugadas": self.__ronda,
            "puntaje_inicial": self.__puntaje_inicial,
            "puntaje_actual": self.__puntaje,
            "cofres": conteo,
        }

    def reiniciar(self) -> None:
        """Restablece el puntaje, las rondas y el historial de la sesión.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self.__puntaje = self.__puntaje_inicial
        self.__ronda = 0
        self.__historial.clear()




def ejecutar_modo_consola() -> None:
    """Ejecuta el juego en terminal cuando Python no dispone de Tkinter.

    Args:
        None.

    Returns:
        None.

    Raises:
        None. Los errores de dominio se muestran y permiten volver a intentar.
    """
    juego = JuegoCazador()
    print("Tkinter no está disponible; se ejecutará el juego en modo consola.")
    print(f"Detalle del entorno: {ERROR_TKINTER}")

    while True:
        try:
            valor = input("\nLongitud de contraseña (8 a 20): ")
        except (EOFError, KeyboardInterrupt):
            print("\nJuego finalizado.")
            return

        try:
            resultado = juego.jugar_ronda(valor)
        except (DatoNoNumericoError, LongitudInvalidaError) as error:
            print(error)
            continue

        print(f"\nContraseña generada: {resultado['contrasena']}")
        print(
            f"Cofre {resultado['tipo_cofre']}: "
            f"{resultado['puntos_cofre']:+d} puntos."
        )
        print(
            f"Saldo anterior: {resultado['puntaje_anterior']} pts  ->  "
            f"Saldo actual: {resultado['puntaje_acumulado']} pts"
        )
        reglas = resultado["reglas_incumplidas"]
        if isinstance(reglas, list) and reglas:
            print("Reglas incumplidas:")
            for regla in reglas:
                print(f"  • {regla}")
        else:
            print("La contraseña cumple todas las reglas obligatorias.")

        try:
            continuar = input("¿Deseas jugar otra ronda? (s/n): ")
        except (EOFError, KeyboardInterrupt):
            print("\nJuego finalizado.")
            return
        if continuar.strip().lower() not in {"s", "si", "sí"}:
            print("\nResumen:", juego.obtener_resumen())
            break


def _configurar_estilos_botones(estilo: TtkStyle) -> None:
    """Configura los estilos ttk primario y secundario con texto contrastado.

    Args:
        estilo: Administrador de estilos asociado al intérprete Tk actual.

    Returns:
        None.

    Raises:
        tk.TclError: Si Tk no puede aplicar el tema o los estilos.
    """
    variantes = (
        (
            "CazadorPrimary.TButton",
            "btn_primary_bg",
            "btn_primary_fg",
            "btn_primary_hover",
        ),
        (
            "CazadorSecondary.TButton",
            "btn_secondary_bg",
            "btn_secondary_fg",
            "btn_secondary_hover",
        ),
    )
    for nombre, fondo, texto, hover in variantes:
        estilo.configure(
            nombre,
            background=TOKENS_TEMA[fondo],
            foreground=TOKENS_TEMA[texto],
            bordercolor=TOKENS_TEMA["border_focus"],
            lightcolor=TOKENS_TEMA[fondo],
            darkcolor=TOKENS_TEMA[fondo],
            padding=(16, 9),
            relief="flat",
            font=("TkDefaultFont", 10, "bold"),
        )
        estilo.map(
            nombre,
            background=[
                ("disabled", TOKENS_TEMA["bg_elevated"]),
                ("pressed", TOKENS_TEMA[hover]),
                ("active", TOKENS_TEMA[hover]),
            ],
            foreground=[
                ("disabled", TOKENS_TEMA["text_muted"]),
                ("pressed", TOKENS_TEMA[texto]),
                ("active", TOKENS_TEMA[texto]),
            ],
        )

class ModalPersonalizado(tk.Toplevel):
    """Ventana modal monocromática para errores y confirmación de salida.

    Args:
        parent: Ventana principal propietaria del modal.
        titulo: Título descriptivo del diálogo.
        mensaje: Texto principal del diálogo.
        error: Error de contraseña opcional con detalles de validación.
        campo_retorno: Campo que recibirá el foco al cerrar el modal.
        cerrar_app_al_aceptar: Indica si Aceptar cierra la ventana principal.

    Raises:
        None.
    """

    def __init__(
        self,
        parent: TkMisc,
        titulo: str,
        mensaje: str,
        error: ContrasenaInvalidaError | None = None,
        campo_retorno: TkWidget | None = None,
        cerrar_app_al_aceptar: bool = False,
        texto_aceptar: str = "Aceptar",
        texto_cerrar: str = "Cerrar",
        al_cerrar: Callable[[], None] | None = None,
    ) -> None:
        """Construye el modal, sus detalles y los botones de decisión.

        Args:
            parent: Ventana principal propietaria del modal.
            titulo: Título descriptivo del diálogo.
            mensaje: Texto principal del diálogo.
            error: Error opcional con contraseña y reglas incumplidas.
            campo_retorno: Campo que recibirá el foco al cerrar el modal.
            cerrar_app_al_aceptar: Si Aceptar debe cerrar la ventana principal.
            texto_aceptar: Etiqueta del botón principal.
            texto_cerrar: Etiqueta del botón secundario.
            al_cerrar: Acción opcional al usar el botón secundario.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(parent)
        self._campo_retorno = campo_retorno
        self._cerrar_app_al_aceptar = cerrar_app_al_aceptar
        self._al_cerrar = al_cerrar
        self.title(titulo)
        self.configure(bg=TOKENS_TEMA["bg_app"])
        self.resizable(False, False)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self._cerrar)
        self.bind("<Return>", self._aceptar)
        self.bind("<Escape>", self._cerrar)

        contenido = tk.Frame(
            self,
            bg=TOKENS_TEMA["bg_surface"],
            highlightbackground=TOKENS_TEMA["border"],
            highlightthickness=1,
            padx=24,
            pady=22,
        )
        contenido.pack(fill="both", expand=True, padx=1, pady=1)
        tk.Label(
            contenido,
            text=titulo,
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_primary"],
            font=("TkDefaultFont", 17, "bold"),
            anchor="w",
            justify="left",
            wraplength=500,
        ).pack(fill="x", pady=(0, 10))

        if error is not None:
            tk.Label(
                contenido,
                text="Contraseña generada:",
                bg=TOKENS_TEMA["bg_surface"],
                fg=TOKENS_TEMA["text_secondary"],
                font=("TkDefaultFont", 10, "bold"),
                anchor="w",
            ).pack(fill="x", pady=(0, 5))
            tk.Label(
                contenido,
                text=error.contrasena,
                bg=TOKENS_TEMA["bg_elevated"],
                fg=TOKENS_TEMA["text_primary"],
                font=("Consolas", 15, "bold"),
                padx=12,
                pady=9,
                anchor="w",
            ).pack(fill="x", pady=(14, 8))
            tk.Label(
                contenido,
                text="Cofre Maldito abierto: -20 puntos",
                bg=TOKENS_TEMA["bg_surface"],
                fg=TOKENS_TEMA["text_primary"],
                font=("TkDefaultFont", 10, "bold"),
                anchor="w",
            ).pack(fill="x", pady=(0, 6))
            tk.Label(
                contenido,
                text="Motivo:",
                bg=TOKENS_TEMA["bg_surface"],
                fg=TOKENS_TEMA["text_secondary"],
                font=("TkDefaultFont", 10, "bold"),
                anchor="w",
            ).pack(fill="x", pady=(0, 3))
            detalle = "\n".join(
                f"• {regla}" for regla in error.reglas_incumplidas
            )
            tk.Label(
                contenido,
                text=detalle,
                bg=TOKENS_TEMA["bg_surface"],
                fg=TOKENS_TEMA["text_secondary"],
                font=("TkDefaultFont", 10),
                anchor="w",
                justify="left",
                wraplength=500,
            ).pack(fill="x", pady=(0, 10))

        tk.Label(
            contenido,
            text=mensaje,
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_secondary"],
            font=("TkDefaultFont", 10),
            anchor="w",
            justify="left",
            wraplength=500,
        ).pack(fill="x")

        botones = tk.Frame(contenido, bg=TOKENS_TEMA["bg_surface"])
        botones.pack(fill="x", side="bottom", pady=(20, 0))
        self._crear_boton(
            botones,
            texto_cerrar,
            self._cerrar,
            primario=False,
        ).pack(side="right", padx=(8, 0))
        self._crear_boton(
            botones,
            texto_aceptar,
            self._aceptar,
            primario=True,
        ).pack(side="right")

        self.update_idletasks()
        self._centrar(parent)
        self.grab_set()
        self.focus_set()

    def _crear_boton(
        self,
        parent: TkMisc,
        texto: str,
        comando: object,
        primario: bool,
    ) -> TtkButton:
        """Crea un botón modal con una variante visual monocromática.

        Args:
            parent: Contenedor que recibirá el botón.
            texto: Etiqueta visible del botón.
            comando: Acción asociada al botón.
            primario: Indica si se usa el estilo primario.

        Returns:
            Botón ttk configurado con colores de alto contraste.

        Raises:
            None.
        """
        estilo = ttk.Style(parent)
        _configurar_estilos_botones(estilo)
        nombre_estilo = (
            "CazadorPrimary.TButton"
            if primario
            else "CazadorSecondary.TButton"
        )
        return ttk.Button(
            parent,
            text=texto,
            command=comando,
            style=nombre_estilo,
            cursor="hand2",
        )

    def _centrar(self, parent: TkMisc) -> None:
        """Ubica el diálogo centrado respecto a la ventana principal.

        Args:
            parent: Ventana respecto a la que se centra el modal.

        Returns:
            None.

        Raises:
            None.
        """
        self.update_idletasks()
        ancho = self.winfo_reqwidth()
        alto = self.winfo_reqheight()
        x = parent.winfo_rootx() + (parent.winfo_width() - ancho) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - alto) // 2
        self.geometry(f"{ancho}x{alto}+{max(0, x)}+{max(0, y)}")

    def _aceptar(self, evento: object | None = None) -> None:
        """Cierra el diálogo ejecutando la acción de aceptación.

        Args:
            evento: Evento opcional de teclado Return.

        Returns:
            None.

        Raises:
            None.
        """
        del evento
        self._finalizar(aceptado=True)

    def _cerrar(self, evento: object | None = None) -> None:
        """Cierra el diálogo ejecutando la acción de cancelación.

        Args:
            evento: Evento opcional de teclado Escape o cierre de ventana.

        Returns:
            None.

        Raises:
            None.
        """
        del evento
        self._finalizar(aceptado=False)

    def _finalizar(self, aceptado: bool) -> None:
        """Libera el modal, lo destruye y ejecuta el cierre correspondiente.

        Args:
            aceptado: Indica si se eligió Aceptar en lugar de Cerrar.

        Returns:
            None.

        Raises:
            None.
        """
        self.grab_release()
        self.destroy()
        if aceptado and self._cerrar_app_al_aceptar:
            self.master.destroy()
        elif not aceptado and self._al_cerrar is not None:
            self._al_cerrar()
        elif self._campo_retorno is not None:
            self._campo_retorno.focus_set()

class InterfazCazador(tk.Tk):
    """Presenta el juego en una interfaz gráfica Tkinter monocromática.

    Args:
        juego: Instancia del dominio que administra rondas y puntaje.

    Raises:
        None.

    Returns:
        None.
    """

    def __init__(self, juego: JuegoCazador) -> None:
        """Inicializa la ventana principal y todos sus paneles.

        Args:
            juego: Instancia del dominio que administra rondas y puntaje.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.juego = juego
        self.title("Cazador de Contraseñas")
        self.geometry("900x900")
        self.minsize(780, 800)
        self.configure(bg=TOKENS_TEMA["bg_app"])
        self._configurar_estilos()
        self._construir_interfaz()

    def _configurar_estilos(self) -> None:
        """Configura los estilos ttk en escala de grises.

        Args:
            None.

        Returns:
            None.

        Raises:
            tk.TclError: Si Tk no puede activar el tema ttk solicitado.
        """
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        _configurar_estilos_botones(estilo)
        estilo.configure(
            "Treeview",
            background=TOKENS_TEMA["bg_surface"],
            foreground=TOKENS_TEMA["text_primary"],
            fieldbackground=TOKENS_TEMA["bg_surface"],
            rowheight=30,
            bordercolor=TOKENS_TEMA["border"],
            lightcolor=TOKENS_TEMA["border"],
            darkcolor=TOKENS_TEMA["border"],
            font=("TkDefaultFont", 10),
        )
        estilo.configure(
            "Treeview.Heading",
            background=TOKENS_TEMA["bg_elevated"],
            foreground=TOKENS_TEMA["text_primary"],
            bordercolor=TOKENS_TEMA["border"],
            relief="flat",
            font=("TkDefaultFont", 9, "bold"),
        )
        estilo.map(
            "Treeview",
            background=[("selected", TOKENS_TEMA["row_select"])],
            foreground=[("selected", TOKENS_TEMA["text_primary"])],
        )
        estilo.map(
            "Treeview.Heading",
            background=[("active", TOKENS_TEMA["bg_elevated"])],
        )
        estilo.configure(
            "Vertical.TScrollbar",
            background=TOKENS_TEMA["btn_secondary_bg"],
            troughcolor=TOKENS_TEMA["bg_elevated"],
            bordercolor=TOKENS_TEMA["border"],
            arrowcolor=TOKENS_TEMA["text_secondary"],
        )

    def _construir_interfaz(self) -> None:
        """Crea el encabezado, indicadores, acciones, resultado e historial.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        contenedor = tk.Frame(self, bg=TOKENS_TEMA["bg_app"], padx=22, pady=16)
        contenedor.pack(fill="both", expand=True)

        encabezado = tk.Frame(contenedor, bg=TOKENS_TEMA["bg_app"])
        encabezado.pack(fill="x", pady=(0, 14))
        fila_titulo = tk.Frame(encabezado, bg=TOKENS_TEMA["bg_app"])
        fila_titulo.pack(fill="x")
        tk.Label(
            fila_titulo,
            text="CAZADOR DE CONTRASEÑAS",
            bg=TOKENS_TEMA["bg_app"],
            fg=TOKENS_TEMA["text_primary"],
            font=("TkDefaultFont", 21, "bold"),
            anchor="w",
        ).pack(side="left", fill="x", expand=True)
        self._crear_boton(
            fila_titulo,
            "Salir",
            self._confirmar_salida,
            primario=False,
        ).pack(side="right", padx=(12, 0))
        indicadores = tk.Frame(contenedor, bg=TOKENS_TEMA["bg_app"])
        indicadores.pack(fill="x", pady=(0, 12))
        for columna in range(3):
            indicadores.columnconfigure(columna, weight=1, uniform="indicador")
        self._saldo_var = tk.StringVar(value="0 pts")
        self._rondas_var = tk.StringVar(value="0")
        self._crear_tarjeta_indicador(
            indicadores, "SALDO INICIAL", "0 pts", 0
        )
        self._crear_tarjeta_indicador(
            indicadores,
            "PUNTAJE ACUMULADO",
            self._saldo_var,
            1,
        )
        self._crear_tarjeta_indicador(
            indicadores,
            "RONDAS JUGADAS",
            self._rondas_var,
            2,
        )

        acciones = self._crear_panel(contenedor, "JUGAR UNA RONDA")
        tk.Label(
            acciones,
            text="Longitud de contraseña (8 a 20):",
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_secondary"],
            font=("TkDefaultFont", 10),
            anchor="w",
        ).pack(fill="x", pady=(0, 7))
        fila_entrada = tk.Frame(acciones, bg=TOKENS_TEMA["bg_surface"])
        fila_entrada.pack(fill="x")
        self._entrada_longitud = tk.Entry(
            fila_entrada,
            bg=TOKENS_TEMA["bg_elevated"],
            fg=TOKENS_TEMA["text_primary"],
            insertbackground=TOKENS_TEMA["text_primary"],
            selectbackground=TOKENS_TEMA["row_select"],
            selectforeground=TOKENS_TEMA["text_primary"],
            relief="flat",
            highlightthickness=1,
            highlightbackground=TOKENS_TEMA["border"],
            highlightcolor=TOKENS_TEMA["border_focus"],
            font=("TkDefaultFont", 12),
        )
        self._entrada_longitud.pack(side="left", fill="x", expand=True, ipady=8)
        self._entrada_longitud.bind("<Return>", self._jugar)
        self._crear_boton(
            fila_entrada,
            "Generar y Abrir Cofre",
            self._jugar,
            primario=True,
        ).pack(side="left", padx=(10, 0))
        self._crear_boton(
            acciones,
            "Limpiar / Reiniciar",
            self._reiniciar,
            primario=False,
        ).pack(side="left", pady=(10, 0))

        resultado = self._crear_panel(contenedor, "COFRES Y PUNTAJES")
        tk.Label(
            resultado,
            text=(
                "Común · contraseña válida (asignación aleatoria): +10 puntos\n"
                "Raro · contraseña válida (asignación aleatoria): +25 puntos\n"
                "Legendario · contraseña válida (asignación aleatoria): +50 puntos\n"
                "Maldito · contraseña que incumple las reglas: -20 puntos"
            ),
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_secondary"],
            font=("TkDefaultFont", 9),
            anchor="w",
            justify="left",
        ).pack(fill="x", pady=(0, 10))
        tk.Label(
            resultado,
            text="RESULTADO DE LA ÚLTIMA RONDA",
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_muted"],
            font=("TkDefaultFont", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 7))
        self._contrasena_var = tk.StringVar(
            value="Aún no se ha generado una contraseña"
        )
        tk.Label(
            resultado,
            textvariable=self._contrasena_var,
            bg=TOKENS_TEMA["bg_elevated"],
            fg=TOKENS_TEMA["text_primary"],
            font=("Consolas", 18, "bold"),
            anchor="w",
            padx=12,
            pady=10,
            highlightbackground=TOKENS_TEMA["border"],
            highlightthickness=1,
        ).pack(fill="x")
        self._cofre_var = tk.StringVar(value="Abre un cofre para ver el resultado.")
        tk.Label(
            resultado,
            textvariable=self._cofre_var,
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_primary"],
            font=("TkDefaultFont", 11, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(8, 3))
        self._saldo_ronda_var = tk.StringVar(
            value="Saldo anterior: 0 pts  ->  Saldo actual: 0 pts"
        )
        tk.Label(
            resultado,
            textvariable=self._saldo_ronda_var,
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_secondary"],
            font=("TkDefaultFont", 10),
            anchor="w",
        ).pack(fill="x", pady=(0, 3))
        self._detalle_var = tk.StringVar(value="")
        tk.Label(
            resultado,
            textvariable=self._detalle_var,
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_secondary"],
            font=("TkDefaultFont", 9),
            anchor="w",
            justify="left",
            wraplength=820,
        ).pack(fill="x")

        historial = self._crear_panel(contenedor, "HISTORIAL DE RONDAS")
        historial.pack(fill="both", expand=True)
        tabla_contenedor = tk.Frame(historial, bg=TOKENS_TEMA["bg_surface"])
        tabla_contenedor.pack(fill="both", expand=True)
        columnas = (
            "ronda",
            "longitud",
            "contrasena",
            "cofre",
            "variacion",
            "acumulado",
        )
        self._tabla = ttk.Treeview(
            tabla_contenedor,
            columns=columnas,
            show="headings",
            selectmode="browse",
        )
        encabezados = {
            "ronda": "Ronda",
            "longitud": "Longitud",
            "contrasena": "Contraseña Generada",
            "cofre": "Cofre",
            "variacion": "Variación",
            "acumulado": "Acumulado",
        }
        anchos = {
            "ronda": 55,
            "longitud": 70,
            "contrasena": 230,
            "cofre": 105,
            "variacion": 85,
            "acumulado": 95,
        }
        for columna in columnas:
            self._tabla.heading(columna, text=encabezados[columna])
            self._tabla.column(
                columna,
                width=anchos[columna],
                minwidth=45,
                anchor="center",
                stretch=columna == "contrasena",
            )
        barra = ttk.Scrollbar(
            tabla_contenedor,
            orient="vertical",
            command=self._tabla.yview,
            style="Vertical.TScrollbar",
        )
        self._tabla.configure(yscrollcommand=barra.set)
        self._tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self._tabla.tag_configure("par", background=TOKENS_TEMA["row_even"])
        self._tabla.tag_configure("impar", background=TOKENS_TEMA["row_odd"])
        self._entrada_longitud.focus_set()

    def _crear_panel(self, parent: TkMisc, titulo: str) -> TkFrame:
        """Crea un panel de contenido con título y borde gris.

        Args:
            parent: Contenedor que alojará el panel.
            titulo: Encabezado descriptivo del panel.

        Returns:
            Marco Tkinter que contiene los elementos del panel.

        Raises:
            None.
        """
        exterior = tk.Frame(
            parent,
            bg=TOKENS_TEMA["bg_surface"],
            highlightbackground=TOKENS_TEMA["border"],
            highlightthickness=1,
            padx=14,
            pady=11,
        )
        exterior.pack(fill="x", pady=(0, 11))
        tk.Label(
            exterior,
            text=titulo,
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_muted"],
            font=("TkDefaultFont", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 8))
        return exterior

    def _crear_tarjeta_indicador(
        self,
        parent: TkMisc,
        titulo: str,
        valor: str | TkStringVar,
        columna: int,
    ) -> None:
        """Añade una tarjeta de indicador a la barra superior.

        Args:
            parent: Marco que contiene las tarjetas.
            titulo: Etiqueta superior del indicador.
            valor: Valor estático o variable que se mostrará.
            columna: Posición de la tarjeta en la fila.

        Returns:
            None.

        Raises:
            None.
        """
        tarjeta = tk.Frame(
            parent,
            bg=TOKENS_TEMA["bg_surface"],
            highlightbackground=TOKENS_TEMA["border"],
            highlightthickness=1,
            padx=14,
            pady=10,
        )
        tarjeta.grid(row=0, column=columna, sticky="ew", padx=(0, 8))
        tk.Label(
            tarjeta,
            text=titulo,
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_muted"],
            font=("TkDefaultFont", 8, "bold"),
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            tarjeta,
            textvariable=valor if isinstance(valor, tk.StringVar) else None,
            text=valor if isinstance(valor, str) else None,
            bg=TOKENS_TEMA["bg_surface"],
            fg=TOKENS_TEMA["text_primary"],
            font=("TkDefaultFont", 17, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(3, 0))

    def _crear_boton(
        self,
        parent: TkMisc,
        texto: str,
        comando: object,
        primario: bool,
    ) -> TtkButton:
        """Crea un botón monocromático para las acciones principales.

        Args:
            parent: Contenedor que recibirá el botón.
            texto: Etiqueta visible del botón.
            comando: Acción que se ejecutará al pulsar el botón.
            primario: Indica si se aplicará el estilo primario.

        Returns:
            Botón ttk configurado con colores de alto contraste.

        Raises:
            None.
        """
        nombre_estilo = (
            "CazadorPrimary.TButton"
            if primario
            else "CazadorSecondary.TButton"
        )
        return ttk.Button(
            parent,
            text=texto,
            command=comando,
            style=nombre_estilo,
            cursor="hand2",
        )

    def _jugar(self, evento: object | None = None) -> None:
        """Ejecuta una ronda y muestra el resultado o el error de entrada.

        Args:
            evento: Evento opcional generado al presionar Enter.

        Returns:
            None.

        Raises:
            None. Los errores de dominio se presentan mediante el modal.
        """
        del evento
        try:
            resultado = self.juego.jugar_ronda(self._entrada_longitud.get())
        except (DatoNoNumericoError, LongitudInvalidaError) as exc:
            self._mostrar_modal_error(exc)
            return

        self._actualizar_indicadores()
        self._mostrar_resultado(resultado)
        self._insertar_historial(resultado)
        excepcion = resultado["excepcion"]
        if isinstance(excepcion, ContrasenaInvalidaError):
            self._mostrar_modal_error(excepcion)
        else:
            self._mostrar_modal_resultado(resultado)
        self._entrada_longitud.selection_range(0, tk.END)

    def _mostrar_modal_resultado(self, resultado: dict[str, object]) -> None:
        """Pregunta si se desea continuar después de abrir un cofre.

        Args:
            resultado: Registro de la ronda recién finalizada.

        Returns:
            None.

        Raises:
            None.
        """
        ModalPersonalizado(
            self,
            "¿Deseas continuar o salir?",
            (
                f"Contraseña generada: {resultado['contrasena']}\n"
                f"Cofre {resultado['tipo_cofre']}: "
                f"{resultado['puntos_cofre']:+d} puntos.\n"
                f"Saldo acumulado: {resultado['puntaje_acumulado']} puntos."
            ),
            campo_retorno=self._entrada_longitud,
            texto_aceptar="Continuar",
            texto_cerrar="Salir del programa",
            al_cerrar=self._confirmar_salida,
        )

    def _actualizar_indicadores(self) -> None:
        """Actualiza el puntaje y el contador de rondas de la ventana.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self._saldo_var.set(f"{self.juego.puntaje} pts")
        self._rondas_var.set(str(self.juego.ronda))

    def _mostrar_resultado(self, resultado: dict[str, object]) -> None:
        """Presenta los detalles de la contraseña y el cofre de la ronda.

        Args:
            resultado: Registro devuelto por el juego para la última ronda.

        Returns:
            None.

        Raises:
            None.
        """
        contrasena = resultado["contrasena"]
        tipo_cofre = resultado["tipo_cofre"]
        puntos = resultado["puntos_cofre"]
        anterior = resultado["puntaje_anterior"]
        acumulado = resultado["puntaje_acumulado"]
        mensaje = resultado["mensaje_cofre"]
        if not all(
            isinstance(valor, (str, int))
            for valor in (
                contrasena,
                tipo_cofre,
                puntos,
                anterior,
                acumulado,
                mensaje,
            )
        ):
            return
        self._contrasena_var.set(contrasena)
        self._cofre_var.set(f"{tipo_cofre}: {puntos:+d} puntos. {mensaje}")
        self._saldo_ronda_var.set(
            f"Saldo anterior: {anterior} pts  ->  Saldo actual: {acumulado} pts"
        )
        reglas = resultado["reglas_incumplidas"]
        if isinstance(reglas, list) and reglas:
            self._detalle_var.set(
                "Motivos: " + "  •  ".join(str(regla) for regla in reglas)
            )
        else:
            self._detalle_var.set(
                "La contraseña cumple todas las reglas obligatorias."
            )

    def _insertar_historial(self, resultado: dict[str, object]) -> None:
        """Inserta una ronda al inicio de la tabla de historial.

        Args:
            resultado: Registro devuelto por el juego para la última ronda.

        Returns:
            None.

        Raises:
            None.
        """
        valores = (
            resultado["ronda"],
            resultado["longitud"],
            resultado["contrasena"],
            resultado["tipo_cofre"],
            f"{resultado['puntos_cofre']:+d} pts",
            f"{resultado['puntaje_acumulado']} pts",
        )
        fila = len(self._tabla.get_children())
        etiqueta = "par" if fila % 2 == 0 else "impar"
        self._tabla.insert("", 0, values=valores, tags=(etiqueta,))

    def _mostrar_modal_error(
        self,
        error: ErrorJuegoCazador,
    ) -> None:
        """Presenta una excepción del dominio mediante el modal reutilizable.

        Args:
            error: Error de entrada o de validación que se mostrará.

        Returns:
            None.

        Raises:
            None.
        """
        invalida = (
            error if isinstance(error, ContrasenaInvalidaError) else None
        )
        mensaje = "Puedes volver a intentarlo o salir del programa."
        if invalida is None:
            mensaje = f"{error}\n\n{mensaje}"
        ModalPersonalizado(
            self,
            "Contraseña no válida" if invalida is not None else "Revisa la entrada",
            mensaje,
            error=invalida,
            campo_retorno=self._entrada_longitud,
            texto_aceptar="Volver a intentarlo",
            texto_cerrar="Salir",
            al_cerrar=self.destroy,
        )

    def _reiniciar(self) -> None:
        """Reinicia el dominio, el historial y los paneles de la interfaz.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self.juego.reiniciar()
        self._actualizar_indicadores()
        for elemento in self._tabla.get_children():
            self._tabla.delete(elemento)
        self._contrasena_var.set("Aún no se ha generado una contraseña")
        self._cofre_var.set("Abre un cofre para ver el resultado.")
        self._saldo_ronda_var.set(
            "Saldo anterior: 0 pts  ->  Saldo actual: 0 pts"
        )
        self._detalle_var.set("")
        self._entrada_longitud.delete(0, tk.END)
        self._entrada_longitud.focus_set()

    def _confirmar_salida(self) -> None:
        """Abre un modal con el resumen y permite salir o seguir jugando.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        resumen = self.juego.obtener_resumen()
        cofres = resumen["cofres"]
        if not isinstance(cofres, dict):
            return
        mensaje = (
            f"Rondas jugadas: {resumen['rondas_jugadas']}\n"
            f"Cofres Comunes: {cofres['Común']}\n"
            f"Cofres Raros: {cofres['Raro']}\n"
            f"Cofres Legendarios: {cofres['Legendario']}\n"
            f"Cofres Malditos: {cofres['Maldito']}\n"
            f"Puntaje acumulado: {resumen['puntaje_actual']} pts"
        )
        ModalPersonalizado(
            self,
            "Resumen de la sesión",
            mensaje,
            campo_retorno=self._entrada_longitud,
            cerrar_app_al_aceptar=True,
        )


if __name__ == "__main__":
    if TKINTER_DISPONIBLE:
        juego = JuegoCazador()
        interfaz = InterfazCazador(juego)
        interfaz.mainloop()
    else:
        ejecutar_modo_consola()
