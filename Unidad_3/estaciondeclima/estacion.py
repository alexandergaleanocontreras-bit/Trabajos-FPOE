import csv
import threading
from datetime import datetime
from pathlib import Path

from servidor_clima import CIUDADES, ServidorCaido, consultar_clima

INTERVALO_SEGUNDOS = 10

CARPETA_LECTURAS = Path(__file__).resolve().parent / 'lecturas'
COLUMNAS = ['hora', 'ciudad', 'temperatura', 'humedad', 'origen']

# Un único candado protege el CSV y los dos contadores.
candado = threading.Lock()
contadores = {'lecturas': 0, 'fallas': 0}


def guardar_lectura(lectura, origen):
    """Agrega la lectura al CSV del día y suma al contador, todo con el mismo candado."""
    with candado:
        CARPETA_LECTURAS.mkdir(exist_ok=True)
        ruta = CARPETA_LECTURAS / ('lecturas_' + datetime.now().strftime('%Y%m%d') + '.csv')
        es_nuevo = not ruta.exists() or ruta.stat().st_size == 0
        with open(ruta, 'a', newline='', encoding='utf-8') as archivo:
            escritor = csv.writer(archivo)
            if es_nuevo:
                escritor.writerow(COLUMNAS)
            escritor.writerow([
                lectura['hora'], lectura['ciudad'],
                lectura['temperatura'], lectura['humedad'], origen,
            ])
        contadores['lecturas'] += 1


def contar_falla():
    with candado:
        contadores['fallas'] += 1


def consultar_y_registrar(ciudad, origen):
    """La consulta lenta va FUERA del candado. Imprime con el prefijo [origen]."""
    prefijo = '[' + origen + ']'
    try:
        lectura = consultar_clima(ciudad)
    except ServidorCaido as error:
        contar_falla()
        print(prefijo, 'FALLA:', error)
        return
    guardar_lectura(lectura, 'automática' if origen == 'monitor' else 'manual')
    print(prefijo, lectura['hora'], str(lectura['ciudad']) + ':',
          str(lectura['temperatura']) + ' °C,', str(lectura['humedad']), '%')


class HiloMonitor(threading.Thread):

    def __init__(self):
        super().__init__(name='hilo_monitor', daemon=True)
        self.evento_parar = threading.Event()
        self.indice = 0

    def run(self):
        while not self.evento_parar.is_set():
            ciudad = CIUDADES[self.indice % len(CIUDADES)]
            self.indice += 1
            consultar_y_registrar(ciudad, 'monitor')
            self.evento_parar.wait(INTERVALO_SEGUNDOS)
        print('[monitor] Hilo detenido.')

    def detener(self):
        self.evento_parar.set()


def consulta_manual(ciudad):
    print('[manual] Consultando ' + ciudad + '…')
    hilo = threading.Thread(
        name='manual_' + ciudad, target=consultar_y_registrar,
        args=(ciudad, 'manual'), daemon=True,
    )
    hilo.start()  # sin join: el hilo principal sigue leyendo comandos


def mostrar_estado():
    with candado:
        print('Lecturas:', contadores['lecturas'], '· Fallas:', contadores['fallas'])


def main():
    print('Estación del clima. Ciudades: ' + ', '.join(CIUDADES))
    print('Escriba una ciudad para consultarla ya, "estado" para ver los contadores o "salir".')

    monitor = HiloMonitor()
    monitor.start()

    ciudades = {c.casefold(): c for c in CIUDADES}
    while True:
        try:
            comando = input('> ').strip()
        except (EOFError, KeyboardInterrupt):
            break
        if comando.casefold() == 'salir':
            break
        elif comando.casefold() == 'estado':
            mostrar_estado()
        elif comando.casefold() in ciudades:
            consulta_manual(ciudades[comando.casefold()])
        else:
            print('Comando no reconocido.')

    monitor.detener()
    monitor.join(timeout=2)
    print('Programa terminado.')


if __name__ == '__main__':
    main()
