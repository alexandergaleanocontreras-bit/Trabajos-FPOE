import os
import tkinter as tk
from tkinter import ttk, messagebox
from controladores.backup import HiloBackup
from controladores.comunicacion import Comunicacion, ErrorComunicacion
from controladores.validaciones import Validaciones
from modelos.producto import Producto
from modelos.venta import Venta

ROJO = '#b00020'


class Interfaz():

    def __init__(self):
        self.ventana_principal = tk.Tk()
        self.comunicacion = Comunicacion()

        self.producto = Producto(self.ventana_principal)
        self.venta = Venta(self.ventana_principal)
        self.producto_combo_var = tk.StringVar(self.ventana_principal)
        self.cantidad_var = tk.StringVar(self.ventana_principal, value='1')

        self.productos_activos = {}
        self.venta_seleccionada_id = None

        ruta_backups = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'backups'
        )
        self.hilo_backup = HiloBackup(ruta_backups)

    def mostrar_interfaz(self):
        self.ventana_principal.title('Comercializadora El Cafetal - Punto de Venta')
        self.ventana_principal.geometry('920x600')
        self.ventana_principal.configure(padx=12, pady=12)

        notebook = ttk.Notebook(self.ventana_principal)
        notebook.pack(fill='both', expand=True)

        tab_productos = ttk.Frame(notebook, padding=10)
        tab_ventas = ttk.Frame(notebook, padding=10)

        notebook.add(tab_productos, text='Productos')
        notebook.add(tab_ventas, text='Ventas')

        self.construir_tab_productos(tab_productos)
        self.construir_tab_ventas(tab_ventas)

        self.ventana_principal.protocol('WM_DELETE_WINDOW', self.al_cerrar)

        self.cargar_productos()
        self.cargar_ventas()
        self.hilo_backup.start()

        self.ventana_principal.mainloop()

    # =========================================================================
    # PESTAÑA 1: PRODUCTOS (CRUD completo con GET, POST, PUT, PATCH, DELETE)
    # =========================================================================
    def construir_tab_productos(self, padre):
        frame_form = ttk.LabelFrame(padre, text='Datos del producto', padding=10)
        frame_form.pack(fill='x', pady=(0, 10))

        ttk.Label(frame_form, text='Nombre:').grid(row=0, column=0, sticky='w', padx=5, pady=4)
        entry_nombre = ttk.Entry(frame_form, textvariable=self.producto.nombre, width=30)
        entry_nombre.grid(row=0, column=1, sticky='w', padx=5, pady=4)
        self.lbl_err_nombre = tk.Label(frame_form, text='', fg=ROJO)
        self.lbl_err_nombre.grid(row=0, column=2, sticky='w', padx=5)
        entry_nombre.bind(
            '<KeyRelease>',
            lambda e: self.lbl_err_nombre.config(
                text=Validaciones.validarTexto(self.producto.nombre.get(), 'Nombre', 100) or ''
            )
        )

        ttk.Label(frame_form, text='Precio:').grid(row=1, column=0, sticky='w', padx=5, pady=4)
        entry_precio = ttk.Entry(frame_form, textvariable=self.producto.precio, width=18)
        entry_precio.grid(row=1, column=1, sticky='w', padx=5, pady=4)
        self.lbl_err_precio = tk.Label(frame_form, text='', fg=ROJO)
        self.lbl_err_precio.grid(row=1, column=2, sticky='w', padx=5)
        entry_precio.bind(
            '<KeyRelease>',
            lambda e: self.lbl_err_precio.config(
                text=Validaciones.validarDecimalPositivo(self.producto.precio.get(), 'Precio') or ''
            )
        )

        ttk.Label(frame_form, text='Stock:').grid(row=2, column=0, sticky='w', padx=5, pady=4)
        entry_stock = ttk.Entry(frame_form, textvariable=self.producto.stock, width=18)
        entry_stock.grid(row=2, column=1, sticky='w', padx=5, pady=4)
        self.lbl_err_stock = tk.Label(frame_form, text='', fg=ROJO)
        self.lbl_err_stock.grid(row=2, column=2, sticky='w', padx=5)
        entry_stock.bind(
            '<KeyRelease>',
            lambda e: self.lbl_err_stock.config(
                text=Validaciones.validarEnteroNoNegativo(self.producto.stock.get(), 'Stock', 0) or ''
            )
        )

        chk_activo = ttk.Checkbutton(frame_form, text='Activo para venta', variable=self.producto.activo)
        chk_activo.grid(row=3, column=1, sticky='w', padx=5, pady=4)

        frame_botones = ttk.Frame(frame_form)
        frame_botones.grid(row=4, column=0, columnspan=3, sticky='w', pady=(8, 0))

        ttk.Button(frame_botones, text='Crear (POST)', command=self.crear_producto).pack(side='left', padx=4)
        ttk.Button(frame_botones, text='Actualizar (PUT)', command=self.actualizar_producto).pack(side='left', padx=4)
        ttk.Button(frame_botones, text='Activar / Desactivar (PATCH)', command=self.cambiar_estado_producto).pack(side='left', padx=4)
        ttk.Button(frame_botones, text='Eliminar (DELETE)', command=self.eliminar_producto).pack(side='left', padx=4)
        ttk.Button(frame_botones, text='Limpiar', command=self.limpiar_producto).pack(side='left', padx=4)

        frame_tabla = ttk.LabelFrame(padre, text='Inventario registrado (seleccione una fila para editar)', padding=10)
        frame_tabla.pack(fill='both', expand=True)

        columnas = ('id', 'nombre', 'precio', 'stock', 'activo')
        self.tabla_productos = ttk.Treeview(frame_tabla, columns=columnas, show='headings', height=12)
        self.tabla_productos.heading('id', text='ID')
        self.tabla_productos.heading('nombre', text='Nombre')
        self.tabla_productos.heading('precio', text='Precio ($)')
        self.tabla_productos.heading('stock', text='Stock')
        self.tabla_productos.heading('activo', text='Estado')

        self.tabla_productos.column('id', width=50, anchor='center')
        self.tabla_productos.column('nombre', width=280)
        self.tabla_productos.column('precio', width=120, anchor='e')
        self.tabla_productos.column('stock', width=100, anchor='center')
        self.tabla_productos.column('activo', width=120, anchor='center')

        self.tabla_productos.pack(fill='both', expand=True)
        self.tabla_productos.bind('<<TreeviewSelect>>', self.al_seleccionar_producto)

    def cargar_productos(self):
        try:
            lista = self.comunicacion.listar('productos')
        except ErrorComunicacion as error:
            messagebox.showerror('Error de conexión', str(error))
            return

        for fila in self.tabla_productos.get_children():
            self.tabla_productos.delete(fila)

        self.productos_activos = {}
        opciones_combo = []

        for prod in lista:
            estado_txt = 'Activo' if prod['activo'] else 'Inactivo'
            self.tabla_productos.insert(
                '', 'end',
                values=(prod['id'], prod['nombre'], prod['precio'], prod['stock'], estado_txt)
            )
            if prod['activo']:
                etiqueta = f"{prod['id']} - {prod['nombre']} (${prod['precio']} | Stock: {prod['stock']})"
                self.productos_activos[etiqueta] = prod
                opciones_combo.append(etiqueta)

        if hasattr(self, 'combo_productos'):
            self.combo_productos['values'] = opciones_combo
            if opciones_combo:
                self.producto_combo_var.set(opciones_combo[0])
            else:
                self.producto_combo_var.set('')

    def al_seleccionar_producto(self, evento):
        seleccion = self.tabla_productos.selection()
        if not seleccion:
            return
        valores = self.tabla_productos.item(seleccion[0], 'values')
        self.producto.id = int(valores[0])
        self.producto.nombre.set(valores[1])
        self.producto.precio.set(valores[2])
        self.producto.stock.set(valores[3])
        self.producto.activo.set(valores[4] == 'Activo')

    def limpiar_producto(self):
        self.producto.limpiar()
        self.lbl_err_nombre.config(text='')
        self.lbl_err_precio.config(text='')
        self.lbl_err_stock.config(text='')
        for item in self.tabla_productos.selection():
            self.tabla_productos.selection_remove(item)

    def crear_producto(self):
        errores = Validaciones.validarProducto(self.producto)
        if errores:
            messagebox.showwarning('Revise los datos', '\n'.join(errores))
            return
        try:
            creado = self.comunicacion.crear('productos', self.producto.a_diccionario())
            messagebox.showinfo('Guardado', f"Producto '{creado['nombre']}' creado con ID {creado['id']}.")
            self.limpiar_producto()
            self.cargar_productos()
        except ErrorComunicacion as error:
            messagebox.showerror('No se pudo crear', str(error))

    def actualizar_producto(self):
        if self.producto.id is None:
            messagebox.showwarning('Atención', 'Seleccione primero un producto de la tabla.')
            return
        errores = Validaciones.validarProducto(self.producto)
        if errores:
            messagebox.showwarning('Revise los datos', '\n'.join(errores))
            return
        try:
            actualizado = self.comunicacion.reemplazar(
                'productos', self.producto.id, self.producto.a_diccionario()
            )
            messagebox.showinfo('Actualizado', f"Producto '{actualizado['nombre']}' actualizado.")
            self.limpiar_producto()
            self.cargar_productos()
        except ErrorComunicacion as error:
            messagebox.showerror('No se pudo actualizar', str(error))

    def cambiar_estado_producto(self):
        if self.producto.id is None:
            messagebox.showwarning('Atención', 'Seleccione primero un producto de la tabla.')
            return
        nuevo_estado = not self.producto.activo.get()
        try:
            actualizado = self.comunicacion.modificar(
                'productos', self.producto.id, {'activo': nuevo_estado}
            )
            estado_txt = 'activado' if actualizado['activo'] else 'desactivado'
            messagebox.showinfo('Estado actualizado', f"Producto '{actualizado['nombre']}' {estado_txt}.")
            self.limpiar_producto()
            self.cargar_productos()
        except ErrorComunicacion as error:
            messagebox.showerror('Error', str(error))

    def eliminar_producto(self):
        if self.producto.id is None:
            messagebox.showwarning('Atención', 'Seleccione primero un producto de la tabla.')
            return
        if not messagebox.askyesno('Confirmar', '¿Seguro que desea eliminar este producto?'):
            return
        try:
            self.comunicacion.eliminar('productos', self.producto.id)
            messagebox.showinfo('Eliminado', 'Producto eliminado correctamente.')
            self.limpiar_producto()
            self.cargar_productos()
        except ErrorComunicacion as error:
            messagebox.showerror('No se pudo eliminar', str(error))

    # =========================================================================
    # PESTAÑA 2: VENTAS Y DETALLES DE VENTA
    # =========================================================================
    def construir_tab_ventas(self, padre):
        panel_superior = ttk.Frame(padre)
        panel_superior.pack(fill='both', expand=True)

        # Izquierda: Crear y listar ventas
        izq = ttk.LabelFrame(panel_superior, text='1. Registro de Ventas', padding=8)
        izq.pack(side='left', fill='both', expand=True, padx=(0, 6))

        ttk.Label(izq, text='Cliente:').grid(row=0, column=0, sticky='w', pady=3)
        ttk.Entry(izq, textvariable=self.venta.cliente, width=25).grid(row=0, column=1, sticky='w', pady=3)

        ttk.Label(izq, text='Método de pago:').grid(row=1, column=0, sticky='w', pady=3)
        combo_pago = ttk.Combobox(
            izq, textvariable=self.venta.metodo_pago,
            values=('EFECTIVO', 'TARJETA', 'TRANSFERENCIA'), state='readonly', width=22
        )
        combo_pago.grid(row=1, column=1, sticky='w', pady=3)

        ttk.Label(izq, text='Observaciones:').grid(row=2, column=0, sticky='w', pady=3)
        ttk.Entry(izq, textvariable=self.venta.observaciones, width=25).grid(row=2, column=1, sticky='w', pady=3)

        frame_btn_v = ttk.Frame(izq)
        frame_btn_v.grid(row=3, column=0, columnspan=2, sticky='w', pady=6)
        ttk.Button(frame_btn_v, text='Nueva Venta (POST)', command=self.crear_venta).pack(side='left', padx=3)
        ttk.Button(frame_btn_v, text='Eliminar Venta (DELETE)', command=self.eliminar_venta).pack(side='left', padx=3)

        cols_v = ('id', 'cliente', 'metodo', 'total')
        self.tabla_ventas = ttk.Treeview(izq, columns=cols_v, show='headings', height=11)
        self.tabla_ventas.heading('id', text='ID')
        self.tabla_ventas.heading('cliente', text='Cliente')
        self.tabla_ventas.heading('metodo', text='Pago')
        self.tabla_ventas.heading('total', text='Total ($)')

        self.tabla_ventas.column('id', width=40, anchor='center')
        self.tabla_ventas.column('cliente', width=140)
        self.tabla_ventas.column('metodo', width=100, anchor='center')
        self.tabla_ventas.column('total', width=90, anchor='e')

        self.tabla_ventas.grid(row=4, column=0, columnspan=2, sticky='nsew', pady=(6, 0))
        self.tabla_ventas.bind('<<TreeviewSelect>>', self.al_seleccionar_venta)
        izq.rowconfigure(4, weight=1)
        izq.columnconfigure(1, weight=1)

        # Derecha: Detalles de la venta seleccionada
        der = ttk.LabelFrame(panel_superior, text='2. Detalles de la Venta Seleccionada', padding=8)
        der.pack(side='right', fill='both', expand=True, padx=(6, 0))

        self.lbl_venta_actual = ttk.Label(der, text='Seleccione una venta a la izquierda', font=('Segoe UI', 10, 'bold'))
        self.lbl_venta_actual.grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 6))

        ttk.Label(der, text='Producto:').grid(row=1, column=0, sticky='w', pady=3)
        self.combo_productos = ttk.Combobox(der, textvariable=self.producto_combo_var, state='readonly', width=32)
        self.combo_productos.grid(row=1, column=1, sticky='w', pady=3)

        ttk.Label(der, text='Cantidad:').grid(row=2, column=0, sticky='w', pady=3)
        ttk.Entry(der, textvariable=self.cantidad_var, width=10).grid(row=2, column=1, sticky='w', pady=3)

        frame_btn_d = ttk.Frame(der)
        frame_btn_d.grid(row=3, column=0, columnspan=2, sticky='w', pady=6)
        ttk.Button(frame_btn_d, text='Agregar Producto (POST)', command=self.agregar_detalle).pack(side='left', padx=3)
        ttk.Button(frame_btn_d, text='Quitar Detalle (DELETE)', command=self.eliminar_detalle).pack(side='left', padx=3)

        cols_d = ('id', 'producto', 'cantidad', 'precio', 'subtotal')
        self.tabla_detalles = ttk.Treeview(der, columns=cols_d, show='headings', height=9)
        self.tabla_detalles.heading('id', text='ID')
        self.tabla_detalles.heading('producto', text='Producto')
        self.tabla_detalles.heading('cantidad', text='Cant.')
        self.tabla_detalles.heading('precio', text='P. Unit.')
        self.tabla_detalles.heading('subtotal', text='Subtotal')

        self.tabla_detalles.column('id', width=35, anchor='center')
        self.tabla_detalles.column('producto', width=140)
        self.tabla_detalles.column('cantidad', width=50, anchor='center')
        self.tabla_detalles.column('precio', width=75, anchor='e')
        self.tabla_detalles.column('subtotal', width=85, anchor='e')

        self.tabla_detalles.grid(row=4, column=0, columnspan=2, sticky='nsew', pady=(6, 4))

        self.lbl_total_venta = ttk.Label(der, text='TOTAL VENTA: $0.00', font=('Segoe UI', 12, 'bold'))
        self.lbl_total_venta.grid(row=5, column=0, columnspan=2, sticky='e', pady=4)

        der.rowconfigure(4, weight=1)
        der.columnconfigure(1, weight=1)

    def cargar_ventas(self, mantener_id=None):
        try:
            ventas = self.comunicacion.listar('ventas')
        except ErrorComunicacion as error:
            messagebox.showerror('Error de conexión', str(error))
            return

        for fila in self.tabla_ventas.get_children():
            self.tabla_ventas.delete(fila)

        item_a_seleccionar = None
        for v in ventas:
            item_id = self.tabla_ventas.insert(
                '', 'end',
                values=(v['id'], v['cliente'], v['metodo_pago'], f"{float(v['total']):.2f}")
            )
            if mantener_id is not None and v['id'] == mantener_id:
                item_a_seleccionar = item_id

        if item_a_seleccionar:
            self.tabla_ventas.selection_set(item_a_seleccionar)

    def crear_venta(self):
        errores = Validaciones.validarVenta(self.venta)
        if errores:
            messagebox.showwarning('Revise los datos', '\n'.join(errores))
            return
        try:
            creada = self.comunicacion.crear('ventas', self.venta.a_diccionario())
            self.venta.limpiar()
            self.cargar_ventas(mantener_id=creada['id'])
            messagebox.showinfo('Venta creada', f"Venta #{creada['id']} creada. Ahora agregue los productos.")
        except ErrorComunicacion as error:
            messagebox.showerror('No se pudo crear la venta', str(error))

    def eliminar_venta(self):
        if self.venta_seleccionada_id is None:
            messagebox.showwarning('Atención', 'Seleccione una venta para eliminar.')
            return
        if not messagebox.askyesno('Confirmar', '¿Eliminar la venta seleccionada y devolver su stock?'):
            return
        try:
            self.comunicacion.eliminar('ventas', self.venta_seleccionada_id)
            self.venta_seleccionada_id = None
            self.lbl_venta_actual.config(text='Seleccione una venta a la izquierda')
            self.lbl_total_venta.config(text='TOTAL VENTA: $0.00')
            for fila in self.tabla_detalles.get_children():
                self.tabla_detalles.delete(fila)
            self.cargar_ventas()
            self.cargar_productos()
        except ErrorComunicacion as error:
            messagebox.showerror('Error', str(error))

    def al_seleccionar_venta(self, evento):
        seleccion = self.tabla_ventas.selection()
        if not seleccion:
            return
        valores = self.tabla_ventas.item(seleccion[0], 'values')
        self.venta_seleccionada_id = int(valores[0])
        self.lbl_venta_actual.config(text=f"Venta #{valores[0]} - Cliente: {valores[1]}")
        self.lbl_total_venta.config(text=f"TOTAL VENTA: ${valores[3]}")
        self.cargar_detalles_venta()

    def cargar_detalles_venta(self):
        if self.venta_seleccionada_id is None:
            return
        try:
            detalles = self.comunicacion.listar('detalles', {'venta': self.venta_seleccionada_id})
        except ErrorComunicacion as error:
            messagebox.showerror('Error', str(error))
            return

        for fila in self.tabla_detalles.get_children():
            self.tabla_detalles.delete(fila)

        for d in detalles:
            self.tabla_detalles.insert(
                '', 'end',
                values=(
                    d['id'],
                    d['producto_nombre'],
                    d['cantidad'],
                    f"{float(d['precio_unitario']):.2f}",
                    f"{float(d['subtotal']):.2f}",
                )
            )

    def agregar_detalle(self):
        if self.venta_seleccionada_id is None:
            messagebox.showwarning('Atención', 'Seleccione o cree primero una venta a la izquierda.')
            return
        etiqueta = self.producto_combo_var.get()
        if not etiqueta or etiqueta not in self.productos_activos:
            messagebox.showwarning('Atención', 'Seleccione un producto activo.')
            return
        error_cant = Validaciones.validarEnteroNoNegativo(self.cantidad_var.get(), 'Cantidad', 1)
        if error_cant:
            messagebox.showwarning('Revise la cantidad', error_cant)
            return

        producto_dict = self.productos_activos[etiqueta]
        datos = {
            'venta': self.venta_seleccionada_id,
            'producto': producto_dict['id'],
            'cantidad': int(self.cantidad_var.get().strip()),
        }
        try:
            self.comunicacion.crear('detalles', datos)
            self.cantidad_var.set('1')
            self.cargar_detalles_venta()
            self.cargar_ventas(mantener_id=self.venta_seleccionada_id)
            self.cargar_productos()
        except ErrorComunicacion as error:
            messagebox.showerror('No se pudo agregar', str(error))

    def eliminar_detalle(self):
        seleccion = self.tabla_detalles.selection()
        if not seleccion:
            messagebox.showwarning('Atención', 'Seleccione un detalle de la tabla derecha para quitarlo.')
            return
        detalle_id = int(self.tabla_detalles.item(seleccion[0], 'values')[0])
        try:
            self.comunicacion.eliminar('detalles', detalle_id)
            self.cargar_detalles_venta()
            self.cargar_ventas(mantener_id=self.venta_seleccionada_id)
            self.cargar_productos()
        except ErrorComunicacion as error:
            messagebox.showerror('Error', str(error))

    def al_cerrar(self):
        if messagebox.askyesno('Salir', '¿Seguro que desea cerrar la aplicación?'):
            self.hilo_backup.detener()
            self.ventana_principal.destroy()