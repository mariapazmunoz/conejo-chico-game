import socket
import pickle
import sys
import threading
import json

from tabulate import tabulate

import funciones as f

class Servidor:

    def __init__(self, puerto: int, host: str):

        self.host = host
        self.port = puerto
        self.ranking = []
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sockets = {}
        self.sock.bind((self.host, self.port))
        self.sock.listen()
        self.accept_connections()
        self.tabla = [["Jugador","Eventos","Detalles"]]
        self.usuarios_no_permitidos = ["Kira896","Mari123"]

    def accept_connections(self):
        thread = threading.Thread(target = self.accept_connections_thread)
        thread.start()

    def accept_connections_thread(self):
        while True:
            socket_cliente, address = self.sock.accept()
            self.sockets[socket_cliente] = address
            listening_client_thread = threading.Thread(
                target = self.listen_client_thread,
                args = (socket_cliente, ),
                daemon = True)
            listening_client_thread.start()

    def listen_client_thread(self, socket_cliente: socket) -> None:
        while True:
            largo_mensaje = int.from_bytes(self.recibir_bytes(socket_cliente, 4), 'big')
            bytes_mensaje = self.recibir_bytes(socket_cliente, largo_mensaje)
            if largo_mensaje == 0:
                del self.sockets[socket_cliente]
                break
            try:
                mensaje = pickle.loads(bytes_mensaje)
                mensaje_listo = f.desencriptar(mensaje)
                self.manejar_mensaje(mensaje_listo, socket_cliente)
            except ConnectionResetError:
                del self.sockets[socket_cliente]
                break

    def recibir_bytes(self, socket_cliente: socket, cantidad: int) -> bytearray:
        bytes_leidos = bytearray()
        while len(bytes_leidos) < cantidad:
            cantidad_restante = cantidad - len(bytes_leidos)
            bytes_leer = min(4096, cantidad_restante)
            respuesta = socket_cliente.recv(bytes_leer)
            if len(respuesta) < bytes_leer:
                return bytes_leidos
            bytes_leidos += respuesta
        return bytes_leidos

    def manejar_mensaje(self, mensaje_listo: str, socket_cliente: socket):
        accion = mensaje_listo[:2]
        mensaje = mensaje_listo[2:]
        mensaje_separado = mensaje.split("-")
        if accion == "CO":
            if f.usuario_permitido(mensaje, self.usuarios_no_permitidos):
                self.tabla.append([mensaje, "Conectarse","-"])
                self.enviar("Permitido", socket_cliente)
                resultado = f.usuarios_antiguos(mensaje)
                if resultado[0]:
                    nivel = resultado[1]
                    puntaje = resultado[2]
                    mensaje_enviar = "AC" + nivel + "-" + puntaje
                    self.enviar(mensaje_enviar, socket_cliente)
                print(tabulate(self.tabla, headers='firstrow', tablefmt='fancy_grid'))
            else:
                self.enviar("Baneado", socket_cliente)
        elif accion == "PN":
            usuario = mensaje_separado[0]
            puntaje = mensaje_separado[1]
            nivel = mensaje_separado[2]
            puntaje_total = mensaje_separado[3]
            f.archivo_informacion(usuario, nivel, puntaje_total)
            self.tabla.append([usuario, "Pasar nivel","Puntaje nivel: " + str(puntaje)])
            print(tabulate(self.tabla, headers='firstrow', tablefmt='fancy_grid'))
        elif accion == "FJ":
            usuario = mensaje_separado[0]
            puntaje_total = mensaje_separado[1]
            msg_pun = "Puntaje acumulado: "
            self.tabla.append([usuario, "Termino de partida",msg_pun + str(puntaje_total)])
            print(tabulate(self.tabla, headers='firstrow', tablefmt='fancy_grid'))
        elif accion == "IN":
            ranking = f.ranking_historico()
            for puestos in ranking:
                mensaje = puestos[0]+": "+puestos[1]+" puntos"
                self.enviar(mensaje, socket_cliente)
            self.enviar("RANKING_FIN", socket_cliente)

    def enviar(self, mensaje, socket_cliente: socket):
        msj_serializado = f.serializar_mensaje(mensaje)
        msj_encriptado = f.encriptar_mensaje(msj_serializado)
        msj_codificado = f.codificar_mensaje(msj_encriptado)
        bytes_mensaje = pickle.dumps(msj_codificado)
        socket_cliente.sendall(len(bytes_mensaje).to_bytes(4, 'big'))
        socket_cliente.sendall(bytes_mensaje)

if __name__ == '__main__':
    archivo = open("servidor.json", "r", encoding="utf-8")
    with archivo as json_ar:
        informacion = json.load(json_ar)
    host_ser= informacion["host"]
    puerto_ser = int(sys.argv[1])
    servidor = Servidor(puerto_ser, host_ser)