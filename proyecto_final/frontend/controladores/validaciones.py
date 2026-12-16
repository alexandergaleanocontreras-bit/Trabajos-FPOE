import re


class Validaciones():

    @staticmethod
    def validarTexto(valor, campo, maximo, obligatorio=True):
        texto = valor.strip()
        if obligatorio and not texto:
            return campo + ': falta este dato.'
        if len(texto) > maximo:
            return campo + ': admite máximo ' + str(maximo) + ' caracteres.'
        return None

    @staticmethod
    def validarDecimalPositivo(valor, campo):
        texto = valor.strip()
        if not texto:
            return campo + ': falta este dato.'
        try:
            numero = float(texto)
            if numero <= 0:
                return campo + ': debe ser mayor que cero.'
        except ValueError:
            return campo + ': debe ser un número válido.'
        return None

    @staticmethod
    def validarEnteroNoNegativo(valor, campo, minimo=0):
        texto = valor.strip()
        if not re.fullmatch('[0-9]+', texto) or int(texto) < minimo:
            return campo + ': debe ser un entero mayor o igual a ' + str(minimo) + '.'
        return None

    @staticmethod
    def validarProducto(producto):
        errores = [
            Validaciones.validarTexto(producto.nombre.get(), 'Nombre', 100),
            Validaciones.validarDecimalPositivo(producto.precio.get(), 'Precio'),
            Validaciones.validarEnteroNoNegativo(producto.stock.get(), 'Stock', 0),
        ]
        return [error for error in errores if error]

    @staticmethod
    def validarVenta(venta):
        errores = [
            Validaciones.validarTexto(venta.cliente.get(), 'Cliente', 100),
            Validaciones.validarTexto(venta.metodo_pago.get(), 'Método de pago', 20),
        ]
        return [error for error in errores if error]
