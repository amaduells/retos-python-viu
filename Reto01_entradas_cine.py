# Reto 01 - Entradas de cine - Alexandre Maduell Sierra

from rich.console import Console
from rich.table import Table

console = Console()
precio_base = 8.0  # en euros

# Entrada de datos
edad = int(input("Edad del comprador: "))
cantidad_entradas = int(input("Cantidad de entradas: "))
presupuesto = float(input("Presupuesto en EUR (usa punto): "))

# Descuento según la edad de quien compra
if edad < 12:
    porcentaje_descuento = 50
elif edad >= 65:
    porcentaje_descuento = 25
else:
    porcentaje_descuento = 0

# Cálculos
descuento_por_entrada = precio_base * porcentaje_descuento / 100
precio_por_entrada = precio_base - descuento_por_entrada
total = precio_por_entrada * cantidad_entradas

# Título y tabla resumen con Rich
console.print("\n[bold cyan]Compra de entradas de cine[/bold cyan]")
tabla = Table(title="Resumen de la compra")
tabla.add_column("Concepto", style="cyan")
tabla.add_column("Valor", justify="right")
tabla.add_row("Edad", f"{edad} años")
tabla.add_row("Cantidad de entradas", str(cantidad_entradas))
tabla.add_row("Precio base", f"{precio_base:.2f} EUR")
tabla.add_row("Porcentaje de descuento", f"{porcentaje_descuento}%")
tabla.add_row("Descuento por entrada", f"{descuento_por_entrada:.2f} EUR")
tabla.add_row("Precio final por entrada", f"{precio_por_entrada:.2f} EUR")
tabla.add_row("Presupuesto", f"{presupuesto:.2f} EUR")
tabla.add_row("Total", f"{total:.2f} EUR")
console.print(tabla)

# Si el presupuesto es igual al total, la compra también es posible
if presupuesto >= total:
    sobrante = presupuesto - total
    console.print(f"[green]Compra posible. Sobran {sobrante:.2f} EUR[/green]")
else:
    faltante = total - presupuesto
    console.print(f"[red]No alcanza. Faltan {faltante:.2f} EUR[/red]")