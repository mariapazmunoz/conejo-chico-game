import socket
import pickle

from math import trunc

import parametros as p

def serializar_mensaje(mensaje: str) -> bytearray:
    codificado = mensaje.encode()
    return bytearray(codificado)

def separar_mensaje(mensaje: bytearray) -> list:
    indice = 0
    a = bytearray()
    b = bytearray()
    c = bytearray()
    largo = len(mensaje)
    for i in range(largo//3+1):
        if largo > indice:
            a.append(mensaje[indice])
            indice += 1
        if largo > indice:
            b.append(mensaje[indice])
            indice += 1
        if largo > indice:
            c.append(mensaje[indice])
            indice += 1
        if largo > indice:
            c.append(mensaje[indice])
            indice += 1
        if largo > indice:
            b.append(mensaje[indice])
            indice += 1
        if largo > indice:
            a.append(mensaje[indice])
            indice += 1
    return [a,b,c]

def encriptar_mensaje(mensaje: bytearray) -> bytearray:
    mensaje_separado = separar_mensaje(mensaje)
    a = mensaje_separado[0]
    b = mensaje_separado[1]
    c = mensaje_separado[2]
    if (a[0] + b[-1] + c[0]) % 2 == 0:
        return bytearray(b'1') + a + c + b
    return bytearray(b'0') + b + a + c

def codificar_mensaje(mensaje: bytearray) -> list[bytearray]:

    largo = len(mensaje)
    primero = bytearray(largo.to_bytes(4,byteorder="big"))
    lista = [primero]
    division = largo/36
    truncado = trunc(division)

    if truncado == 0:
        restante = 36 - largo
        mensaje.extend(bytearray(b'\x00'*restante))
        lista.append(bytearray((1).to_bytes(4,"big")))
        lista.append(bytearray(mensaje))
        return lista

    if largo % 36 != 0:
        restante = 36 - (largo%36)
        mensaje.extend(bytearray(b'\x00' * restante))

    indice_1 = 0
    indice_2  = 1

    for i in range(truncado+1):
        bloque = mensaje[36*indice_1:36*indice_2]
        lista.append(bytearray((i+1).to_bytes(4,"big")))
        lista.append(bytearray(bloque))
        indice_1 += 1
        indice_2 += 1

    return lista

def decodificar(mensaje: list[bytearray]) -> bytearray:
    primera_vez = True
    largo = int.from_bytes(mensaje[0], byteorder='big')
    mensaje.pop(0)
    while len(mensaje) > 0:
        if primera_vez:
            mensaje_dec = bytearray(mensaje[1:2][0])
        elif not primera_vez:
            mensaje_agregar = bytearray(mensaje[1:2][0])
            mensaje_dec.extend(mensaje_agregar)

        mensaje.pop(0)
        mensaje.pop(0)
        primera_vez = False

    return mensaje_dec[:largo]

def desencriptar(mensaje_dec: bytearray) -> str:

    mensaje_dec = decodificar(mensaje_dec)

    if mensaje_dec[:1] == bytearray(b'0'):
        mensaje_dec = mensaje_dec[1:]

        if len(mensaje_dec) % 3 == 0:
            division = int(len(mensaje_dec[1:]) / 3)
            b = mensaje_dec[:division + 1]
            a = mensaje_dec[division + 1:2*division + 2]
            c = mensaje_dec[2*division + 2:]

        elif len(mensaje_dec) % 3 == 2:
            if len(mensaje_dec) > 6:
                equivalente = (len(mensaje_dec) - 1 ) % 6 + 1
            else:
                equivalente = len(mensaje_dec)
            division = int(len(mensaje_dec[1:]) // 3)
            if equivalente == 2:
                b = mensaje_dec[:division + 1]
                a = mensaje_dec[division + 1:2*division + 2]
                c = mensaje_dec[2*division + 2:]
            elif equivalente == 5:
                b = mensaje_dec[:division + 1]
                a = mensaje_dec[division + 1:2*division + 2]
                c = mensaje_dec[2*division + 2:]

        elif len(mensaje_dec) % 3 == 1:
            if len(mensaje_dec) > 6:
                equivalente = (len(mensaje_dec) - 1 ) % 6 + 1
            else:
                equivalente = len(mensaje_dec)
            division = int(len(mensaje_dec[1:]) // 3)
            if equivalente == 1:
                b = mensaje_dec[:division]
                a = mensaje_dec[division:2*division + 1]
                c = mensaje_dec[2*division + 1:]
            elif equivalente == 4:
                b = mensaje_dec[:division]
                a = mensaje_dec[division:2*division]
                c = mensaje_dec[2*division:]

    elif mensaje_dec[:1] == bytearray(b'1'):
        mensaje_dec = mensaje_dec[1:]
        if len(mensaje_dec) % 3 == 0:
            division = int(len(mensaje_dec) / 3)
            a = mensaje_dec[ : division]
            c = mensaje_dec[division : 2 * division]
            b = mensaje_dec[2 * division :]

        elif len(mensaje_dec) % 3 == 2:
            if len(mensaje_dec) > 6:
                equivalente = (len(mensaje_dec) - 1 ) % 6 + 1
            else:
                equivalente = len(mensaje_dec)
            division = int(len(mensaje_dec[1:]) // 3)
            if equivalente == 2:
                a = mensaje_dec[:division + 1]
                c = mensaje_dec[division + 1: 2 * division + 1]
                b = mensaje_dec[2 * division + 1:]
            elif equivalente == 5:
                a = mensaje_dec[ : division]
                c = mensaje_dec[division : 2 * division + 1]
                b = mensaje_dec[2 * division + 1 : ]

        elif len(mensaje_dec) % 3 == 1:
            if len(mensaje_dec) > 6:
                equivalente = len(mensaje_dec) % 6
            else:
                equivalente = len(mensaje_dec)
            division = int(len(mensaje_dec[1:]) // 3)
            if equivalente == 1:
                a = mensaje_dec[:division + 1]
                c = mensaje_dec[division + 1:2*division+1]
                b = mensaje_dec[2*division+1:]
            elif equivalente == 4:
                a = mensaje_dec[:division]
                c = mensaje_dec[division:2*division + 1]
                b = mensaje_dec[2*division + 1:]

    mensaje_str =  ""
    i = -1

    while i <= len(a):
        i += 1
        if i < len(a):
            mensaje_str = mensaje_str + chr(a[i])
        if i < len(b):
            mensaje_str = mensaje_str + chr(b[i])
        if i < len(c):
            mensaje_str = mensaje_str + chr(c[i])
        i += 1
        if i < len(c):
            mensaje_str = mensaje_str + chr(c[i])
        if i <  len(b):
            mensaje_str = mensaje_str + chr(b[i])
        if i < len(a):
            mensaje_str = mensaje_str + chr(a[i])

    return mensaje_str

def recibir_bytes(cantidad: int, socket: socket) -> bytearray:
    bytes_leidos = bytearray()
    while len(bytes_leidos) < cantidad:
        cantidad_restante = cantidad - len(bytes_leidos)
        bytes_leer = min(4096, cantidad_restante)
        respuesta = socket.recv(bytes_leer)
        if len(respuesta) < bytes_leer:
            return bytes_leidos
        bytes_leidos += respuesta
    return bytes_leidos

def mandar_mensaje(socket, mensaje: str) -> None:
    msj_serializado = serializar_mensaje(mensaje)
    msj_encriptado = encriptar_mensaje(msj_serializado)
    msj_codificado = codificar_mensaje(msj_encriptado)
    bytes_mensaje = pickle.dumps(msj_codificado)
    socket.sendall(len(bytes_mensaje).to_bytes(4, 'big'))
    socket.sendall(bytes_mensaje)