import tkinter as tk


class Producto():

    def __init__(self, ventana_principal):
        self.id = None
        self.nombre = tk.StringVar(ventana_principal)
        self.precio = tk.StringVar(ventana_principal)
        self.stock = tk.StringVar(ventana_principal)
        self.activo = tk.BooleanVar(ventana_principal, value=True)

    def limpiar(self):
        self.id = None
        self.nombre.set('')
        self.precio.set('')
        self.stock.set('0')
        self.activo.set(True)

    def a_diccionario(self):
        return {
            'nombre': self.nombre.get().strip(),
            'precio': float(self.precio.get().strip()),
            'stock': int(self.stock.get().strip()),
            'activo': self.activo.get(),
        }
