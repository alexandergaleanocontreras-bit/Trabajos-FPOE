import csv
import threading
from datetime import datetime
from pathlib import Path

from servidor_clima import CIUDADES, ServidorCaido, consultar_clima

INTERVALO_SEGUNDOS = 10
CARPETA_LECTURAS = Path(__file__).resolve().parent / 'lecturas'

candado = threading.Lock()
contadores = {'lecturas': 0, 'fallas': 0}


def guardar_lectura(lectura, origen):
    registro = {
        'hora': lectura['hora'],
        'ciudad': lectura['ciudad'],
        'temperatura': lectura['temperatura'],
        'humedad': lectura['humedad'],
        'origen': origen,
    }
    with candado:
        contadores['lecturas'] += 1
        CARPETA_LECTURAS.mkdir(exist_ok=True)
        fecha = datetime.now().strftime('%Y%m%d')
        archivo = CARPETA_LECTURAS / f'lecturas_{fecha}.csv'
        nuevo = not archivo.exists()
        with open(archivo, 'a', newline='', encoding='utf-8') as destino:
            escritor = csv.DictWriter(
                destino,
                fieldnames=['hora', 'ciudad', 'temperatura', 'humedad', 'origen'],
            )
            if nuevo:
                escritor.writeheader()
            escritor.writerow(registro)


def registrar_falla():
    with candado:
        contadores['fallas'] += 1


def obtener_estado():
    with candado:
        return contadores['lecturas'], contadores['fallas']


class HiloMonitor(threading.Thread):

    def __init__(self):
        super().__init__(name='monitor', daemon=True)
        self.evento_parar = threading.Event()

    def run(self):
        vuelta = 0
        while not self.evento_parar.is_set():
            ciudad = CIUDADES[vuelta % len(CIUDADES)]
            vuelta += 1
            try:
                lectura = consultar_clima(ciudad)
            except ServidorCaido as error:
                registrar_falla()
                print(f'[monitor] FALLA: {error}')
            else:
                guardar_lectura(lectura, 'automática')
                print(
                    f"[monitor] {lectura['hora']} {lectura['ciudad']}: "
                    f"{lectura['temperatura']} °C, {lectura['humedad']} %"
                )
            self.evento_parar.wait(INTERVALO_SEGUNDOS)
        print('[monitor] Hilo detenido.')

    def detener(self):
        self.evento_parar.set()


def consulta_manual(ciudad):
    try:
        lectura = consultar_clima(ciudad)
    except ServidorCaido as error:
        registrar_falla()
        print(f'[manual] FALLA: {error}')
    else:
        guardar_lectura(lectura, 'manual')
        print(
            f"[manual] {lectura['hora']} {lectura['ciudad']}: "
            f"{lectura['temperatura']} °C, {lectura['humedad']} %"
        )


def main():
    print('Estación del clima. Ciudades: ' + ', '.join(CIUDADES))
    print('Escriba una ciudad para consultarla ya, "estado" para ver los contadores o "salir".')

    monitor = HiloMonitor()
    monitor.start()

    while True:
        comando = input('> ').strip()
        if comando == 'salir':
            break
        elif comando == 'estado':
            lecturas, fallas = obtener_estado()
            print(f'Lecturas: {lecturas} · Fallas: {fallas}')
        elif comando in CIUDADES:
            print(f'[manual] Consultando {comando}…')
            hilo = threading.Thread(
                target=consulta_manual,
                args=(comando,),
                daemon=True,
            )
            hilo.start()
        else:
            print('Comando no reconocido.')

    monitor.detener()
    monitor.join(timeout=2)
    print('Programa terminado.')


if __name__ == '__main__':
    main()
