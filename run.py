# _*_ coding: utf-8 _*_
"""
Punto de entrada principal de la aplicación Gestor de Clientes.

¿Qué es argparse?

Es el módulo estándar de Python para procesar argumentos de línea de comandos.

Comparación:
Método      Código      Problema
Manual      if sys.argv[1] == "-t"              Frágil, sin validación
argparse    parser.add_argument('--cli')        Robusto, con ayuda automática

Este módulo inicia la aplicación en modo CLI o GUI según los argumentos
proporcionados por el usuario.

Uso:
    python run.py           # Inicia en modo GUI (interfaz gráfica)
    python run.py --cli     # Inicia en modo CLI (línea de comandos)
    python run.py --help    # Muestra ayuda
    
"""
import sys
# argparse - Parsing Profesional de Argumentos
import argparse
import logging
from pathlib import Path

# Importar configuracion
import config

# Configurar Logging básico
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# FUNCIONES AUXILIARES
def mostrar_banner() -> None:
    """Muestra el banner de bienvenida de la aplicación."""
    
    banner = f"""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║             GESTOR DE CLIENTES - CHILE                    ║
║                                                           ║
║            Sistema de Gestión de Clientes                 ║
║            Versión {config.APP_VERSION}                   ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
"""
    
    print(banner)


def verificar_dependencias_gui() -> tuple[bool, str]:
    """
    Verifica que las dependencias de GUI estén disponibles.
    
    Returns:
        tuple[bool, str]: (disponible, mensaje_error)
    """
    
    try:
        import tkinter
        return True, ""
    except ImportError as e:
        mensaje = (
            "Error: Tkinter no está disponible en su sistema.\n"
            "Para usar el modo GUI, instale Python con soporte para Tkinter:\n"
            "  - Ubuntu/Debian: sudo apt-get install python3-tk\n"
            "  - macOS: Tkinter viene incluido\n"
            "  - Windows: Reinstale Python desde python.org\n\n"
            "Alternativamente, use el modo CLI:\n"
            "  python run.py --cli"
        )
        return False, mensaje


def iniciar_modo_cli() -> None:
    """
    Inicia la aplicación en modo CLI (Command Line Interface).
    """
    logger.info("Iniciando aplicación en modo CLI")
    
    try:
        # Importar menu solo cuando se necesita
        import menu
        
        mostrar_banner()
        print("Modo: CLI (Línea de Comandos)\n")
        
        menu.iniciar()
        
    except KeyboardInterrupt:
        print("\n\nAplicación cerrada por el usuario")
        logger.info("Aplicación CLI cerrada por KeyboardInterrupt")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Error fatal en modo CLI: {e}", exc_info=True)
        print(f"\nError fatal: {e}")
        sys.exit(1)


def iniciar_modo_gui() -> None:
    """
    Inicia la aplicación en modo GUI (Graphical User Interface).
    """
    logger.info("Iniciando aplicación en modo GUI")
    
    # Verificar dependencias
    disponible, mensaje_error = verificar_dependencias_gui()
    if not disponible:
        print(f"\n{mensaje_error}\n")
        logger.error("Tkinter no disponible, no se puede iniciar modo GUI")
        sys.exit(1)
    
    try:
        # Importar ui solo cuando se necesita (lazy import)
        import ui
        
        logger.info("Creando ventana principal")
        app = ui.MainWindow()
        
        logger.info("Iniciando mainloop de Tkinter")
        app.mainloop()
        
        logger.info("Aplicación GUI cerrada normalmente")
        
    except Exception as e:
        logger.critical(f"Error fatal en modo GUI: {e}", exc_info=True)
        print(f"\nError fatal en modo gráfico: {e}")
        sys.exit(1)


def crear_parser() -> argparse.ArgumentParser:
    """
    Crea y configura el parser de argumentos de línea de comandos.
    
    Returns:
        ArgumentParser configurado
    """
    parser = argparse.ArgumentParser(
        prog='Gestor de Clientes',
        description='Sistema de gestión de clientes con RUT chileno',
        epilog='Ejemplo: python run.py --cli',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Grupo de modos mutuamente excluyentes
    grupo_modo = parser.add_mutually_exclusive_group()
    
    grupo_modo.add_argument(
        '--cli', '-c',
        action='store_true',
        help='Iniciar en modo CLI (línea de comandos)'
    )
    
    grupo_modo.add_argument(
        '--gui', '-g',
        action='store_true',
        help='Iniciar en modo GUI (interfaz gráfica) [por defecto]'
    )
    
    # Argumentos adicionales
    parser.add_argument(
        '--version', '-v',
        action='version',
        version=f'%(prog)s {config.APP_VERSION}'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Activar modo debug (logging detallado)'
    )
    
    parser.add_argument(
        '--info',
        action='store_true',
        help='Mostrar información del sistema'
    )
    
    return parser


def mostrar_info_sistema() -> None:
    """Muestra información del sistema y configuración."""
    print("\n" + "="*60)
    print("INFORMACIÓN DEL SISTEMA")
    print("="*60)
    
    print(f"\nAplicación:")
    print(f"  Nombre:         {config.APP_NAME}")
    print(f"  Versión:        {config.APP_VERSION}")
    
    print(f"\nPython:")
    print(f"  Versión:        {sys.version}")
    print(f"  Ejecutable:     {sys.executable}")
    
    print(f"\nRutas:")
    print(f"  Directorio raíz:    {config.ROOT_DIR}")
    print(f"  Base de datos:      {config.DATABASE_PATH}")
    print(f"  Archivo de logs:    {config.LOG_FILE}")
    
    print(f"\nConfiguración:")
    print(f"  Nivel de log:       {config.LOG_LEVEL}")
    print(f"  Modo testing:       {config.IS_TESTING}")
    
    # Verificar archivos
    print(f"\nEstado de archivos:")
    print(f"  Base de datos existe: {config.DATABASE_PATH.exists()}")
    print(f"  Logs existe:          {config.LOG_FILE.exists()}")
    
    # Contar clientes
    try:
        from database import obtener_repositorio
        repo = obtener_repositorio()
        total = repo.contar()
        print(f"\n👥 Clientes registrados: {total}")
    except Exception as e:
        print(f"\nNo se pudo leer la base de datos: {e}")
    
    print("\n" + "="*60 + "\n")


def main() -> None:
    """
    Función principal que procesa argumentos y lanza la aplicación.
    """
    # Crear parser de argumentos
    parser = crear_parser()
    args = parser.parse_args()
    
    # Activar debug si se solicita
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Modo DEBUG activado")
    
    # Mostrar información si se solicita
    if args.info:
        mostrar_info_sistema()
        sys.exit(0)
    
    # Determinar modo de ejecución
    if args.cli:
        # Modo CLI explícito
        iniciar_modo_cli()
    elif args.gui:
        # Modo GUI explícito
        iniciar_modo_gui()
    else:
        # Modo por defecto: intentar GUI, fallback a CLI
        disponible, _ = verificar_dependencias_gui()
        if disponible:
            iniciar_modo_gui()
        else:
            print("GUI no disponible, iniciando en modo CLI...\n")
            iniciar_modo_cli()


# ============= PUNTO DE ENTRADA =============

if __name__ == "__main__":
    """
    Punto de entrada cuando se ejecuta el script directamente.
    
    Esto asegura que el código solo se ejecute cuando se llama:
        python run.py
    
    Y NO cuando se importa:
        from run import main
    """
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nAplicación interrumpida por el usuario")
        logger.info("Aplicación interrumpida por el usuario")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Error crítico no manejado: {e}", exc_info=True)
        print(f"\nError crítico: {e}")
        print("Por favor revise el archivo de logs para más detalles.")
        sys.exit(1)

