# Reto 02 - Pedido de la cafetería - Alexandre Maduell Sierra

from rich.console import Console
from rich.prompt import IntPrompt, Prompt
from rich.table import Table

console = Console()

# Cada producto y su precio comparten la misma posición en las listas
productos = ["Café", "Bocadillo", "Zumo"]
precios = [1.50, 3.00, 2.00]
cantidades = []

# Entrada de datos
nombre_cliente = Prompt.ask("Nombre del cliente")

for i in range(len(productos)):
    mensaje = f"Cantidad de {productos[i]} ({precios[i]:.2f} EUR)"
    cantidad = IntPrompt.ask(mensaje)
    cantidades.append(cantidad)

# Cálculo de importes y construcción de la tabla
subtotal = 0.0
tabla = Table(title="Resumen del pedido")
tabla.add_column("Producto", style="cyan")
tabla.add_column("Precio", justify="right")
tabla.add_column("Cantidad", justify="right")
tabla.add_column("Importe", justify="right")

for i in range(len(productos)):
    importe = precios[i] * cantidades[i]
    subtotal += importe
    tabla.add_row(
        productos[i],
        f"{precios[i]:.2f} EUR",
        str(cantidades[i]),
        f"{importe:.2f} EUR",
    )

# El descuento se aplica si el subtotal es igual o superior a 10 EUR
if subtotal >= 10:
    porcentaje_descuento = 10
else:
    porcentaje_descuento = 0

descuento = subtotal * porcentaje_descuento / 100
total = subtotal - descuento

# Recibo final con Rich
console.print("\n[bold cyan]Recibo de la cafetería[/bold cyan]")
console.print(f"Cliente: {nombre_cliente}")
console.print(tabla)
console.print(f"Subtotal: {subtotal:.2f} EUR")
console.print(f"Porcentaje de descuento: {porcentaje_descuento}%")
console.print(f"Descuento: {descuento:.2f} EUR")
console.print(f"[bold]Total: {total:.2f} EUR[/bold]")

# Mensaje final según el resultado del pedido
if subtotal == 0:
    console.print("[yellow]No se han seleccionado productos.[/yellow]")
elif porcentaje_descuento > 0:
    console.print("[green]Se ha aplicado un descuento del 10%.[/green]")
else:
    console.print("[blue]El descuento se aplica a partir de 10 EUR.[/blue]")