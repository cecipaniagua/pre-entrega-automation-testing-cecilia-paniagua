# 🧪 SauceDemo — Automatización de Testing con Selenium + Pytest

Proyecto de automatización de pruebas funcionales sobre [saucedemo.com](https://www.saucedemo.com), desarrollado como pre-entrega del curso de **Automation Testing**.

---

## 📌 Propósito del Proyecto

Demostrar el uso de **Selenium WebDriver** junto con **Pytest** para automatizar y validar los flujos principales de una aplicación web de e-commerce demo. El proyecto cubre tres módulos funcionales:

| Módulo | Descripción |
|--------|-------------|
| 🔐 Login | Autenticación con credenciales válidas e inválidas |
| 🛒 Catálogo | Verificación del inventario, título y elementos de UI |
| 🧺 Carrito | Agregar productos, verificar contador y contenido del carrito |

---

## 🗂️ Estructura del Proyecto

```
pre-entrega-automation-testing/
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Fixtures de Pytest (driver, login automático)
│   └── test_saucedemo.py    # Suite completa de tests (3 módulos)
│
├── utils/
│   ├── __init__.py
│   └── helpers.py           # Funciones auxiliares reutilizables
│
├── reports/                 # Reporte HTML generado + capturas de fallos
├── datos/                   # Datos externos (CSV/JSON, si aplica)
│
├── pytest.ini               # Configuración global de Pytest
├── requirements.txt         # Dependencias del proyecto
├── .gitignore
└── README.md
```

---

## ⚙️ Tecnologías Utilizadas

| Herramienta | Versión mínima | Uso |
|---|---|---|
| **Python** | 3.9+ | Lenguaje principal |
| **Selenium WebDriver** | 4.18+ | Automatización del navegador |
| **Pytest** | 8.0+ | Framework de testing |
| **pytest-html** | 4.1+ | Generación de reportes HTML |
| **webdriver-manager** | 4.0+ | Gestión automática de ChromeDriver |
| **Git / GitHub** | — | Control de versiones |

---

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/cecipaniagua/pre-entrega-automation-testing-cecilia-paniagua.git
cd pre-entrega-automation-testing-cecilia-paniagua
```

### 2. Crear y activar un entorno virtual

```bash
# Crear entorno virtual
python -m venv venv
```

```bash
# Activar en macOS/Linux
source venv/bin/activate
```

```powershell
# Activar en Windows (PowerShell)
venv\Scripts\Activate.ps1

# Si aparece error de permisos, ejecutar primero:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

```cmd
# Activar en Windows (CMD)
venv\Scripts\activate.bat
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

> **Requisito:** Tener **Google Chrome** instalado. `webdriver-manager` descarga ChromeDriver automáticamente.

---

## ▶️ Ejecución de los Tests

### Ejecutar toda la suite (con reporte HTML)

```bash
pytest tests/test_saucedemo.py -v --html=reports/reporte.html
```

### Ejecutar un módulo específico

```bash
# Solo tests de Login
pytest tests/test_saucedemo.py::TestLogin -v

# Solo tests de Catálogo
pytest tests/test_saucedemo.py::TestCatalogo -v

# Solo tests de Carrito
pytest tests/test_saucedemo.py::TestCarrito -v
```

### Ejecutar con el perfil de pytest.ini (configuración por defecto)

```bash
pytest
```

---

## 📊 Reporte HTML

El reporte se genera automáticamente en `reports/reporte.html` al ejecutar los tests.

```bash
pytest tests/test_saucedemo.py -v --html=reports/reporte.html --self-contained-html
```

Abre el archivo `reports/reporte.html` en tu navegador para ver:
- ✅ Tests pasados
- ❌ Tests fallidos con traceback
- 📸 Capturas de pantalla en caso de fallo

---

## 🧩 Descripción de los Tests

### 🔐 `TestLogin` — Módulo 1: Autenticación

| Test | Descripción |
|------|-------------|
| `test_login_exitoso_redirige_a_inventario` | Valida que el login redirige a `/inventory.html` |
| `test_login_exitoso_muestra_titulo_products` | Valida que el encabezado "Products" sea visible |
| `test_login_fallido_muestra_error` | Valida que credenciales inválidas muestren error |

### 🛒 `TestCatalogo` — Módulo 2: Inventario

| Test | Descripción |
|------|-------------|
| `test_titulo_pagina_inventario_es_correcto` | Verifica que el título de la pestaña sea "Swag Labs" |
| `test_hay_productos_visibles_en_inventario` | Verifica presencia de al menos 1 producto |
| `test_primer_producto_tiene_nombre_y_precio` | Lista nombre y precio del primer producto |
| `test_menu_hamburguesa_esta_presente` | Valida que el menú de navegación esté visible |
| `test_filtro_de_productos_esta_presente` | Valida que el selector de filtros esté disponible |
| `test_icono_carrito_esta_presente` | Valida que el ícono del carrito esté en el header |

### 🧺 `TestCarrito` — Módulo 3: Carrito de Compras

| Test | Descripción |
|------|-------------|
| `test_agregar_producto_incrementa_contador_carrito` | Badge pasa de 0 a 1 al agregar producto |
| `test_producto_aparece_en_pagina_carrito` | El producto agregado aparece en `/cart.html` |
| `test_boton_add_cambia_a_remove_al_agregar` | El botón cambia a "Remove" tras agregar |
| `test_carrito_vacio_no_muestra_badge` | Badge no visible con carrito vacío |

---

## 🏗️ Decisiones de Diseño

- **`conftest.py`**: centraliza fixtures, garantizando que cada test inicie con un driver limpio (`scope="function"`), por lo que los tests son **completamente independientes**.
- **`helpers.py`**: todas las acciones reutilizables (login, captura, carrito) están extraídas para mantener los tests limpios y legibles.
- **Esperas explícitas**: se usa `WebDriverWait` en lugar de `time.sleep()` para robustez y velocidad.
- **Capturas automáticas**: ante fallos, `conftest.py` guarda una imagen en `reports/failures/`.

---

## 👤 Credenciales de Prueba

| Usuario | Contraseña | Tipo |
|---------|-----------|------|
| `standard_user` | `secret_sauce` | ✅ Usuario válido |
| `locked_out_user` | `secret_sauce` | 🔒 Usuario bloqueado |
| `problem_user` | `secret_sauce` | ⚠️ Usuario con bugs |

---

## 📝 Licencia

Proyecto académico — Curso de Automation Testing.
