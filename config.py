# _*_ coding: utf-8 _*_
"""
Módulo de Configuración del sistema.

Centralizaa la configuración del sistema, incluyendo rutas, constantes y variables de entorno.

¿Por qué usar Path en lugar de strings es mejor?
Respuesta: Funciona igual en Windows, Mac y Linux sin cambiar código.

¿Qué pasa si intento hacer DATABASE_PATH = "otra_ruta"?
Respuesta: Con Final, los type checkers te advertirán que no deberías modificarlo.

¿Por qué crear directorios automáticamente?
Respuesta: Para que el programa funcione en la primera ejecución sin errores de "directorio no encontrado".

"""
import sys
import os
from pathlib import Path
from typing import Final # CONSTANTES INMUTABLES  Final - indica que una variable no debe cambiar su valor
# Los type checkers (mypy, pyright) advertirán si intentas cambiarla

### MANEJO MODERNO DE RUTAS Y DIRECTORIOS

# Directorio raiz del proyecto
# Independiente del sistema operativo (Windows usa \, Linux /)
ROOT_DIR: Final[Path] = Path(__file__).parent.absolute()

# Directorio de datos
DATA_DIR: Final[Path] = ROOT_DIR / 'data'

# Detectar si estamos en modo testing
IS_TESTING: Final[bool] = 'pytest' in sys.modules or 'pytest' in sys.argv[0]

# Ruta de la base de datos segun el entorno
# Operador / para concatenar rutas: ROOT_DIR / "data"
if IS_TESTING:
    DATABASE_PATH: Final[Path] = ROOT_DIR / 'test' / 'clientes.csv'
else:
    DATABASE_PATH: Final[Path] = DATA_DIR / 'clientes.csv'
    
# Creación de directorios segura, exist_ok=True: No falla si el directorio ya existe
# Evita el error común FileExistsError
DATA_DIR.mkdir(exist_ok=True)
if IS_TESTING:
    (ROOT_DIR / 'test').mkdir(exist_ok=True)
    
# Configuración de logging
# Type Hints - Anotaciones de tipo, documentan el tipo de dato esperado de una variable
# detectan errores en tiempo de desarrollo
#  Variables de entorno, lee las variables del S.O, Patrón estándar para configuración sensible (passwords, API keys)
LOG_LEVEL: Final[str] = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE: Final[Path] = ROOT_DIR / 'logs' / 'app.log'

# Crear directorio de logs si no existe
LOG_FILE.parent.mkdir(exist_ok=True)

# Configuración de la aplicación
APP_NAME: Final[str] = "Gestor de Clientes"
APP_VERSION: Final[str] = "2.0.0"

# Configuración de validación de RUT chileno
# Acepta formatos 12345678-9, 12.345.678-K, 1234567-8
RUT_PATTERN: Final[str] = r'^\d{1,2}\.?\d{3}\.?\d{3}-[\dkK]$'
RUT_MIN_DIGITS: Final[int] = 7   # Minimo de digitos sin DV
RUT_MAX_DIGITS: Final[int] = 8   # Maximo de digitos sin DV

# Configuración de nombres
NOMBRE_MIN_LENGTH: Final[int] = 2
NOMBRE_MAX_LENGTH: Final[int] = 50 # Aumentado el maximo para nombres compuestos

# Configuración CSV
CSV_DELIMITER: Final[str] = ';'
CSV_ENCODING: Final[str] = 'utf-8'
