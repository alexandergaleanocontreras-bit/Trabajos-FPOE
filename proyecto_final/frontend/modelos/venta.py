import tkinter as tk


class Venta():

    def __init__(self, ventana_principal):
        self.id = None
        self.cliente = tk.StringVar(ventana_principal)
        self.metodo_pago = tk.StringVar(ventana_principal, value='EFECTIVO')
        self.observaciones = tk.StringVar(ventana_principal)

    def limpiar(self):
        self.id = None
        self.cliente.set('')
        self.metodo_pago.set('EFECTIVO')
        self.observaciones.set('')

    def a_diccionario(self):
        return {
            'cliente': self.cliente.get().strip(),
            'metodo_pago': self.metodo_pago.get().strip(),
            'observaciones': self.observaciones.get().strip(),
        }
