import json
import logging
import os
from datetime import datetime
from typing import List, Dict, Optional

class GestorTareas:
    """
    Clase responsable de la lógica de negocio para la gestión de tareas.

    Esta clase se encarga de todas las operaciones CRUD (Crear, Leer, Actualizar,
    Eliminar), así como de la persistencia de datos en un archivo JSON y el registro
    de auditoría mediante logging.

    Atributos:
        ARCHIVO_TAREAS (str): Nombre del archivo JSON donde se persisten las tareas.
        ARCHIVO_LOG (str): Nombre del archivo de log para auditoría.
        tareas (List[Dict]): Lista en memoria que mantiene el estado actual de las tareas.
    """
    ARCHIVO_TAREAS = "tareas.json"
    ARCHIVO_LOG = "registro.log"

    def __init__(self):
        """
        Inicializa una nueva instancia del gestor de tareas.

        Carga las tareas existentes desde el archivo JSON configurado para mantener
        la persistencia entre ejecuciones y configura el sistema de logging para
        registrar eventos importantes del sistema.
        """
        self.tareas = self._cargar_tareas()
        self._configurar_logger()

    def _configurar_logger(self):
        """
        Configura el sistema de logging de la aplicación.

        Establece el archivo de salida y el formato de los mensajes.
        Se utiliza para mantener un registro persistente y profesional de las acciones del sistema, facilitando la depuración y auditoría.
        """
        logging.basicConfig(
            filename=self.ARCHIVO_LOG,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

    def _cargar_tareas(self) -> List[Dict]:
        """
        Carga las tareas desde el archivo de almacenamiento JSON.

        Intenta leer el archivo configurado en ARCHIVO_TAREAS. Si el archivo no existe o contiene datos inválidos, se maneja la excepción retornando una lista vacía para permitir que la aplicación inicie sin errores.

        Returns:
            List[Dict]: Una lista de diccionarios, donde cada diccionario representa una tarea.
            Devuelve una lista vacía si no hay datos previos o hay error de lectura.
        """
        if not os.path.exists(self.ARCHIVO_TAREAS):
            return []
        try:
            with open(self.ARCHIVO_TAREAS, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def _guardar_tareas(self):
        """
        Persiste el estado actual de las tareas en el archivo JSON.

        Este método se llama después de cualquier modificación a la lista de tareas para asegurar la integridad de los datos. Maneja excepciones de entrada/salida registrando el error en el log.
        """
        try:
            with open(self.ARCHIVO_TAREAS, 'w', encoding='utf-8') as f:
                json.dump(self.tareas, f, indent=4, ensure_ascii=False)
        except IOError as e:
            logging.error(f"Error al guardar tareas: {e}")

    def agregar_tarea(self, titulo: str, descripcion: str, prioridad: str) -> Dict:
        """
        Crea una nueva tarea y la añade al sistema.

        Genera automáticamente un nuevo ID único (autoincremental) para la tarea,
        la guarda en memoria y persiste los cambios en el archivo JSON.

        Args:
            titulo (str): El título o nombre corto de la tarea.
            descripcion (str): Una descripción detallada de la tarea.
            prioridad (str): El nivel de prioridad (ej. 'alta', 'media', 'baja').

        Returns:
            Dict: El diccionario que representa la tarea creada, incluyendo su nuevo ID y estado inicial 'pendiente'.
        """
        nuevo_id = 1 if not self.tareas else max(t["id"] for t in self.tareas) + 1
        tarea = {
            "id": nuevo_id,
            "titulo": titulo,
            "descripcion": descripcion,
            "prioridad": prioridad,
            "estado": "pendiente"
        }
        self.tareas.append(tarea)
        self._guardar_tareas()
        logging.info(f"Tarea agregada: ID {nuevo_id} - {titulo}")
        return tarea

    def listar_tareas(self) -> List[Dict]:
        """
        Obtiene la lista completa de tareas actuales.

        Returns:
            List[Dict]: Lista de todas las tareas gestionadas por el sistema.
        """
        return self.tareas

    def buscar_tarea(self, id_tarea: int) -> Optional[Dict]:
        """
        Busca una tarea específica por su identificador.

        Args:
            id_tarea (int): El ID único de la tarea a buscar.

        Returns:
            Optional[Dict]: El diccionario de la tarea si se encuentra o None si no existe una tarea con ese ID.
        """
        for tarea in self.tareas:
            if tarea["id"] == id_tarea:
                return tarea
        return None

    def editar_tarea(self, id_tarea: int, titulo: str = None, descripcion: str = None, prioridad: str = None) -> bool:
        """
        Actualiza los datos de una tarea existente.

        Permite modificar parcialmente una tarea. Solamente los argumentos que no sean None actualizarán los campos correspondientes de la tarea.

        Args:
            id_tarea (int): El ID de la tarea a editar.
            titulo (str, optional): Nuevo título. Defaults to None.
            descripcion (str, optional): Nueva descripción. Defaults to None.
            prioridad (str, optional): Nueva prioridad. Defaults to None.

        Returns:
            bool: True si la tarea fue encontrada y editada exitosamente, False si la tarea no existe o no se realizaron cambios.
        """
        tarea = self.buscar_tarea(id_tarea)
        if tarea:
            cambios = []
            if titulo:
                tarea["titulo"] = titulo
                cambios.append("título")
            if descripcion:
                tarea["descripcion"] = descripcion
                cambios.append("descripción")
            if prioridad:
                tarea["prioridad"] = prioridad
                cambios.append("prioridad")
            
            if cambios:
                self._guardar_tareas()
                logging.info(f"Tarea editada: ID {id_tarea}. Campos modificados: {', '.join(cambios)}")
                return True
        return False

    def completar_tarea(self, id_tarea: int) -> bool:
        """
        Marca una tarea específica como completada.

        Args:
            id_tarea (int): El ID de la tarea a completar.

        Returns:
            bool: True si la tarea fue encontrada y actualizada, False si no se encontró la tarea.
        """
        tarea = self.buscar_tarea(id_tarea)
        if tarea:
            tarea["estado"] = "completada"
            self._guardar_tareas()
            logging.info(f"Tarea completada: ID {id_tarea}")
            return True
        return False

    def eliminar_tarea(self, id_tarea: int) -> bool:
        """
        Elimina permanentemente una tarea del sistema.

        Args:
            id_tarea (int): El ID de la tarea a eliminar.

        Returns:
            bool: True si la tarea fue encontrada y eliminada, False si no se encontró la tarea.
        """
        tarea = self.buscar_tarea(id_tarea)
        if tarea:
            self.tareas.remove(tarea)
            self._guardar_tareas()
            logging.info(f"Tarea eliminada: ID {id_tarea}")
            return True
        return False
