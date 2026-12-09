import json
import os
import threading
from datetime import datetime
from controladores.comunicacion import Comunicacion, ErrorComunicacion

INTERVALO_BACKUP_MINUTOS = 10 


class HiloBackup(threading.Thread):

    def __init__(self, carpeta_backups):
        super().__init__(daemon=True)
        self.carpeta_backups = carpeta_backups
        self.evento_detener = threading.Event()
        self.comunicacion = Comunicacion()

    def realizar_backup(self):
        try:
            datos_respaldo = {
                'fecha_backup': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'productos': self.comunicacion.listar('productos'),
                'ventas': self.comunicacion.listar('ventas'),
                'detalles': self.comunicacion.listar('detalles'),
            }
            os.makedirs(self.carpeta_backups, exist_ok=True)
            nombre_archivo = 'backup_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.json'
            ruta = os.path.join(self.carpeta_backups, nombre_archivo)

            with open(ruta, 'w', encoding='utf-8') as archivo:
                json.dump(datos_respaldo, archivo, indent=4, ensure_ascii=False)
            print('[Backup] Copia guardada:', ruta)
        except ErrorComunicacion as error:
            print('[Backup] No se pudo conectar con el servidor, se reintentará en el siguiente ciclo:', error)
        except Exception as error:
            print('[Backup] Error inesperado al guardar respaldo:', error)

    def run(self):
        intervalo_segundos = INTERVALO_BACKUP_MINUTOS * 60
        while not self.evento_detener.is_set():
            if self.evento_detener.wait(intervalo_segundos):
                break
            self.realizar_backup()

    def detener(self):
        self.evento_detener.set()   