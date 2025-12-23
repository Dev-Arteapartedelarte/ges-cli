# _*_ coding: utf-8 _*_

"""
Módulo de interfaz CLI (Command Line Interface).

Implementa un menú interactivo para gestionar clientes usando
el patrón Command para separar comandos de su ejecución.
"""
import sys
import logging
from abc import ABC, abstractmethod
from typing import Dict, Callable, Optional

import config
import helpers
from database import(
    obtener_repositorio,
    ClienteRepository,
    ClienteNoEncontradoError,
    ClienteDuplicadoError,
    ClienteError,
    RepositorioError
)

logger = logging.getLogger(__name__)


#================== UTILIDADES DE PRESENTACIÓN ==================#

class Colores:
    """Códigos ANSI para manejar colores en la terminal."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    
    # Colores de texto
    ROJO = '\033[91m'
    VERDE = '\033[92m'
    AMARILLO = '\033[93m'
    AZUL = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    BLANCO = '\033[97m'
    
    # Colores de fondo
    BG_ROJO = '\033[101m'
    BG_VERDE = '\033[102m'
    BG_AZUL = '\033[104m'
    
def imprimir_titulo(texto: str) -> None:
    """Imprime un título centrado con formato."""
    ancho = 50
    print(f'\n{Colores.CYAN}{Colores.BOLD}{'=' * ancho}')
    print(f'{texto.center(ancho)}')
    print(f'{"=" * ancho}{Colores.RESET}\n')
    

def imprimir_exito(mensaje: str) -> None:
    """Imprime un mensaje de éxito en verde."""
    print(f'{Colores.VERDE}{mensaje}{Colores.RESET}')


def imprimir_error(mensaje: str) -> None:
    """Imprime un mensaje de error en rojo."""
    print(f'{Colores.ROJO}{mensaje}{Colores.RESET}')
    

def imprimir_advertencia(mensaje: str) -> None:
    """Imprime un mensaje de advertencia en amarillo."""
    print(f'{Colores.AMARILLO}{mensaje}{Colores.RESET}')
    
    
def imprimir_info(mensaje: str) -> None:
    """Imprime un mensaje informativo general en azul."""
    print(f'{Colores.AZUL}{mensaje}{Colores.RESET}')    
    

def imprimir_separador() -> None:
    """Imprime una línea separadora."""
    print(f'{Colores.CYAN}{"-" * 50}{Colores.RESET}')    


def pausar() -> None:
    """Pausa la ejecución hasta que el usuario presione ENTER."""
    input(f'\n{Colores.MAGENTA}Presiona ENTER para continuar...{Colores.RESET}')
    
    
def solicitar_confirmacion(mensaje: str) -> bool:
    """
    Solicita una confirmación al usuario (S/N).
    
    Args:
        mensaje: Mensaje a mostrar al usuario.
        
    Returns:
        bool: True si el usuario confirma (S), False si no (N).
    
    """
    
    while True:
        respuesta = input(f"{mensaje} (s/n): ").strip().lower()
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            return True
        elif respuesta in ['n', 'no']:
            return False
        else:
            imprimir_advertencia("Por favor responde 's' o 'n'")


# ================== COMMAND PATTERN ==================#

class Comando(ABC):
    """
    Clase base abstracta para comandos del menú.
    
    Implementa el patrón Command que encapsula una acción
    junto con sus parámetros, permitiendo:
    
    - Desacoplar el invocador del ejecutor
    - Facilitar el testing
    - Implementar undo/redo (futuro)
    - Logging automático
    
    **¿Qué es el Command Pattern?**

    Encapsula una **acción** (comando) como un objeto.
    """

    def __init__(self, repositorio: ClienteRepository):
        self.repositorio = repositorio
        
        
    @abstractmethod
    def ejecutar(self) -> None:
        """Método abstracto que cada comando debe implementar."""
        pass
    
    def ejecutar_con_manejo_errores(self) -> None:
        """Ejecuta el comando con manejo de errores centralizado."""
        try:
            self.ejecutar()            
        except ClienteNoEncontradoError as e:
            imprimir_error(f"Cliente no encontrado: {e}")
            logger.warning(f"Cliente no encontrado: {e}")
        except ClienteDuplicadoError as e:
            imprimir_error(f"RUT duplicado: {e}")
            logger.warning(f"Intento de crear un RUT duplicado: {e}")
        except ClienteError as e:
            imprimir_error(f"Error de validación: {e}")
            logger.error(f"Error de cliente: {e}")
        except RepositorioError as e:
            imprimir_error(f"Error de base de datos: {e}")
            logger.critical(f"Error del repositorio: {e}")
        except KeyboardInterrupt:
            imprimir_advertencia("\nOperación cancelada por el usuario.")
            logger.info("Operación cancelada por el usuario.")
        except Exception as e:
            imprimir_error(f"Error inesperado: {e}")
            logger.exception(f"Error inesperado: {e}")
    
class ListarClientesComando(Comando):
    """Comando para listar todos los clientes."""
    
    def ejecutar(self) -> None:
        imprimir_titulo('LISTADO DE CLIENTES')
        
        clientes = self.repositorio.listar_todos()
        
        if not clientes:
            imprimir_info('No hay clientes registrados en el sistema')
            return
        
        imprimir_info('Total de Clientes: {len(clientes)}')
        imprimir_separador()
        
        # Mostrar con formato de Tabla
        print(f'{Colores.BOLD}{"RUT":<18} {"NOMBRE":<20} {"APELLIDO":<20}{Colores.RESET}')
        imprimir_separador()
        
        for cliente in clientes:
            print(f'{cliente.rut_formateado:<18} {cliente.nombre:<20} {cliente.apellido:<20}')
            
        imprimir_separador()
        logger.info(f'Listados {len(clientes)} clientes')
        
        
class BuscarClienteComando(Comando):
    """
    Comando para buscar un cliente por RUT.
    """
    
    def ejecutar(self) -> None:
        imprimir_titulo('BUSCAR CLIENTE')
        
        rut = helpers.leer_texto(3, 20, 'Ingrese el RUT (ej: 12.345.678-9):').upper()
        
        # Validar formato primero
        if not helpers.validar_rut(rut):
            imprimir_error('RUT inválido. Verifique el formato y digito verificador')
            return
        
        cliente = self.repositorio.buscar_por_rut(rut)
        
        if cliente:
            imprimir_exito('Cliente encontrado:')
            imprimir_separador()
            print(f"{Colores.BOLD}RUT:{Colores.RESET}      {cliente.rut_formateado}")
            print(f"{Colores.BOLD}Nombre:{Colores.RESET}   {cliente.nombre_completo}")
            print(f"{Colores.BOLD}Registro:{Colores.RESET} {cliente.fecha_registro}")
            imprimir_separador()
            logger.info(f"Cliente encontrado: {cliente.rut}")
        else:
            imprimir_advertencia("No se encontró ningún cliente con ese RUT.")
            logger.info(f"Búsqueda sin resultados: {rut}")


class CrearClienteComando(Comando):
    """
    Comando para crear un nuevo cliente
    """
    
    def ejecutar(self) -> None:
        imprimir_titulo("➕ CREAR NUEVO CLIENTE")
        
        # Solicitar RUT con validación
        while True:
            rut = helpers.leer_texto(
                3, 20, 
                "RUT (ej: 12.345.678-9):"
            ).upper()
            
            if helpers.rut_valido(rut, self.repositorio.listar_todos()):
                break
            # rut_valido() ya imprime el mensaje de error
        
        # Solicitar nombre
        nombre = helpers.leer_texto(
            config.NOMBRE_MIN_LENGTH,
            config.NOMBRE_MAX_LENGTH,
            f"Nombre ({config.NOMBRE_MIN_LENGTH}-{config.NOMBRE_MAX_LENGTH} caracteres):"
        )
        
        # Validar que sea solo letras
        while not nombre.replace(" ", "").isalpha():
            imprimir_error("El nombre debe contener solo letras.")
            nombre = helpers.leer_texto(
                config.NOMBRE_MIN_LENGTH,
                config.NOMBRE_MAX_LENGTH,
                f"Nombre ({config.NOMBRE_MIN_LENGTH}-{config.NOMBRE_MAX_LENGTH} caracteres):"
            )
        
        # Solicitar apellido
        apellido = helpers.leer_texto(
            config.NOMBRE_MIN_LENGTH,
            config.NOMBRE_MAX_LENGTH,
            f"Apellido ({config.NOMBRE_MIN_LENGTH}-{config.NOMBRE_MAX_LENGTH} caracteres):"
        )
        
        # Validar que sea solo letras
        while not apellido.replace(" ", "").isalpha():
            imprimir_error("El apellido debe contener solo letras.")
            apellido = helpers.leer_texto(
                config.NOMBRE_MIN_LENGTH,
                config.NOMBRE_MAX_LENGTH,
                f"Apellido ({config.NOMBRE_MIN_LENGTH}-{config.NOMBRE_MAX_LENGTH} caracteres):"
            )
        
        # Confirmar creación
        imprimir_separador()
        print(f"{Colores.BOLD}Confirme los datos:{Colores.RESET}")
        print(f"RUT:      {helpers.formatear_rut(rut)}")
        print(f"Nombre:   {nombre.capitalize()}")
        print(f"Apellido: {apellido.capitalize()}")
        imprimir_separador()
        
        if solicitar_confirmacion("¿Crear este cliente?"):
            cliente = self.repositorio.crear(rut, nombre, apellido)
            imprimir_exito(f"Cliente creado exitosamente: {cliente}")
            logger.info(f"Cliente creado: {cliente.rut}")
        else:
            imprimir_advertencia("Creación cancelada.")


class ModificarClienteComando(Comando):
    """Comando para modificar un cliente existente."""
    
    def ejecutar(self) -> None:
        imprimir_titulo("✏️ MODIFICAR CLIENTE")
        
        rut = helpers.leer_texto(3, 20, "RUT del cliente a modificar:").upper()
        
        # Validar formato
        if not helpers.validar_rut(rut):
            imprimir_error("RUT inválido. Verifique el formato y dígito verificador.")
            return
        
        # Buscar cliente
        cliente = self.repositorio.buscar_por_rut(rut)
        
        if not cliente:
            imprimir_error("No existe un cliente con ese RUT.")
            return
        
        # Mostrar datos actuales
        imprimir_info("Datos actuales:")
        print(f"  RUT:      {cliente.rut_formateado}")
        print(f"  Nombre:   {cliente.nombre}")
        print(f"  Apellido: {cliente.apellido}")
        imprimir_separador()
        
        # Solicitar nuevos datos (permitir dejar vacío para mantener)
        print(f"{Colores.AMARILLO}Ingrese los nuevos datos (Enter para mantener):{Colores.RESET}")
        
        nuevo_nombre = input(f"Nuevo nombre [{cliente.nombre}]: ").strip()
        if not nuevo_nombre:
            nuevo_nombre = cliente.nombre
        else:
            # Validar
            while (len(nuevo_nombre) < config.NOMBRE_MIN_LENGTH or 
                   len(nuevo_nombre) > config.NOMBRE_MAX_LENGTH or
                   not nuevo_nombre.replace(" ", "").isalpha()):
                imprimir_error("Nombre inválido.")
                nuevo_nombre = input(f"Nuevo nombre [{cliente.nombre}]: ").strip()
                if not nuevo_nombre:
                    nuevo_nombre = cliente.nombre
                    break
        
        nuevo_apellido = input(f"Nuevo apellido [{cliente.apellido}]: ").strip()
        if not nuevo_apellido:
            nuevo_apellido = cliente.apellido
        else:
            # Validar
            while (len(nuevo_apellido) < config.NOMBRE_MIN_LENGTH or 
                   len(nuevo_apellido) > config.NOMBRE_MAX_LENGTH or
                   not nuevo_apellido.replace(" ", "").isalpha()):
                imprimir_error("Apellido inválido.")
                nuevo_apellido = input(f"Nuevo apellido [{cliente.apellido}]: ").strip()
                if not nuevo_apellido:
                    nuevo_apellido = cliente.apellido
                    break
        
        # Confirmar cambios
        if nuevo_nombre != cliente.nombre or nuevo_apellido != cliente.apellido:
            imprimir_separador()
            print(f"{Colores.BOLD}Nuevos datos:{Colores.RESET}")
            print(f"  Nombre:   {nuevo_nombre.capitalize()}")
            print(f"  Apellido: {nuevo_apellido.capitalize()}")
            imprimir_separador()
            
            if solicitar_confirmacion("¿Guardar cambios?"):
                self.repositorio.actualizar(rut, nuevo_nombre, nuevo_apellido)
                imprimir_exito("Cliente modificado exitosamente.")
                logger.info(f"Cliente modificado: {rut}")
            else:
                imprimir_advertencia("Modificación cancelada.")
        else:
            imprimir_info("No se realizaron cambios.")


class EliminarClienteComando(Comando):
    """Comando para eliminar un cliente."""
    
    def ejecutar(self) -> None:
        imprimir_titulo("🗑️ ELIMINAR CLIENTE")
        
        rut = helpers.leer_texto(3, 20, "RUT del cliente a eliminar:").upper()
        
        # Validar formato
        if not helpers.validar_rut(rut):
            imprimir_error("RUT inválido. Verifique el formato y dígito verificador.")
            return
        
        # Buscar cliente
        cliente = self.repositorio.buscar_por_rut(rut)
        
        if not cliente:
            imprimir_error("No existe un cliente con ese RUT.")
            return
        
        # Mostrar datos y confirmar
        imprimir_advertencia("Está a punto de eliminar:")
        imprimir_separador()
        print(f"  RUT:    {cliente.rut_formateado}")
        print(f"  Nombre: {cliente.nombre_completo}")
        imprimir_separador()
        
        if solicitar_confirmacion(f"{Colores.ROJO}¿ELIMINAR este cliente?{Colores.RESET}"):
            self.repositorio.eliminar(rut)
            imprimir_exito("Cliente eliminado exitosamente.")
            logger.info(f"Cliente eliminado: {rut}")
        else:
            imprimir_advertencia("Eliminación cancelada.")


class SalirComando(Comando):
    """Comando para salir de la aplicación."""
    
    def ejecutar(self) -> None:
        imprimir_titulo("SALIENDO DEL SISTEMA")
        imprimir_info("Gracias por usar el Gestor de Clientes.")
        logger.info("Aplicación cerrada por el usuario")
        sys.exit(0)


# ============= GESTOR DEL MENÚ =============

class MenuGestor:
    """
    Gestor principal del menú CLI.
    
    Coordina los comandos y maneja el flujo del programa.
    """
    
    def __init__(self):
        self.repositorio = obtener_repositorio()
        self.comandos: Dict[str, Comando] = {
            '1': ListarClientesComando(self.repositorio),
            '2': BuscarClienteComando(self.repositorio),
            '3': CrearClienteComando(self.repositorio),
            '4': ModificarClienteComando(self.repositorio),
            '5': EliminarClienteComando(self.repositorio),
            '6': SalirComando(self.repositorio),
        }
        logger.info("MenuGestor inicializado")
    
    def mostrar_menu(self) -> None:
        """Muestra el menú principal."""
        helpers.limpiar_pantalla()
        
        print(f"{Colores.BOLD}{Colores.CYAN}")
        print("╔════════════════════════════════════════════════╗")
        print("║                                                ║")
        print("║        GESTOR DE CLIENTES - CHILE              ║")
        print("║                                                ║")
        print("╚════════════════════════════════════════════════╝")
        print(f"{Colores.RESET}")
        
        print(f"\n{Colores.BOLD}MENÚ PRINCIPAL:{Colores.RESET}\n")
        print(f"  {Colores.VERDE}[1]{Colores.RESET} Listar clientes")
        print(f"  {Colores.AZUL}[2]{Colores.RESET}  Buscar cliente")
        print(f"  {Colores.VERDE}[3]{Colores.RESET}  Crear cliente")
        print(f"  {Colores.AMARILLO}[4]{Colores.RESET}   Modificar cliente")
        print(f"  {Colores.ROJO}[5]{Colores.RESET}   Eliminar cliente")
        print(f"  {Colores.MAGENTA}[6]{Colores.RESET}  Salir")
        
        print(f"\n{Colores.CYAN}{'─' * 50}{Colores.RESET}")
        
        # Mostrar estadísticas
        total = self.repositorio.contar()
        print(f"{Colores.CYAN}ℹ  Total de clientes registrados: {total}{Colores.RESET}")
        print(f"{Colores.CYAN}{'─' * 50}{Colores.RESET}\n")
    
    def obtener_opcion(self) -> str:
        """
        Solicita y valida la opción del usuario.
        
        Returns:
            str: Opción válida seleccionada
        """
        while True:
            opcion = input(f"{Colores.BOLD}Seleccione una opción: {Colores.RESET}").strip()
            
            if opcion in self.comandos:
                return opcion
            else:
                imprimir_error("Opción inválida. Por favor seleccione 1-6.")
    
    def ejecutar_comando(self, opcion: str) -> None:
        """
        Ejecuta el comando correspondiente a la opción.
        
        Args:
            opcion: Opción seleccionada por el usuario
        """
        comando = self.comandos.get(opcion)
        if comando:
            comando.ejecutar_con_manejo_errores()
    
    def iniciar(self) -> None:
        """
        Inicia el loop principal del menú.
        """
        logger.info("Aplicación iniciada")
        imprimir_titulo(f"Bienvenido a {config.APP_NAME} v{config.APP_VERSION}")
        pausar()
        
        while True:
            try:
                self.mostrar_menu()
                opcion = self.obtener_opcion()
                helpers.limpiar_pantalla()
                self.ejecutar_comando(opcion)
                pausar()
                
            except KeyboardInterrupt:
                print("\n")
                imprimir_advertencia("Interrupción detectada.")
                if solicitar_confirmacion("¿Desea salir?"):
                    self.comandos['6'].ejecutar()
                else:
                    continue
            except Exception as e:
                imprimir_error(f"Error inesperado: {e}")
                logger.exception(f"Error inesperado en loop principal: {e}")
                pausar()


# ============= FUNCIÓN PÚBLICA =============

def iniciar() -> None:
    """
    Función principal para iniciar el menú CLI.
    
    Esta es la función que se llama desde run.py
    """
    try:
        gestor = MenuGestor()
        gestor.iniciar()
    except Exception as e:
        imprimir_error(f"Error fatal al iniciar la aplicación: {e}")
        logger.critical(f"Error fatal: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    # Ejecutar si se llama directamente
    iniciar()
    
    
"""
def iniciar():
    while True:
        helpers.limpiar_pantalla()

        print("========================")
        print("  Bienvenido al Gestor  ")
        print("========================")
        print("[1] Listar los clientes ")
        print("[2] Buscar un cliente   ")
        print("[3] Añadir un cliente   ")
        print("[4] Modificar un cliente")
        print("[5] Borrar un cliente   ")
        print("[6] Cerrar el Gestor    ")
        print("========================")

        opcion = input("> ")
        helpers.limpiar_pantalla()

        if opcion == '1':
            print("Listando los clientes...\n")
            for cliente in db.Clientes.lista:
                print(cliente)

        elif opcion == '2':
            print("Buscando un cliente...\n")
            dni = helpers.leer_texto(3, 3, "DNI (2 int y 1 char)").upper()
            cliente = db.Clientes.buscar(dni)
            print(cliente) if cliente else print("Cliente no encontrado.")

        elif opcion == '3':
            print("Añadiendo un cliente...\n")

            dni = None
            while True:
                dni = helpers.leer_texto(3, 3, "DNI (2 int y 1 char)").upper()
                if helpers.dni_valido(dni, db.Clientes.lista):
                    break

            nombre = helpers.leer_texto(2, 30, "Nombre (de 2 a 30 chars)").capitalize()
            apellido = helpers.leer_texto(2, 30, "Apellido (de 2 a 30 chars)").capitalize()
            db.Clientes.crear(dni, nombre, apellido)
            print("Cliente añadido correctamente.")

        elif opcion == '4':
            print("Modificando un cliente...\n")
            dni = helpers.leer_texto(3, 3, "DNI (2 int y 1 char)").upper()
            cliente = db.Clientes.buscar(dni)
            if cliente:
                nombre = helpers.leer_texto(
                    2, 30, f"Nombre (de 2 a 30 chars) [{cliente.nombre}]").capitalize()
                apellido = helpers.leer_texto(
                    2, 30, f"Apellido (de 2 a 30 chars) [{cliente.apellido}]").capitalize()
                db.Clientes.modificar(cliente.dni, nombre, apellido)
                print("Cliente modificado correctamente.")
            else:
                print("Cliente no encontrado.")

        elif opcion == '5':
            print("Borrando un cliente...\n")
            dni = helpers.leer_texto(3, 3, "DNI (2 int y 1 char)").upper()
            print("Cliente borrado correctamente.") if db.Clientes.borrar(
                dni) else print("Cliente no encontrado.")

        elif opcion == '6':
            print("Saliendo...\n")
            break

        input("\nPresiona ENTER para continuar...")
"""