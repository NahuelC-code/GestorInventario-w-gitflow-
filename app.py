import sqlite3
import datetime
from funciones_productos import (
    registrar_producto,
    mostrar_productos,
    eliminar_productos,
    buscar_producto_por_id,
    buscar_producto_por_nombre,
    mostrar_productos_por_categoria,
    actualizar_productos,
    reporte_productos
)
from colorama import init, Fore, Style

# Inicializa colorama para colores en consola
init()


def menu():
    """
    Muestra el menú principal y devuelve una opción válida (1 a 6)
    """
    print(Fore.MAGENTA + "\n--- MENÚ DE OPCIONES ---\n" + Style.RESET_ALL)
    while True:
        print(
            "1. Registrar Producto\n"
            "2. Mostrar productos\n"
            "3. Actualizar productos\n"
            "4. Eliminar producto\n"
            "5. Reporte de productos por cantidad mínima\n"
            "6. Salir"
        )
        try:
            opcion = int(input("Ingrese la opción: "))
            if 1 <= opcion <= 6:
                return opcion
            else:
                print(Fore.RED + "Opción inválida." + Style.RESET_ALL)
        except ValueError:
            print(Fore.RED + "Debe ingresar un número." + Style.RESET_ALL)


def sub_menu_mostrar_productos():
    """
    Submenú para las opciones de visualización de productos
    """
    print(Fore.MAGENTA + "\n--- MOSTRAR PRODUCTOS ---\n" + Style.RESET_ALL)
    while True:
        print(
            "1. Mostrar todos los productos\n"
            "2. Buscar producto por ID\n"
            "3. Buscar producto por nombre\n"
            "4. Mostrar productos por categoría\n"
            "5. Volver al menú principal"
        )
        try:
            opcion = int(input("Ingrese la opción: "))
            if 1 <= opcion <= 5:
                return opcion
            else:
                print(Fore.RED + "Opción inválida." + Style.RESET_ALL)
        except ValueError:
            print(Fore.RED + "Debe ingresar un número." + Style.RESET_ALL)


def main():
    """
    Función principal del programa:
    - Crea la base de datos y la tabla
    - Controla el flujo del menú
    """
    conexion = sqlite3.connect("inventario.db")
    cursor = conexion.cursor()

    # Creación de la tabla productos si no existe
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        cantidad INTEGER NOT NULL,
        precio REAL NOT NULL,
        categoria TEXT
    )
    """)
    conexion.commit()

    print(Fore.CYAN + "Base de datos lista\n" + Style.RESET_ALL)

    # Bucle principal del programa
    while True:
        opcion = menu()

        match opcion:
            case 1:
                # Registrar producto
                if registrar_producto(cursor, conexion):
                    hora = datetime.datetime.now()
                    print(Fore.CYAN + f"Fecha Op: {hora.strftime('%d/%m/%Y %H:%M:%S')}" + Style.RESET_ALL)

            case 2:
                # Submenú de mostrar productos
                while True:
                    sub = sub_menu_mostrar_productos()
                    if sub == 1:
                        mostrar_productos(cursor)
                    elif sub == 2:
                        buscar_producto_por_id(cursor)
                    elif sub == 3:
                        buscar_producto_por_nombre(cursor)
                    elif sub == 4:
                        mostrar_productos_por_categoria(cursor)
                    elif sub == 5:
                        break

            case 3:
                # Actualizar producto
                if actualizar_productos(cursor, conexion):
                    hora = datetime.datetime.now()
                    print(Fore.CYAN + f"Fecha Op: {hora.strftime('%d/%m/%Y %H:%M:%S')}" + Style.RESET_ALL)

            case 4:
                # Eliminar producto
                if eliminar_productos(cursor, conexion):
                    hora = datetime.datetime.now()
                    print(Fore.CYAN + f"Fecha Op: {hora.strftime('%d/%m/%Y %H:%M:%S')}" + Style.RESET_ALL)

            case 5:
                # Reporte de productos con stock bajo
                reporte_productos(cursor)

            case 6:
                # Salida del programa
                print(Fore.CYAN + "\n~~ Finalizando ejecución ~~" + Style.RESET_ALL)
                break

    # Cierre de la conexión a la base de datos
    conexion.close()


if __name__ == "__main__":
    main()
