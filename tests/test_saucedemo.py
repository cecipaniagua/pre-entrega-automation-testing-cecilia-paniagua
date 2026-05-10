"""
test_saucedemo.py - Suite principal de tests automatizados para SauceDemo.

Cubre los tres módulos obligatorios de la pre-entrega:
  1. Automatización de Login
  2. Navegación y Verificación del Catálogo
  3. Interacción con Productos (Carrito)

Ejecución:
    pytest tests/test_saucedemo.py -v --html=reports/reporte.html
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from utils.helpers import (
    BASE_URL,
    INVENTORY_URL,
    CART_URL,
    VALID_USER,
    VALID_PASSWORD,
    DEFAULT_TIMEOUT,
    do_login,
    wait_for_url,
    wait_for_element,
    get_cart_count,
    wait_for_cart_count,
    add_first_product_to_cart,
    get_first_product_info,
    take_screenshot,
)


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO 1 — Automatización de Login
# ══════════════════════════════════════════════════════════════════════════════

class TestLogin:
    """Tests relacionados con el flujo de autenticación."""

    def test_login_exitoso_redirige_a_inventario(self, driver):
        """
        Verifica que al ingresar credenciales válidas la URL cambia a /inventory.html.
        Criterio: espera explícita + validación de URL.
        """
        # Acción: realizar login con credenciales válidas
        do_login(driver, VALID_USER, VALID_PASSWORD)

        # Validación 1: la URL debe contener /inventory.html
        url_ok = wait_for_url(driver, "/inventory.html")
        assert url_ok, (
            f"El login no redirigió a /inventory.html. URL actual: {driver.current_url}"
        )

    def test_login_exitoso_muestra_titulo_products(self, driver):
        """
        Verifica que tras el login aparezca el encabezado 'Products' o 'Swag Labs'.
        Criterio: validación de texto visible en la página de inventario.
        """
        do_login(driver, VALID_USER, VALID_PASSWORD)
        wait_for_url(driver, "/inventory.html")

        # Validación: el título de la sección debe existir
        titulo_element = wait_for_element(driver, By.CLASS_NAME, "title")
        titulo_text = titulo_element.text

        assert "Products" in titulo_text or "Swag Labs" in driver.title, (
            f"Texto esperado 'Products' no encontrado. Título visible: '{titulo_text}'"
        )

    def test_login_fallido_muestra_error(self, driver):
        """
        Verifica que credenciales inválidas muestren un mensaje de error.
        Garantiza que el flujo de error esté controlado.
        """
        do_login(driver, "usuario_invalido", "password_invalido")

        error_element = wait_for_element(
            driver, By.CSS_SELECTOR, "[data-test='error']"
        )
        assert error_element.is_displayed(), "El mensaje de error no se mostró."
        assert len(error_element.text) > 0, "El mensaje de error está vacío."


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO 2 — Navegación y Verificación del Catálogo
# ══════════════════════════════════════════════════════════════════════════════

class TestCatalogo:
    """Tests de navegación y verificación del catálogo de productos."""

    def test_titulo_pagina_inventario_es_correcto(self, logged_in_driver):
        """
        Verifica que el título de la página de inventario sea 'Swag Labs'.
        Criterio mínimo: valida título.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        titulo_pagina = driver.title
        assert "Swag Labs" in titulo_pagina, (
            f"Título esperado 'Swag Labs', obtenido: '{titulo_pagina}'"
        )

    def test_hay_productos_visibles_en_inventario(self, logged_in_driver):
        """
        Verifica que exista al menos un producto listado en la página de inventario.
        Criterio mínimo: valida presencia de productos.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        productos = driver.find_elements(By.CLASS_NAME, "inventory_item")
        cantidad = len(productos)

        assert cantidad >= 1, (
            f"Se esperaba al menos 1 producto, se encontraron: {cantidad}"
        )
        print(f"\n  ✅ Productos encontrados en inventario: {cantidad}")

    def test_primer_producto_tiene_nombre_y_precio(self, logged_in_driver):
        """
        Lista el nombre y precio del primer producto del catálogo.
        Criterio mínimo: lista nombre/precio del primero.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        info = get_first_product_info(driver)

        assert len(info["name"]) > 0, "El nombre del primer producto está vacío."
        assert "$" in info["price"], (
            f"El precio no tiene formato esperado (con $). Precio: '{info['price']}'"
        )
        print(f"\n  🛍️  Primer producto → Nombre: '{info['name']}' | Precio: {info['price']}")

    def test_menu_hamburguesa_esta_presente(self, logged_in_driver):
        """
        Valida que el botón de menú (hamburger menu) esté disponible en el inventario.
        Criterio: elementos importantes de la UI están presentes.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        menu_button = wait_for_element(driver, By.ID, "react-burger-menu-btn")
        assert menu_button.is_displayed(), "El botón de menú hamburguesa no está visible."

    def test_filtro_de_productos_esta_presente(self, logged_in_driver):
        """
        Valida que el selector de filtros esté disponible en la página de inventario.
        Criterio: elementos importantes de la UI están presentes.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        filtro = wait_for_element(
            driver, By.CLASS_NAME, "product_sort_container"
        )
        assert filtro.is_displayed(), "El selector de filtros no está visible."

    def test_icono_carrito_esta_presente(self, logged_in_driver):
        """
        Verifica que el ícono del carrito de compras esté visible en el header.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        carrito_icon = wait_for_element(
            driver, By.CLASS_NAME, "shopping_cart_link"
        )
        assert carrito_icon.is_displayed(), "El ícono del carrito no está visible."


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO 3 — Interacción con Productos (Carrito)
# ══════════════════════════════════════════════════════════════════════════════

class TestCarrito:
    """Tests de interacción con el carrito de compras."""

    def test_agregar_producto_incrementa_contador_carrito(self, logged_in_driver):
        """
        Verifica que añadir un producto al carrito incremente el badge de cantidad.
        Criterio mínimo: agrega primer producto + verifica ítem en carrito.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        # Estado inicial del carrito
        contador_antes = get_cart_count(driver)
        assert contador_antes == 0, (
            f"Se esperaba el carrito vacío (0), tenía: {contador_antes}"
        )

        # Acción: agregar el primer producto
        nombre_producto = add_first_product_to_cart(driver)
        print(f"\n  🛒 Producto agregado: '{nombre_producto}'")

        # Validación: esperar explícitamente a que el badge muestre 1
        # (el DOM puede tardar un instante en actualizarse tras el clic)
        contador_despues = wait_for_cart_count(driver, expected=1)
        assert contador_despues == 1, (
            f"Se esperaba contador = 1, se obtuvo: {contador_despues}"
        )

    def test_producto_aparece_en_pagina_carrito(self, logged_in_driver):
        """
        Navega al carrito y verifica que el producto añadido esté listado correctamente.
        Criterio mínimo: verifica ítem en carrito.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        # Agregar el primer producto y recordar su nombre
        nombre_producto = add_first_product_to_cart(driver)

        # Navegar al carrito
        driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
        wait_for_url(driver, "/cart.html")

        # Validar que la URL cambió correctamente
        assert "/cart.html" in driver.current_url, (
            f"No se navegó al carrito. URL actual: {driver.current_url}"
        )

        # Validar que el producto está en el carrito
        items_en_carrito = driver.find_elements(By.CLASS_NAME, "cart_item")
        assert len(items_en_carrito) >= 1, "No se encontraron productos en el carrito."

        # Validar que el nombre del producto coincide
        nombre_en_carrito = driver.find_element(
            By.CLASS_NAME, "inventory_item_name"
        ).text
        assert nombre_en_carrito == nombre_producto, (
            f"Nombre en carrito ('{nombre_en_carrito}') "
            f"no coincide con el agregado ('{nombre_producto}')."
        )
        print(f"\n  ✅ '{nombre_en_carrito}' encontrado en el carrito correctamente.")

    def test_boton_add_cambia_a_remove_al_agregar(self, logged_in_driver):
        """
        Verifica que el botón 'Add to cart' cambie a 'Remove' tras agregar el producto.
        Comportamiento esperado de la UI de SauceDemo.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        # Agregar el producto
        add_first_product_to_cart(driver)

        # Buscar el botón que ahora debería decir "Remove"
        remove_button = driver.find_element(
            By.CSS_SELECTOR, ".inventory_item button"
        )
        button_text = remove_button.text.upper()

        assert "REMOVE" in button_text, (
            f"Se esperaba botón 'Remove', se encontró: '{remove_button.text}'"
        )

    def test_carrito_vacio_no_muestra_badge(self, logged_in_driver):
        """
        Verifica que sin productos agregados el badge del carrito no sea visible.
        Test de estado base.
        """
        driver = logged_in_driver
        wait_for_url(driver, "/inventory.html")

        contador = get_cart_count(driver)
        assert contador == 0, (
            f"El carrito debería estar vacío al iniciar, tiene: {contador} ítems."
        )