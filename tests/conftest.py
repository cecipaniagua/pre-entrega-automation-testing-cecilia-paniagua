"""
conftest.py - Configuración global de Pytest y fixtures compartidos.
Las fixtures definidas aquí están disponibles para todos los archivos de test.
"""

import os
import sys
import pytest

# Asegura que el directorio raíz del proyecto esté en el path de Python
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.helpers import get_driver, do_login, take_screenshot


# ──────────────────────────────────────────────
# Fixture: driver base (sin login)
# ──────────────────────────────────────────────
@pytest.fixture(scope="function")
def driver():
    """
    Levanta una instancia de ChromeDriver antes de cada test y la cierra al finalizar.
    Toma una captura automática si el test falla.
    Scope 'function' garantiza independencia entre tests.
    """
    web_driver = get_driver(headless=False)
    yield web_driver

    # Teardown
    web_driver.quit()


# ──────────────────────────────────────────────
# Fixture: driver con sesión iniciada
# ──────────────────────────────────────────────
@pytest.fixture(scope="function")
def logged_in_driver(driver, request):
    """
    Extiende la fixture 'driver' realizando el login automáticamente.
    En caso de fallo toma captura de pantalla y la adjunta al reporte HTML.
    """
    do_login(driver)
    yield driver

    # Captura automática ante fallos
    if request.node.rep_call.failed if hasattr(request.node, "rep_call") else False:
        take_screenshot(driver, request.node.name, folder="reports/failures")


# ──────────────────────────────────────────────
# Hook: marca el resultado del call para la fixture
# ──────────────────────────────────────────────
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Almacena el resultado de cada fase del test en el nodo para uso en fixtures."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
