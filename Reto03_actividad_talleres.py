# Reto 03 - Gestión de inscripciones a talleres - Alexandre Maduell Sierra

import os

import pandas as pd
from faker import Faker
from rich.console import Console
from rich.markup import escape
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

COLUMNAS = ["id", "nombre", "email", "taller"]
TALLERES = ["Python", "Robótica", "Impresión 3D"]
CANTIDAD_INICIAL = 5
# La ruta parte de la carpeta del script, no del directorio de ejecución
CARPETA_SCRIPT = os.path.dirname(os.path.abspath(__file__))
RUTA_CSV = os.path.join(CARPETA_SCRIPT, "datos_csv", "talleres.csv")

console = Console()


def generar_inscripciones(cantidad):
    """Genera un DataFrame con inscripciones ficticias en español."""
    fake = Faker("es_ES")
    registros = []
    for identificador in range(1, cantidad + 1):
        registros.append({
            "id": identificador,
            "nombre": f"{fake.first_name()} {fake.last_name()}",
            "email": fake.email(),
            "taller": fake.random_element(TALLERES),
        })
    datos = pd.DataFrame(registros, columns=COLUMNAS)
    datos["id"] = datos["id"].astype(int)
    return datos


def pedir_texto(mensaje):
    """Solicita un texto por consola hasta que no esté vacío."""
    while True:
        texto = Prompt.ask(mensaje).strip()
        if texto:
            return texto
        console.print("[red]Este campo no puede estar vacío.[/red]")


def pedir_taller():
    """Permite elegir un taller por número para evitar fallos de tildes."""
    for numero, taller in enumerate(TALLERES, start=1):
        console.print(f"{numero}. {taller}")
    opciones = [str(numero) for numero in range(1, len(TALLERES) + 1)]
    eleccion = IntPrompt.ask("Taller", choices=opciones)
    return TALLERES[eleccion - 1]


def mostrar_inscripciones(datos, titulo="Inscripciones a talleres"):
    """Muestra las inscripciones en una tabla Rich, o un aviso si no hay."""
    if datos.empty:
        console.print(
            f"[yellow]{titulo}: no hay inscripciones (0 registros).[/yellow]"
        )
        return

    tabla = Table(title=titulo)
    tabla.add_column("ID", justify="right", style="cyan")
    tabla.add_column("Nombre")
    tabla.add_column("Email")
    tabla.add_column("Taller", style="green")
    for fila in datos.itertuples(index=False):
        # escape evita que Rich interprete corchetes del texto como estilos
        tabla.add_row(*(escape(str(valor)) for valor in fila))
    console.print(tabla)
    console.print(f"Registros mostrados: {len(datos)}")


def anadir_inscripcion(datos):
    """Solicita un alta, asigna ID y devuelve el DataFrame actualizado."""
    nombre = pedir_texto("Nombre y apellidos")
    email = pedir_texto("Correo electrónico")
    taller = pedir_taller()

    # El nuevo ID es el mayor actual más uno (1 si no hay registros)
    identificador = 1 if datos.empty else int(datos["id"].max()) + 1
    nueva = pd.DataFrame(
        [[identificador, nombre, email, taller]],
        columns=COLUMNAS,
    )
    console.print(
        f"[green]Alta realizada con ID {identificador} "
        f"({escape(nombre)} - {taller}).[/green]"
    )
    if datos.empty:
        return nueva
    return pd.concat([datos, nueva], ignore_index=True)


def filtrar_por_taller(datos, taller):
    """Devuelve una copia del taller elegido sin modificar el original."""
    return datos[datos["taller"] == taller].copy()


def eliminar_inscripcion(datos, identificador):
    """Devuelve los registros restantes sin renumerar los IDs."""
    return datos[datos["id"] != identificador].copy()


def guardar_datos(datos, ruta):
    """Guarda el DataFrame en CSV y devuelve True si se consigue."""
    try:
        carpeta = os.path.dirname(ruta)
        if carpeta:
            os.makedirs(carpeta, exist_ok=True)
        datos.to_csv(ruta, index=False, encoding="utf-8-sig")
    except OSError as error:
        console.print(
            f"No se ha podido guardar: {error}",
            style="red",
            markup=False,
        )
        return False
    console.print(f"Datos guardados en: {ruta}", style="green", markup=False)
    return True


def cargar_datos(ruta):
    """Lee y valida el CSV; devuelve el DataFrame o None si falla."""
    try:
        # Se lee como texto para validar antes de convertir los tipos
        datos = pd.read_csv(
            ruta,
            encoding="utf-8-sig",
            dtype=str,
            keep_default_na=False,
        )
        if list(datos.columns) != COLUMNAS:
            raise ValueError("las columnas o su orden no son los esperados")
        for columna in COLUMNAS:
            datos[columna] = datos[columna].str.strip()
        if not datos["id"].str.fullmatch(r"[1-9][0-9]*").all():
            raise ValueError("hay IDs que no son enteros positivos")
        datos["id"] = datos["id"].astype(int)
        if datos["id"].duplicated().any():
            raise ValueError("hay IDs repetidos")
        for columna in ("nombre", "email"):
            if (datos[columna] == "").any():
                raise ValueError(f"hay valores vacíos en '{columna}'")
        if not datos["taller"].isin(TALLERES).all():
            raise ValueError("hay talleres no permitidos")
    except (OSError, ValueError, OverflowError) as error:
        console.print(
            f"No se ha podido cargar el CSV: {error}",
            style="red",
            markup=False,
        )
        return None
    return datos


def mostrar_menu():
    """Muestra el menú y devuelve una opción válida (0 a 6)."""
    console.print("\n[bold cyan]GESTIÓN DE TALLERES[/bold cyan]")
    console.print(
        "1. Listar inscripciones\n"
        "2. Añadir inscripción\n"
        "3. Filtrar por taller\n"
        "4. Dar de baja por ID\n"
        "5. Guardar en CSV\n"
        "6. Recuperar del CSV\n"
        "0. Salir"
    )
    return IntPrompt.ask("Opción", choices=[str(n) for n in range(7)])


def main():
    """Carga los datos iniciales y coordina las operaciones del menú."""
    if os.path.exists(RUTA_CSV):
        datos = cargar_datos(RUTA_CSV)
        # Si el archivo está dañado, se detiene para no sobrescribirlo
        if datos is None:
            console.print(
                "[yellow]Revisa el archivo CSV antes de volver "
                "a ejecutar.[/yellow]"
            )
            return
        console.print(
            f"[green]Cargadas {len(datos)} inscripciones del CSV.[/green]"
        )
    else:
        datos = generar_inscripciones(CANTIDAD_INICIAL)
        console.print(
            f"[blue]Sin CSV previo: generadas {len(datos)} inscripciones "
            "iniciales con Faker.[/blue]"
        )

    while True:
        opcion = mostrar_menu()

        if opcion == 1:
            mostrar_inscripciones(datos)
        elif opcion == 2:
            datos = anadir_inscripcion(datos)
        elif opcion == 3:
            taller = pedir_taller()
            filtrados = filtrar_por_taller(datos, taller)
            mostrar_inscripciones(filtrados, f"Inscripciones en {taller}")
        elif opcion == 4:
            if datos.empty:
                console.print(
                    "[yellow]No hay inscripciones para dar de baja.[/yellow]"
                )
            else:
                identificador = IntPrompt.ask("ID a eliminar")
                if identificador in datos["id"].values:
                    datos = eliminar_inscripcion(datos, identificador)
                    console.print(
                        f"[green]Inscripción {identificador} "
                        "eliminada.[/green]"
                    )
                else:
                    console.print(
                        f"[yellow]No existe el ID {identificador}.[/yellow]"
                    )
        elif opcion == 5:
            guardar_datos(datos, RUTA_CSV)
        elif opcion == 6:
            confirmar = Confirm.ask(
                "¿Sustituir los datos actuales por los del CSV?",
                default=False,
            )
            if confirmar:
                recuperados = cargar_datos(RUTA_CSV)
                if recuperados is not None:
                    datos = recuperados
                    console.print("[green]Datos recuperados.[/green]")
                else:
                    console.print(
                        "[yellow]Se conservan los datos actuales.[/yellow]"
                    )
            else:
                console.print(
                    "[blue]Cancelado. Se conservan los datos actuales.[/blue]"
                )
        else:
            # Solo se sale si no se quiere guardar o si el guardado funciona
            if Confirm.ask("¿Guardar antes de salir?", default=True):
                if not guardar_datos(datos, RUTA_CSV):
                    console.print(
                        "[yellow]Se mantiene el programa abierto para evitar "
                        "una salida involuntaria.[/yellow]"
                    )
                    continue
            console.print("[bold cyan]Hasta pronto.[/bold cyan]")
            break


if __name__ == "__main__":
    main()