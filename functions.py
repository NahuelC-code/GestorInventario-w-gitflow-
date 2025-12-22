from colorama import Fore, Style


# ---------- FUNCIONES DE VALIDACIÓN ----------

def ingresa_estandariza_texto(mensaje):
    """
    Solicita un texto, elimina espacios y lo formatea en Title Case
    """
    return input(mensaje).strip().title()


def ingresa_valida_precio():
    """
    Solicita y valida un precio mayor a 0
    """
    while True:
        try:
            precio = float(input("Ingrese el precio: "))
            if precio > 0:
                return precio
            print(Fore.YELLOW + "Debe ser mayor a 0." + Style.RESET_ALL)
        except ValueError:
            print(Fore.RED + "Precio inválido." + Style.RESET_ALL)


def ingresa_valida_cantidad():
    """
    Solicita y valida una cantidad entera mayor o igual a 0
    """
    while True:
        try:
            cantidad = int(input("Ingrese la cantidad: "))
            if cantidad >= 0:
                return cantidad
            print(Fore.RED + "No puede ser negativa." + Style.RESET_ALL)
        except ValueError:
            print(Fore.RED + "Debe ingresar un entero." + Style.RESET_ALL)


def ingresa_valida_id():
    """
    Solicita un ID válido.
    El valor 0 se utiliza para cancelar la operación
    """
    while True:
        try:
            id_producto = int(input("Ingrese el id del producto a eliminar (0 para cancelar): "))
            if id_producto >= 0:
                return id_producto
            print(Fore.RED + "El ID no puede ser negativo." + Style.RESET_ALL)
        except ValueError:
            print(Fore.RED + "Debe ingresar un entero." + Style.RESET_ALL)


# ---------- REGISTRAR PRODUCTO ----------

def registrar_producto(cursor, conexion):
    """
    Registra un nuevo producto en la base de datos
    Devuelve True si se registró correctamente, False si se canceló
    """
    nombre = ingresa_estandariza_texto("Nombre del producto (Enter para cancelar): ")

    if nombre == "":
        print(Fore.CYAN + "Operación cancelada." + Style.RESET_ALL)
        return False

    cursor.execute("SELECT 1 FROM productos WHERE nombre = ?", (nombre,))
    if cursor.fetchone():
        print(Fore.RED + "El producto ya existe." + Style.RESET_ALL)
        return False

    descripcion = input("Descripción (opcional): ").strip() or None
    precio = ingresa_valida_precio()
    cantidad = ingresa_valida_cantidad()
    categoria = input("Categoría: ").strip().title()

    cursor.execute(
        "INSERT INTO productos (nombre, descripcion, precio, cantidad, categoria) VALUES (?, ?, ?, ?, ?)",
        (nombre, descripcion, precio, cantidad, categoria)
    )
    conexion.commit()

    print(Fore.GREEN + "Producto registrado correctamente." + Style.RESET_ALL)
    return True


# ---------- MOSTRAR PRODUCTOS ----------

def mostrar_productos(cursor):
    """
    Muestra todos los productos almacenados
    """
    cursor.execute(
        "SELECT id, nombre, descripcion, categoria, cantidad, precio FROM productos"
    )
    productos = cursor.fetchall()

    if not productos:
        print(Fore.YELLOW + "La lista se encuentra vacía" + Style.RESET_ALL)
        return

    print(Fore.MAGENTA + "\n--- LISTADO DE PRODUCTOS ---\n" + Style.RESET_ALL)

    for id_prod, nombre, descripcion, categoria, cantidad, precio in productos:
        print(
            f"ID: {id_prod}\n"
            f"Nombre     : {nombre}\n"
            f"Descripción: {descripcion or 'Sin descripción'}\n"
            f"Categoría  : {categoria or 'Sin categoría'}\n"
            f"Cantidad   : {cantidad}\n"
            f"Precio     : ${precio:.2f}\n"
            + "-" * 30
        )


def buscar_producto_por_id(cursor):
    """
    Busca y muestra un producto según su ID
    """
    try:
        id_prod = int(input("Ingrese ID: "))
    except ValueError:
        print(Fore.RED + "ID inválido." + Style.RESET_ALL)
        return

    cursor.execute("SELECT * FROM productos WHERE id = ?", (id_prod,))
    producto = cursor.fetchone()

    if producto:
        print(Fore.GREEN + "\nProducto encontrado:" + Style.RESET_ALL)
        print(
            f"ID: {producto[0]}\n"
            f"Nombre: {producto[1]}\n"
            f"Desc: {producto[2]}\n"
            f"Cant: {producto[3]}\n"
            f"Precio: ${producto[4]:.2f}\n"
            f"Cat: {producto[5]}"
        )
    else:
        print(Fore.YELLOW + "No existe ese producto." + Style.RESET_ALL)


def buscar_producto_por_nombre(cursor):
    """
    Busca productos que coincidan parcialmente con un nombre
    """
    nombre = ingresa_estandariza_texto("Ingrese el nombre del producto: ")

    if nombre == "":
        print(Fore.CYAN + "Búsqueda cancelada." + Style.RESET_ALL)
        return

    cursor.execute(
        "SELECT id, nombre, descripcion, categoria, cantidad, precio FROM productos WHERE nombre LIKE ?",
        (f"%{nombre}%",)
    )
    productos = cursor.fetchall()

    if productos:
        print(Fore.GREEN + "\nResultados encontrados:\n" + Style.RESET_ALL)
        for id_prod, nombre, descripcion, categoria, cantidad, precio in productos:
            print(
                f"ID: {id_prod}\n"
                f"Nombre     : {nombre}\n"
                f"Descripción: {descripcion or 'Sin descripción'}\n"
                f"Categoría  : {categoria or 'Sin categoría'}\n"
                f"Cantidad   : {cantidad}\n"
                f"Precio     : ${precio:.2f}\n"
                + "-" * 30
            )
    else:
        print(Fore.YELLOW + "No se encontraron productos con ese nombre." + Style.RESET_ALL)


def mostrar_productos_por_categoria(cursor):
    """
    Muestra los productos pertenecientes a una categoría específica
    """
    categoria = input("Ingrese la categoría: ").strip().title()

    if categoria == "":
        print(Fore.CYAN + "Operación cancelada." + Style.RESET_ALL)
        return

    cursor.execute(
        "SELECT id, nombre, descripcion, cantidad, precio FROM productos WHERE categoria = ?",
        (categoria,)
    )
    productos = cursor.fetchall()

    if productos:
        print(Fore.MAGENTA + f"\nProductos en la categoría '{categoria}':\n" + Style.RESET_ALL)
        for id_prod, nombre, descripcion, cantidad, precio in productos:
            print(
                f"ID: {id_prod}\n"
                f"Nombre     : {nombre}\n"
                f"Descripción: {descripcion or 'Sin descripción'}\n"
                f"Cantidad   : {cantidad}\n"
                f"Precio     : ${precio:.2f}\n"
                + "-" * 30
            )
    else:
        print(Fore.YELLOW + "No hay productos en esa categoría." + Style.RESET_ALL)


# ---------- ACTUALIZAR / ELIMINAR / REPORTE ----------

def actualizar_productos(cursor, conexion):
    """
    Permite actualizar todos los campos de un producto existente
    """
    id_prod = ingresa_valida_id()

    if id_prod == 0:
        print(Fore.CYAN + "Operación cancelada." + Style.RESET_ALL)
        return False

    cursor.execute(
        "SELECT nombre, descripcion, cantidad, precio, categoria FROM productos WHERE id = ?",
        (id_prod,)
    )
    producto = cursor.fetchone()

    if not producto:
        print(Fore.YELLOW + "Producto inexistente." + Style.RESET_ALL)
        return False

    nombre_actual, desc_actual, cant_actual, precio_actual, cat_actual = producto

    print(Fore.CYAN + "\nDeje vacío y presione Enter para mantener el valor actual\n" + Style.RESET_ALL)

    nombre = input(f"Nombre [{nombre_actual}]: ").strip().title() or nombre_actual
    descripcion = input(f"Descripción [{desc_actual or 'Sin descripción'}]: ").strip() or desc_actual

    try:
        cantidad_input = input(f"Cantidad [{cant_actual}]: ").strip()
        cantidad = int(cantidad_input) if cantidad_input else cant_actual
        if cantidad < 0:
            raise ValueError
    except ValueError:
        print(Fore.RED + "Cantidad inválida." + Style.RESET_ALL)
        return False

    try:
        precio_input = input(f"Precio [{precio_actual}]: ").strip()
        precio = float(precio_input) if precio_input else precio_actual
        if precio <= 0:
            raise ValueError
    except ValueError:
        print(Fore.RED + "Precio inválido." + Style.RESET_ALL)
        return False

    categoria = input(f"Categoría [{cat_actual or 'Sin categoría'}]: ").strip().title() or cat_actual

    cursor.execute(
        """
        UPDATE productos
        SET nombre = ?, descripcion = ?, cantidad = ?, precio = ?, categoria = ?
        WHERE id = ?
        """,
        (nombre, descripcion, cantidad, precio, categoria, id_prod)
    )
    conexion.commit()

    print(Fore.GREEN + "Producto actualizado correctamente." + Style.RESET_ALL)
    return True


def eliminar_productos(cursor, conexion):
    """
    Elimina un producto según su ID con confirmación previa
    """
    id_producto = ingresa_valida_id()

    if id_producto == 0:
        print(Fore.CYAN + "Operación cancelada. Volviendo al menú principal." + Style.RESET_ALL)
        return False

    cursor.execute("SELECT 1 FROM productos WHERE id = ?", (id_producto,))
    if not cursor.fetchone():
        print(Fore.RED + "No existe el producto." + Style.RESET_ALL)
        return False

    if input("¿Confirmar eliminación? (s/n): ").lower().strip() == "s":
        cursor.execute("DELETE FROM productos WHERE id = ?", (id_producto,))
        conexion.commit()
        print(Fore.GREEN + "Producto eliminado." + Style.RESET_ALL)
        return True

    print(Fore.CYAN + "Operación cancelada. Volviendo al menú principal." + Style.RESET_ALL)
    return False


def reporte_productos(cursor):
    """
    Muestra productos cuya cantidad sea menor o igual a un mínimo indicado
    """
    try:
        minimo = int(input("Cantidad mínima: "))
    except ValueError:
        print(Fore.RED + "Valor inválido." + Style.RESET_ALL)
        return

    cursor.execute(
        "SELECT id, nombre, cantidad FROM productos WHERE cantidad <= ?",
        (minimo,)
    )
    productos = cursor.fetchall()

    if productos:
        print(Fore.MAGENTA + "\n--- REPORTE DE STOCK BAJO ---" + Style.RESET_ALL)
        print("ID  | Nombre           | Cantidad")
        print("-" * 35)

        for id_prod, nombre, cantidad in productos:
            print(f"{id_prod:<3} | {nombre:<15} | {cantidad}")
    else:
        print(Fore.YELLOW + "No hay productos con stock bajo." + Style.RESET_ALL)
