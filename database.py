# _*_ coding: utf-8 _*_

"""
Módulo de acceso a datos y entidades del dominio.

Implementa el patrón Repository para separar la lógica de negocio
del acceso a datos, facilitando testing y mantenimiento.
"""
import csv
import logging
from pathlib import Path
from typing import List, Optional, Dict
from dataclasses import dataclass, asdict
from datetime import datetime

import config
from helpers import limpiar_rut, formatear_rut, validar_rut

# Configurar logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s- %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============ CAPA DE DOMINIO ============ Domainn Layer ============

@dataclass
class Cliente:
    """
    Entidad Cliente del dominio.
    
    Representa un cliente en el sistema con sus datos básicos.
    Usa dataclass para reducir boilerplate y obtener métodos automáticos.
    
    Attributes:
        rut: RUT chileno del cliente (con o sin formato)
        nombre: Nombre del cliente
        apellido: Apellido del cliente
        fecha_registro: Fecha de registro en el sistema
        
    Example:
        >>> cliente = Cliente("12345678-5", "Juan", "Pérez")
        >>> print(cliente)
        Cliente(rut='12345678-5', nombre='Juan', apellido='Pérez')
    """
    rut: str
    nombre: str
    apellido: str
    fecha_registro: Optional[str] = None
    
    def __post_init__(self):
        """
        Se ejecuta automáticamente después de __init__.
        Aquí normalizamos y validamos los datos.
        """
        
        # Limpiar y formatear RUT
        self.rut = limpiar_rut(self.rut)
        
        # Capitalizar nombre y apellido
        self.nombre = self.nombre.strip().capitalize()
        self.apellido = self.apellido.strip().capitalize()
        
        # asiognar fecha de registro si no está definida
        if self.fecha_registro is None:
            self.fecha_registro = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
    def __str__(self) -> str:
        """Representación legible para humanos."""
        return f"({formatear_rut(self.rut)}) {self.nombre} {self.apellido}"
    
    def to_dict(self) -> Dict[str, str]:
        """
        Convertir la entidad a un diccionario.
        Útil para serialización JSON o manipulación genérica de datos mediante Dataframe.
        """
        return asdict(self)
    
    @property
    def nombre_completo(self) -> str:
        """Propiedad computada: nombre completo."""
        return f"{self.nombre} {self.apellido}"
    
    @property
    def rut_formateado(self) -> str:
        """Propiedad computada: RUT con formato estándar."""
        return formatear_rut(self.rut)
    
    def validar(self) -> tuple[bool, str]:
        """
        Valida que el cliente tenga datos correctos.
        
        Returns:
            tuple[bool, str]: (es_valido, mensaje_error)
            
        Example:
            >>> cliente = Cliente("12345678-5", "J", "P")
            >>> valido, error = cliente.validar()
            >>> print(valido, error)
            False "Nombre debe tener al menos 2 caracteres"
        """
        
        # Validar RUT
        if not validar_rut(self.rut):
            return False, "RUT inválido o digito verificador incorrecto"
        
        # Validar nombre
        if not (config.NOMBRE_MIN_LENGTH <= len(self.nombre) <= config.NOMBRE_MAX_LENGTH):
            return False, f"Nombre debe tener entre {config.NOMBRE_MIN_LENGTH} y {config.NOMBRE_MAX_LENGTH} caracteres"
        
        if not self.nombre.isalpha():
            return False, "Nombre solo debe contener letras"
        
        # Validar apellido
        if not (config.NOMBRE_MIN_LENGTH <= len(self.apellido) <= config.NOMBRE_MAX_LENGTH):
            return False, f"Apellido debe tener entre {config.NOMBRE_MIN_LENGTH} y {config.NOMBRE_MAX_LENGTH} caracteres"
        
        if not self.apellido.isalpha():
            return False, "Apellido solo debe contener letras"
        
        return True, ""
    
# ============ EXCEPCIONES PERSONALIZADAS ========================

class ClienteError(Exception):
    """Excepción base para errores relacionados con Clientes."""
    pass

class ClienteNoEncontradoError(ClienteError):
    """Excepción lanzada cuando un cliente no es encontrado en el repositorio."""
    pass

class ClienteDuplicadoError(ClienteError):
    """Excepción lanzada cuando se intenta crear un cliente con un RUT ya existente."""
    pass

class RepositorioError(Exception):
    """Excepción base para errores relacionados con el repositorio de datos."""
    pass

# ============ CAPA DE INFRAESTRUCTURA (Repository Pattern)========================

class ClienteRepository:
    """
    Repositorio de clientes implementando el patrón Repository.
    
    Responsabilidades:
    - Cargar/guardar datos desde/hacia CSV
    - Operaciones CRUD (Create, Read, Update, Delete)
    - Validaciones de negocio
    - Manejo de errores
    
    El patrón Repository abstrae el acceso a datos, permitiendo:
    - Cambiar la fuente de datos (CSV → SQL) sin cambiar la lógica
    - Testing fácil con repositorios mock
    - Centralizar validaciones
    """

    def __init__(self, ruta_archivo: Path):
        """
        Inicializa el repositorio con la ruta del archivo CSV.
        
        Args:
            ruta_archivo (Path): Ruta al archivo CSV que almacena los datos de clientes.
        
        """
        
        self.ruta_archivo = ruta_archivo
        self.clientes: List[Cliente] = []
        self._cargar_desde_archivo()
        
    def _cargar_desde_archivo(self) -> None:
        """
        Carga los datos de clientes desde el archivo CSV.
        Crea el archiovo si no existe.
        """
        try:
            # Si el archivo no existe, se crea uno vacío
            if not self.ruta_archivo.exists():
                logger.warning(f"Archivo {self.ruta_archivo} no existe. Creando uno nuevo.")
                self.ruta_archivo.parent.mkdir(parents=True, exist_ok=True)
                self.ruta_archivo.touch()
                self.clientes = []
                return
            
            # Leer datos del archivo CSV                    
            with open(self.ruta_archivo, 'r', encoding=config.CSV_ENCODING, newline='') as archivo:
                reader = csv.reader(archivo, delimiter=config.CSV_DELIMITER)
                self.clientes = []
                for linea_num, fila in enumerate(reader, start=1):
                    try:
                        # Saltar líneas vacías
                        if not fila or all(campo.strip() == '' for campo in fila):
                            continue
                        
                        # Extraer campos con valores por defecto
                        rut = fila[0] if len(fila) > 0 else ''
                        nombre = fila[1] if len(fila) > 1 else ''
                        apellido = fila[2] if len(fila) > 2 else ''
                        fecha = fila[3] if len(fila) > 3 else None
                        
                        # Crear instancia de Cliente
                        cliente = Cliente(rut, nombre, apellido, fecha)
                        
                        # Validar cliente
                        valido, error = cliente.validar()
                        if not valido:
                            logger.warning(f'Cliente inválido en línea {linea_num}: {error}.')
                            continue
                        self.clientes.append(cliente)
                    except Exception as e:
                        logger.error(f"Error al procesar línea {linea_num}: {e}")
                        continue
                    
            logger.info(f"Cargados {len(self._clientes)} desde el archivo {self.ruta_archivo}.")
        except PermissionError:
            raise RepositorioError(f"No se tienen permisos para leer el archivo {self.ruta_archivo}.")
        except Exception as e:
            raise RepositorioError(f"Error inesperado al cargar datos desde {self.ruta_archivo}: {e}")
        
    def _guardar_en_archivo(self) -> None:
        """
        Guarda los datos de clientes en el archivo CSV.
        """
        try:
            with open(self.ruta_archivo, 'w', encoding=config.CSV_ENCODING, newline='') as archivo:
                writer = csv.writer(archivo, delimiter=config.CSV_DELIMITER)
                
                for cliente in self._clientes:
                    writer.writerow([
                        cliente.rut,
                        cliente.nombre,
                        cliente.apellido,
                        cliente.fecha_registro
                    ])
            logger.info(f"Guardados {len(self.clientes)} clientes en el archivo {self.ruta_archivo}.")
        except PermissionError:
            raise RepositorioError(f"No se tienen permisos para escribir en el archivo {self.ruta_archivo}.")
        except Exception as e:
            raise RepositorioError(f"Error inesperado al guardar datos en {self.ruta_archivo}: {e}")
        
    def listar_todos(self) -> List[Cliente]:
        """
        Retorna la lista de todos los clientes.
        
        Returns:
            List[Cliente]: Lista de clientes(copía para evitar modificaciones externas).
        """
        
        return self._clientes.copy()
    
    def buscar_por_rut(self, rut: str) -> Optional[Cliente]:
        """
        Busca un cliente por su RUT.
        
        Args:
            rut (str): RUT del cliente a buscar.
        
        Returns:
            Optional[Cliente]: Cliente encontrado o None si no existe.
        """
        
        rut_limpio = limpiar_rut(rut)
        
        for cliente in self._clientes:
            if limpiar_rut(cliente.rut) == rut_limpio:
                return cliente
            
        return None
    
    def existe_rut(self, rut: str) -> bool:
        """
        Verifica si un cliente con el RUT dado ya existe.
        
        Args:
            rut (str): RUT a verificar.
        
        Returns:
            bool: True si el RUT existe, False en caso contrario.
        """
        
        return self.buscar_por_rut(rut) is not None
                    
    
    def crear(self, rut: str, nombre: str, apellido: str) -> Cliente:
        """
        Crea un nuevo cliente y lo guarda en el repositorio.
        
        Args:
            rut (str): RUT del nuevo cliente.
            nombre (str): Nombre del nuevo cliente.
            apellido (str): Apellido del nuevo cliente.
        
        Returns:
            Cliente: El cliente creado.
            
        Raises:
            ClienteDuplicadoError: Si el RUT ya existe.
            ClienteError: Si los datos del cliente son inválidos.
        """
        
        # Verificar si ya existe
        if self.existe_rut(rut):
            raise ClienteDuplicadoError(f"Ya existe un cliente con RUT {formatear_rut(rut)}.")
        
        # Crear instancia de Cliente
        cliente = Cliente(rut, nombre, apellido)
        
        # Validar cliente
        valido, error = cliente.validar()
        if not valido:
            raise ClienteError(f"Datos inválidos para el cliente: {error}")
        
        # Agregar al repositorio y guardar
        self._clientes.append(cliente)
        self._guardar_en_archivo()
        
        logger.info(f"Cliente creado: {cliente}")
        return cliente
    
    def actualizar(self, rut: str, nombre: str, apellido: str) -> Cliente:
        """
        Actualiza los datos de un cliente existente.
        
        Args:
            rut (str): RUT del cliente a actualizar.
            nombre (Optional[str]): Nuevo nombre (si se desea cambiar).
            apellido (Optional[str]): Nuevo apellido (si se desea cambiar).
        
        Returns:
            Cliente: El cliente actualizado.
        Raises:
            ClienteNoEncontradoError: Si el cliente no existe.
        """
        
        cliente = self.buscar_por_rut(rut)
        
        if cliente is None:
            raise ClienteNoEncontradoError(f"No se encontró un cliente con RUT {formatear_rut(rut)}.")
        
        # Actualizar campos si se proporcionan nuevos valores
        cliente.nombre = nombre.strip().capitalize()
        cliente.apellido = apellido.strip().capitalize()
        
        # Validar cliente actualizado
        valido, error = cliente.validar()
        if not valido:
            raise ClienteError(f"Datos inválidos para el cliente: {error}")
        
        # Guardar cambios
        self._guardar_en_archivo()
        
        logger.info(f"Cliente actualizado: {cliente}")
        return cliente
    
    
    def eliminar(self, rut: str) -> Cliente:
        """
        Elimina un cliente del repositorio.
        
        Args:
            rut (str): RUT del cliente a eliminar.
        
        Returns:
            Cliente: El cliente eliminado.
        Raises:
            ClienteNoEncontradoError: Si el cliente no existe.
        """
        
        rut_limpio = limpiar_rut(rut)
        
        for i, cliente in enumerate(self._clientes):
            if limpiar_rut(cliente.rut) == rut_limpio:
                cliente_eliminado = self._clientes.pop(i)
                self._guardar_en_archivo()
                logger.info(f"Cliente eliminado: {cliente_eliminado}")
                return cliente_eliminado
            
        raise ClienteNoEncontradoError(f"No se encontró un cliente con RUT {formatear_rut(rut)}.")
    
    def contar(self) -> int:
        """
        Retorna la cantidad total de clientes en el repositorio.
        
        Returns:
            int: Número de clientes.
        """
        return len(self._clientes)
    
    def buscar_por_nombre(self, termino: str) -> List[Cliente]:
        """
        Busca clientes por nombre (case insensitive) (búsqueda parcial).
        
        Args:
            termino: Texto a buscar.
        
        Returns:
            List[Cliente]: Lista de clientes que coinciden.
        """
        
        termino_lower = termino.lower()
        resultados = []
        for cliente in self._clientes:
            if (termino_lower in cliente.nombre.lower() or
                termino_lower in cliente.apellido.lower()):
                resultados.append(cliente)
                
            return resultados
                
                
# ============ INSTANCIA GLOBAL (Singleton Pattern) ========================

# Insdtancia única del repositorio para toda la aplicación
_repositorio_instance: Optional[ClienteRepository] = None

def obtener_repositorio() -> ClienteRepository:
    """
    Obtiene la instancia única del repositorio (Singleton Pattern).
    
    Esto asegura que toda la aplicación use la misma instancia, evitando
    problemas de sincronización y consistencia de datos.
    
    Returns:
        ClienteRepository: Instancia del repositorio.
    """
    global _repositorio_instance
    
    if _repositorio_instance is None:
        _repositorio_instance = ClienteRepository(config.DATABASE_PATH)
    
    return _repositorio_instance

# Para compatibilidad con código legacy
class Clientes:
    """
    Clase legacy para compatibilidad con código antiguo.
    Delega todo al repositorio moderno.
    
    Proporciona acceso estático al repositorio de clientes.
    
    DEPRECATED: Usar obtener_repositorio() en código nuevo.
    """
    
    @staticmethod
    def buscar(rut: str) -> Optional[Cliente]:
        return obtener_repositorio().buscar_por_rut(rut)
    
    @staticmethod
    def crear(rut: str, nombre: str, apellido: str) -> Cliente:
        return obtener_repositorio().crear(rut, nombre, apellido)
    
    @staticmethod
    def modificar(rut: str, nombre: str, apellido: str) -> Cliente:
        return obtener_repositorio().actualizar(rut, nombre, apellido)
    
    @staticmethod
    def borrar(rut: str) -> Cliente:
        return obtener_repositorio().eliminar(rut)
    
    @staticmethod
    @property
    def lista() -> List[Cliente]:
        return obtener_repositorio().listar_todos()


if __name__ == "__main__":
    # Tests básicos
    print("=== Tests del Repositorio ===\n")
    
    # Crear repositorio de prueba
    from helpers import generar_rut_valido
    
    repo = obtener_repositorio()
    
    print(f"Total de clientes: {repo.contar()}")
    print(f"\nListado completo:")
    for cliente in repo.listar_todos()[:5]:  # Mostrar solo 5
        print(f"  {cliente}")

