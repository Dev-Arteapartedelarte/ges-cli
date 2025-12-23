# _*_ coding: utf-8 _*_

"""
Módulo de funciones auxiliares.

Contiene utilidades para validación de RUT chileno, limpieza de pantalla,
y otras funciones de apoyo.
"""
import os
import re
import platform
# Type Hints Avanzados
from typing import Optional, List, Any


def limpiar_pantalla() -> None:
    """Limpia la pantalla de la consola segun el S.O."""
    
    sistema_operativo = platform.system()
    if sistema_operativo == "Windows":
        os.system('cls')
    else:
        os.system('clear')
        
# Optional[str] = str | None (Python 3.10+)
# List[Any] = Lista que contiene cualquier tipo de dato
def leer_texto(
    longitud_min: int = 0, 
    longitud_max: int = 100, 
    mensaje: Optional[str] = None
) -> str: # Retorna str
    
    """
    Lee una cadena de texto desde la entrada estándar con validación de longitud.
    
    Args:
        longitud_min (int): Longitud mínima requerida.
        longitud_max (int): Longitud máxima permitida.
        mensaje (Optional[str]): Mensaje opcional a mostrar antes de la entrada.
        
    Returns:
        str: La cadena de texto ingresada por el usuario validada.
        
    Ejemplo:
        nombre = leer_texto(2, 50, "Ingrese su nombre:")
    """
    
    if mensaje:
        print(mensaje) 
    
    while True:
        texto = input("> ").strip() # Elimina espacios en blanco al inicio y final
        if longitud_min <= len(texto) <= longitud_max:
            return texto
        print(f"Error: El texto debe tener entre {longitud_min} y {longitud_max} caracteres.")
        

def limpiar_rut(rut: str) -> str:
    """
    Limpia el RUT chileno de puntos y guiones.
    
    Args:
        rut : RUT con formato.
        
    Returns:
        str: RUT limpio sin puntos ni guiones ('123456789').
        
    Ejemplo:
        limpiar_rut("12.345.678-9")  # Devuelve "123456789"
    """
    # Regex para Limpiar RUT
    # [.\-]: Busca puntos . o guiones -
    # '': Los reemplaza por nada (elimina)
    # Resultado: "12.345.678-9" → "123456789"
    return re.sub(r'[.\-]', '', rut).upper() # Elimina puntos y guiones, convierte a mayúscula


def calcular_dv(rut_sin_dv: str) -> str:
    """
    Calcula el dígito verificador (DV) del RUT chileno usando el algoritmo Módulo 11.
    
    Algoritmo:
    1. Multiplicar cada dígito (de derecha a izquierda) por la serie: 2,3,4,5,6,7,2,3,4...
    2. Sumar todos los productos
    3. Dividir la suma por 11 y obtener el resto
    4. Restar el resto de 11
    5. Si el resultado es 11 → '0', si es 10 → 'K', sino → el número mismo
    
    Args:
        rut_sin_dv : RUT limpio sin DV (solo números)

    Returns:
        str: El dígito verificador ('0'-'9' o 'K')
    
    Ejemplo:
        calcular_dv("12345678")  # Devuelve "5"
        calcular_dv("87654321")  # Devuelve "K"
        calcular_dv("11111111")  # Devuelve "1"
        
    Raises:
        ValueError: Si el RUT contiene caracteres no numéricos.
    """
    
    if not rut_sin_dv.isdigit():
        raise ValueError(f'RUT inválido: {rut_sin_dv}. Debe contener solo números.')
    
    # Serie de multiplicadores: 2,3,4,5,6,7 repetidamente
    multiplicadores = [2, 3, 4, 5, 6, 7]
    
    # Invertir el RUT para procesar de derecha a izquierda
    # ¿Por qué invertir el RUT?   ==> El algoritmo multiplica de derecha a izquierda
    # rut_invertido = "87654321" (de "12345678"); Así el primer dígito (8) se multiplica por 2
    rut_invertido = rut_sin_dv[::-1] # invertir string con slicing  "987654321" (invertido)
    
    # Calcula la suma de los productos
    suma = 0
    for i, digito in enumerate(rut_invertido):
        # Usar módulo para ciclar los multiplicadores
        multiplicador = multiplicadores[i % 6]  # operador módulo para ciclar Resultado siempre entre 0-5
        # i=0 -> 0, i=1 -> 1, i=2 -> 2, i=3 -> 3, i=4 -> 4, i=5 -> 5, i=6 -> 0, i=7 -> 1, ...
        suma += int(digito) * multiplicador
        
    # Calcular el dígito verificador
    resto = suma % 11
    dv = 11 - resto

    # Casos especiales
    if dv == 11:
        return '0'
    elif dv == 10:
        return 'K'
    else:
        return str(dv)
    
def validar_rut(rut: str) -> bool:
    """
    Valida un RUT chileno completo (con DV).
    
    Args:
        rut : RUT con formato (ej. '12.345.678-9' o '12345678-9')
        
    Returns:
        bool: True si el RUT es válido, False en caso contrario.
        
    Ejemplo:
        validar_rut("12.345.678-5")  # Devuelve True
        validar_rut("12345678-K")    # Devuelve False
    """
    
    try:
        # Limpiar el RUT
        rut_limpio = limpiar_rut(rut)
        
        # Debe tener al menos 2 caracteres (1 digito + DV)
        if len(rut_limpio) < 2:
            return False
        
        # Separar cuerpo y DV String Slicing (Rebanado)
        # rut_limpio = "123456789"
        rut_sin_dv = rut_limpio[:-1]  # "12345678" (todo menos el último)
        dv_ingresado = rut_limpio[-1]   # "12345678" (todo menos el último)
        
        # El cuerpo del RUT debe ser numérico
        if not rut_sin_dv.isdigit():
            return False
        
        # Calcular DV esperado
        dv_calculado = calcular_dv(rut_sin_dv)
        
        # Comparar
        return dv_ingresado == dv_calculado
    except Exception:
        return False
    
def formatear_rut(rut: str) -> str:
    """
    Formatea un RUT al formato estándar chileno: 12.345.678-9
    
    Args:
        rut: RUT en cualquier formato
        
    Returns:
        str: RUT formateado
        
    Example:
        >>> formatear_rut("123456789")
        '12.345.678-9'
    """
    
    # Limpiar el RUT
    rut_limpio = limpiar_rut(rut)
    
    # Separar cuerpo y DV
    rut_sin_dv = rut_limpio[:-1]
    dv = rut_limpio[-1]
    
    # Agregar puntos cada 3 dígitos desde la derecha
    rut_formateado = ''
    for i, digito in enumerate(reversed(rut_sin_dv)):
        if i != 0 and i % 3 == 0:
            rut_formateado = '.' + rut_formateado
        rut_formateado = digito + rut_formateado
        
    return f"{rut_formateado}-{dv}"


def rut_valido(rut: str, lista_clientes: List[Any]) -> bool:
    """
    Verifica que un RUT sea válido y no esté duplicado en la lista de clientes.
    
    Args:
        rut: RUT a validar.
        lista_clientes: Lista de clientes donde verificar duplicados.
    
    Returns:
        bool: True si el RUT es válido y no está duplicado, False en caso contrario.
    
    """
    
    # Validar formato y dígito verificador
    if not validar_rut(rut):
        print("RUT inválido, verifique el digito verificador.")
        return False                    
    
    # Limpiar RUT para comparación
    rut_limpio = limpiar_rut(rut)
    
    # Verificar duplicados en la lista de clientes
    for cliente in lista_clientes:
        if limpiar_rut(cliente.rut) == rut_limpio:
            print("El RUT ya registrado en el sistema.")
            return False
    
    return True

# ============ FUNCIONES DE TESTING ============

def generar_rut_valido(numero: int) -> str:
    """
    Genera un RUT válido a partir de un número.
    Útil para testing y datos de prueba.
    
    Args:
        numero: Número base para el RUT (sin DV)
        
    Returns:
        str: RUT completo con DV válido
        
    Example:
        >>> generar_rut_valido(12345678)
        '12345678-5'
    """
    
    rut_str = str(numero)
    dv = calcular_dv(rut_str)
    return f"{rut_str}-{dv}"

# Este código solo se ejecuta si ejecutas helpers.py directamente
# python3 helpers.py -> Se ejecuta el bloque
# import helpers -> No se ejecuta el bloque
if __name__ == "__main__":
    # Test básicos
    print("=== Test de Validación de RUT ===\n")
    
    # RUTs de prueba válidos
    ruts_validos = [
        "11.111.111-1",
        "12.345.678-5",
        "7.654.321-K",
        "1.111.111-K"
    ]

    print("RUTs Válidos:")
    for rut in ruts_validos:
        resultado = validar_rut(rut)
        print(f"    {rut:20} -> {resultado}")
        
    # RUTs de prueba inválidos
    ruts_invalidos = [
        "11.111.111-2",    # DV inválido
        "12.345.678-9",    # DV inválido
        "12345678",        # Sin DV
        "12.345.678-XX",   # DV inválido
        "12.345.678-@",    # DV inválido
        "ABC.DEF.GHI-J",    # Caracteres no numéricos
        "123"                 # Muy corto
    ]
    
    for rut in ruts_invalidos:
        resultado = validar_rut(rut)
        print(f"    {rut:20} -> {resultado}")
        
    # Test de formateo
    print("\n=== Test de Formateo de RUT ===\n")
    print(f"  {'123456785':20} -> {formatear_rut('123456785')}")
    print(f"  {'12345678-5':20} -> {formatear_rut('12345678-5')}")
    
    print("\n=== Generación de RUTs ===\n")
    for i in range(11111111, 11111115):
        print(f"  {i} -> {generar_rut_valido(i)}")