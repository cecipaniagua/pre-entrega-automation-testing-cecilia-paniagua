"""
helpers.py - Funciones auxiliares para la automatización de SauceDemo
Contiene utilidades reutilizables para los tests: configuración del driver,
capturas de pantalla, esperas explícitas y acciones comunes.
"""

import os
import time
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


# ──────────────────────────────────────────────
# Constantes del sitio
# ──────────────────────────────────────────────
BASE_URL = "https://www.saucedemo.com"
INVENTORY_URL = f"{BASE_URL}/inventory.html"
CART_URL = f"{BASE_URL}/cart.html"

VALID_USER = "standard_user"
VALID_PASSWORD = "secret_sauce"

DEFAULT_TIMEOUT = 10  # segundos para esperas explícitas


# ──────────────────────────────────────────────
# Configuración del WebDriver
# ──────────────────────────────────────────────
def get_driver(headless: bool = True) -> webdriver.Chrome:
    """
    Crea y retorna una instancia de ChromeDriver configurada.

    Args:
        headless: Si True, ejecuta el navegador en modo headless (sin UI).

    Returns:
        Instancia de webdriver.Chrome lista para usar.
    """
    chrome_options = Options()

    if headless:
        chrome_options.add_argument("--headless=new")

    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--log-level=3")  # Reduce logs de Chrome

    driver = webdriver.Chrome(options=chrome_options)
    driver.implicitly_wait(5)
    return driver


# ──────────────────────────────────────────────
# Acciones de Login
# ──────────────────────────────────────────────
def do_login(driver: webdriver.Chrome,
             username: str = VALID_USER,
             password: str = VALID_PASSWORD) -> None:
    """
    Navega a la página de login y realiza el proceso de autenticación.

    Args:
        driver:   Instancia activa del WebDriver.
        username: Nombre de usuario (default: standard_user).
        password: Contraseña (default: secret_sauce).
    """
    driver.get(BASE_URL)

    # Espera explícita hasta que el campo de usuario sea visible
    wait = WebDriverWait(driver, DEFAULT_TIMEOUT)
    username_field = wait.until(
        EC.visibility_of_element_located((By.ID, "user-name"))
    )

    username_field.clear()
    username_field.send_keys(username)

    password_field = driver.find_element(By.ID, "password")
    password_field.clear()
    password_field.send_keys(password)

    login_button = driver.find_element(By.ID, "login-button")
    login_button.click()


# ──────────────────────────────────────────────
# Esperas explícitas
# ──────────────────────────────────────────────
def wait_for_url(driver: webdriver.Chrome,
                 partial_url: str,
                 timeout: int = DEFAULT_TIMEOUT) -> bool:
    """
    Espera hasta que la URL actual contenga el fragmento indicado.

    Args:
        driver:      Instancia activa del WebDriver.
        partial_url: Fragmento de URL a esperar.
        timeout:     Tiempo máximo de espera en segundos.

    Returns:
        True si la URL contiene el fragmento, False si se agota el tiempo.
    """
    try:
        WebDriverWait(driver, timeout).until(
            EC.url_contains(partial_url)
        )
        return True
    except TimeoutException:
        return False


def wait_for_element(driver: webdriver.Chrome,
                     by: By,
                     locator: str,
                     timeout: int = DEFAULT_TIMEOUT):
    """
    Espera hasta que un elemento sea visible en el DOM.

    Args:
        driver:  Instancia activa del WebDriver.
        by:      Estrategia de localización (By.ID, By.CSS_SELECTOR, etc.).
        locator: Valor del localizador.
        timeout: Tiempo máximo de espera en segundos.

    Returns:
        El WebElement encontrado.

    Raises:
        TimeoutException: Si el elemento no aparece dentro del timeout.
    """
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located((by, locator))
    )


# ──────────────────────────────────────────────
# Acciones de Carrito
# ──────────────────────────────────────────────
def get_cart_count(driver: webdriver.Chrome) -> int:
    """
    Lee el número del badge del carrito de forma inmediata (sin espera).
    Ideal para verificar que el carrito esté vacío.

    Args:
        driver: Instancia activa del WebDriver.

    Returns:
        Cantidad de items en el carrito, o 0 si el badge no está visible.
    """
    try:
        badge = driver.find_element(By.CLASS_NAME, "shopping_cart_badge")
        return int(badge.text)
    except NoSuchElementException:
        return 0


def wait_for_cart_count(driver: webdriver.Chrome,
                        expected: int,
                        timeout: int = DEFAULT_TIMEOUT) -> int:
    """
    Espera hasta que el badge del carrito muestre el valor esperado.
    Usar después de acciones como 'Add to cart' para tolerar latencia del DOM.

    Args:
        driver:   Instancia activa del WebDriver.
        expected: Valor esperado en el badge (ej. 1 tras agregar un producto).
        timeout:  Segundos máximos de espera.

    Returns:
        El valor real del badge, o 0 si no aparece en el tiempo dado.
    """
    try:
        WebDriverWait(driver, timeout).until(
            EC.text_to_be_present_in_element(
                (By.CLASS_NAME, "shopping_cart_badge"), str(expected)
            )
        )
        return int(driver.find_element(By.CLASS_NAME, "shopping_cart_badge").text)
    except TimeoutException:
        return 0


def add_first_product_to_cart(driver: webdriver.Chrome) -> str:
    """
    Hace clic en el botón 'Add to cart' del primer producto listado.

    Args:
        driver: Instancia activa del WebDriver.

    Returns:
        Nombre del producto añadido al carrito.
    """
    # Obtener nombre del primer producto
    first_product_name = driver.find_element(
        By.CLASS_NAME, "inventory_item_name"
    ).text

    # Hacer clic en su botón "Add to cart"
    add_button = driver.find_element(
        By.CSS_SELECTOR, ".inventory_item button"
    )
    add_button.click()

    return first_product_name


# ──────────────────────────────────────────────
# Capturas de pantalla
# ──────────────────────────────────────────────
def take_screenshot(driver: webdriver.Chrome,
                    test_name: str,
                    folder: str = "reports") -> str:
    """
    Guarda una captura de pantalla del estado actual del navegador.

    Args:
        driver:    Instancia activa del WebDriver.
        test_name: Nombre descriptivo para identificar la captura.
        folder:    Carpeta de destino para las imágenes.

    Returns:
        Ruta completa del archivo guardado.
    """
    os.makedirs(folder, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{folder}/{test_name}_{timestamp}.png"
    driver.save_screenshot(filename)
    print(f"  📸 Captura guardada: {filename}")
    return filename


# ──────────────────────────────────────────────
# Información de productos
# ──────────────────────────────────────────────
def get_first_product_info(driver: webdriver.Chrome) -> dict:
    """
    Extrae nombre y precio del primer producto visible en el inventario.

    Args:
        driver: Instancia activa del WebDriver.

    Returns:
        Diccionario con keys 'name' y 'price' (str).
    """
    name = driver.find_element(By.CLASS_NAME, "inventory_item_name").text
    price = driver.find_element(By.CLASS_NAME, "inventory_item_price").text
    return {"name": name, "price": price}