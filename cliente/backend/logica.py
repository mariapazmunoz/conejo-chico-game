import socket
import pickle
import threading

from PyQt6.QtCore import QObject, pyqtSignal, QTimer, Qt

from backend.clases_entidades import Entidad, Conejo, Lobo, Zanahoria, Bomba
import parametros as p
import backend.funciones as f
import backend.funciones_conexion as c

class Controlador(QObject):

    senal_actualizar_tiempo = pyqtSignal(int)
    senal_actualizar_vida = pyqtSignal(int)
    senal_actualizar_nivel = pyqtSignal(int)
    senal_actualizar_puntaje = pyqtSignal(float)
    senal_validacion_formato = pyqtSignal(bool)
    senal_laberinto = pyqtSignal(list)
    senal_mover_entidad = pyqtSignal(int, str, int, int, bool)
    senal_esconder_entidad = pyqtSignal(int)
    senal_victoria = pyqtSignal(str, float)
    senal_derrota = pyqtSignal(str, float)
    senal_villanos = pyqtSignal(list)
    senal_inventario = pyqtSignal(list)
    senal_mostrar_bombas = pyqtSignal(int, int, str)
    senal_esconder_bomba = pyqtSignal(int, int)
    senal_mensaje_del_servidor = pyqtSignal()
    senal_ranking = pyqtSignal(list)
    senal_no_hay_servidor = pyqtSignal()
    senal_hay_entidades = pyqtSignal()
    senal_reproducir_item = pyqtSignal()
    senal_reproducir_explosion = pyqtSignal()
    senal_reproducir_vida = pyqtSignal()

    def __init__(self, host: str, port: int):
        super().__init__()
        self.thread = None
        self.conectado = False
        self.port = port
        self.host = host
        self.socket_cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.ranking = []
        self.no_hay_servidor = False
        try:
            self.socket_cliente.connect((self.host, self.port))
            self.conectado = True
            thread = threading.Thread(target = self.recibir_mensaje, daemon = True)
            thread.start()
        except EOFError:
            self.salir()
        except ConnectionRefusedError:
            self.no_hay_servidor = True
            self.salir()
        # Nivel
        self.nivel = 1
        # Vidas
        self.vidas = p.CANTIDAD_VIDAS
        # Puntaje
        self.puntaje_total = float(0)
        self.puntaje_nivel = float(0)
        # Segundos
        self.segundos = p.DURACION_NIVEL_INICIAL * p.PONDERADOR_LABERINTO_1
        # Laberintos
        self.laberinto_1 = []
        self.laberinto_2 = []
        self.laberinto_3 = []
        with open("frontend/assets/laberintos/tablero_1.txt", "r", encoding="utf-8") as laberinto:
            for linea in laberinto.readlines():
                linea = linea.strip()
                self.laberinto_1.append(linea.split(","))
        with open("frontend/assets/laberintos/tablero_2.txt", "r", encoding="utf-8") as laberinto:
            for linea in laberinto.readlines():
                linea = linea.strip()
                self.laberinto_2.append(linea.split(","))
        with open("frontend/assets/laberintos/tablero_3.txt", "r", encoding="utf-8") as laberinto:
            for linea in laberinto.readlines():
                linea = linea.strip()
                self.laberinto_3.append(linea.split(","))
        self.laberinto = self.laberinto_1
        # Extras
        self.inventario = []
        self.cantidad_lobos = 0
        self.tomar_elemento = False
        self.cheatcode_2 = False
        self.lista_clicks = []
        self.tiempo_pausado = False
        self.bombas_activas = []
        self.entidades = []
        self.villanos = []
        self.bombas = []
        self.paredes = []
        self.canones = []
        self.coordenada_entrada = []
        self.coordenada_salida = []
        self.posicion_x_tecla = []
        self.posicion_y_tecla = []
        self.conejo = []
        self.usuario = ""
        self.usuario_permitido = False
        # Timers para el tiempo y "colisiones"
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.actualizar_tiempo)
        self.a = QTimer(self)
        self.a.setInterval(10)
        self.a.timeout.connect(self.entidades_juntas)

    def recibir_mensaje(self):
        while self.conectado:
            try:
                largo = int.from_bytes(c.recibir_bytes(4, self.socket_cliente), 'big')
                mensaje = pickle.loads(c.recibir_bytes(largo, self.socket_cliente))
                mensaje_listo = c.desencriptar(mensaje)
                self.manejar_mensaje(mensaje_listo)
            except EOFError:
                self.salir()
                self.senal_mensaje_del_servidor.emit()
            except OSError:
                self.salir()

    def manejar_mensaje(self, mensaje_listo):
        accion = mensaje_listo[:2]
        mensaje = mensaje_listo[2:]
        mensaje_separado = mensaje.split("-")
        if mensaje_listo == "Permitido":
            self.senal_validacion_formato.emit(True)
        elif mensaje_listo == "Baneado":
            self.senal_validacion_formato.emit(False)
        elif accion == "AC":
            self.nivel = int(mensaje_separado[0]) + 1
            self.vidas = max(1, p.CANTIDAD_VIDAS - self.nivel + 1)
            self.puntaje_total = float(mensaje_separado[1])
        elif mensaje_listo == "RANKING_FIN":
            self.senal_ranking.emit(self.ranking)
        else:
            self.ranking.append(mensaje_listo)

    def pedir_ranking(self):
        c.mandar_mensaje(self.socket_cliente, "INicio")

    def salir(self):
        self.socket_cliente.close()
        self.conectado = False

    def mostrar_laberinto(self):
        if self.nivel == 1:
            self.laberinto = self.laberinto_1
        elif self.nivel == 2:
            self.laberinto = self.laberinto_2
        elif self.nivel == 3:
            self.laberinto = self.laberinto_3
        self.senal_laberinto.emit(self.laberinto)

    def empezar_nivel(self):
        self.bombas_activas = []
        self.entidades = []
        self.villanos = []
        self.bombas = []
        self.paredes = []
        self.canones = []
        self.mostrar_laberinto()
        Entidad.identificador = 0
        f.definir_segundos(self, self.nivel)
        self.identificar_entidad()
        self.a.start()
        self.senal_actualizar_puntaje.emit(self.puntaje_total)
        self.senal_actualizar_vida.emit(self.vidas)
        self.senal_actualizar_tiempo.emit(self.segundos)

    def actualizar_tiempo(self):
        if self.segundos > 0:
            self.segundos -= 1
        elif self.segundos == 0:
            self.actualizar_vida()
            self.empezar_nivel()
        self.senal_actualizar_tiempo.emit(self.segundos)

    def pausar_tiempo(self):
        if self.timer.isActive():
            self.timer.stop()
            self.tiempo_pausado = True
            for entidades in self.entidades:
                if entidades.nombre != "Bomba":
                    entidades.timer_movimiento.stop()
        else:
            self.timer.start()
            self.tiempo_pausado = False
            for entidades in self.entidades:
                if entidades.nombre != "Bomba":
                    entidades.timer_movimiento.start()

    def actualizar_nivel(self):
        if self.nivel < 3:
            self.nivel += 1
            self.cantidad_lobos = 0
        self.senal_actualizar_nivel.emit(self.nivel)

    def actualizar_vida(self):
        if self.vidas > 0 and not self.cheatcode_2:
            self.vidas -= 1
            self.senal_reproducir_vida.emit()
            self.conejo.x = self.coordenada_entrada[0]
            self.conejo.y = self.coordenada_entrada[1]
            for lobo in self.entidades:
                if lobo.nombre == "Lobo":
                    lobo.caer_en_bomba = True
                    lobo.timer_movimiento.stop()
                    tiempo = int(lobo.tiempo_movimiento*1000)
                    lobo.timer_movimiento.setInterval(tiempo)
                    lobo.timer_movimiento.start()
        if self.vidas == 0:
            info = "FJ" + self.usuario + "-" + str(self.puntaje_total)
            c.mandar_mensaje(self.socket_cliente, info)
            self.senal_derrota.emit(self.usuario, self.puntaje_total)
        self.senal_actualizar_vida.emit(self.vidas)

    def pasar_nivel(self):
        if self.nivel == 3:
            self.puntaje_total += self.puntaje_nivel
            self.senal_victoria.emit(self.usuario, round(self.puntaje_total, 2))
            primera_mitad = "PN" + self.usuario + "-" + str(self.puntaje_nivel)
            segunda_mitad = "-" + str(self.nivel) + "-" + str(round(self.puntaje_total, 2))
            info = primera_mitad+segunda_mitad
            c.mandar_mensaje(self.socket_cliente, info)
            info_2 = "FJ" + self.usuario + "-" + str(self.puntaje_total)
            c.mandar_mensaje(self.socket_cliente, info_2)
            self.a.stop()
            self.timer.stop()
        else:
            if self.cheatcode_2:
                self.puntaje_total += self.puntaje_nivel
                self.senal_actualizar_puntaje.emit(self.puntaje_total)
                self.timer.start()
                self.cheatcode_2 = False
            else:
                f.calcular_puntaje(self)
            primera_mitad = "PN" + self.usuario + "-" + str(self.puntaje_nivel)
            segunda_mitad = "-" + str(self.nivel) + "-" + str(round(self.puntaje_total, 2))
            info = primera_mitad + segunda_mitad
            c.mandar_mensaje(self.socket_cliente, info)
            self.actualizar_nivel()
            self.empezar_nivel()

    def validacion_formato(self, nombre: str):
        if self.no_hay_servidor:
            self.senal_no_hay_servidor.emit()
        else:
            no_hay_digitos = False
            no_hay_mayus = False
            if 3 <= len(nombre) <= 16 and nombre.isalnum():
                for caracter in nombre:
                    if caracter.isdigit():
                        no_hay_digitos = True
                        for caracter in nombre:
                            if caracter.isupper():
                                no_hay_mayus = True
                if no_hay_digitos and no_hay_mayus:
                    self.usuario = nombre
                    nombre = "CO"+nombre
                    c.mandar_mensaje(self.socket_cliente, nombre)
                else:
                    return self.senal_validacion_formato.emit(False)
            else:
                return self.senal_validacion_formato.emit(False)

    def identificar_entidad(self, tecla=None):
        lobos = ["LV","LH"]
        canones = ["CU","CD","CL","CR"]
        bombas = ["BC","BM"]
        no_entidades = ["-", "P", "E", "S"]
        for fila in range(p.LARGO_LABERINTO):
            for colum in range(p.ANCHO_LABERINTO):
                tipo = self.laberinto[fila][colum]
                if tipo not in no_entidades:
                    if tipo == "C":
                        entidad = Conejo(colum, fila, self.senal_mover_entidad)
                        self.conejo = entidad
                    elif tipo in lobos:
                        entidad = Lobo(colum, fila, self.senal_mover_entidad, tipo, f.definir_velocidad_lobo(self.nivel))
                        self.villanos.append(entidad)
                    elif tipo in canones:
                        self.canones.append([colum, fila])
                        if tipo == "CU":
                            entidad = Zanahoria(colum, fila - 1, self.senal_mover_entidad, tipo)
                        elif tipo == "CD":
                            entidad = Zanahoria(colum, fila + 1, self.senal_mover_entidad, tipo)
                        elif tipo == "CL":
                            entidad = Zanahoria(colum - 1, fila, self.senal_mover_entidad, tipo)
                        elif tipo == "CR":
                            entidad = Zanahoria(colum + 1, fila, self.senal_mover_entidad, tipo)
                        self.villanos.append(entidad)
                    elif tipo in bombas:
                        entidad = Bomba(colum, fila, self.senal_mostrar_bombas, tipo)
                        self.bombas.append(entidad)
                    entidad.laberinto = self.laberinto
                    if entidad.nombre != "Bomba":
                        entidad.timer_movimiento.start()
                        mov = entidad.tipo_mov
                        extra = entidad.extra
                        self.senal_mover_entidad.emit(entidad.id, mov, entidad.x, entidad.y, extra)
                    self.entidades.append(entidad)
                else:
                    cor_x = f.cambiar_tipo_coordenada_x(colum)
                    cor_y = f.cambiar_tipo_coordenada_y(fila)
                    if tipo == "E":
                        self.coordenada_entrada = [cor_x, cor_y]
                    elif tipo == "S":
                        self.coordenada_salida = [cor_x, cor_y]
                    elif tipo == "P":
                        self.paredes.append([colum, fila])

    def tecla(self, tecla):
        if tecla == Qt.Key.Key_P:
            self.pausar_tiempo()
        elif tecla == Qt.Key.Key_G:
            self.tomar_elemento = True
            self.posicion_x_tecla = self.conejo.x
            self.posicion_y_tecla = self.conejo.y
        else:
            self.conejo.tecla = tecla

    def entidades_juntas(self, tecla=None):
        if self.entidades:
            for entidad in self.entidades:
                if self.timer.isActive() or self.cheatcode_2:
                    if entidad.nombre == "Conejo":
                        if entidad.x == self.coordenada_salida[0]:
                            if entidad.y == self.coordenada_salida[1]:
                                self.pasar_nivel()
                    elif entidad.nombre == "Bomba":
                        if entidad.x == self.conejo.x and entidad.y == self.conejo.y:
                            if self.tomar_elemento and self.posicion_x_tecla == entidad.x:
                                if self.posicion_y_tecla == entidad.y:
                                    self.senal_esconder_entidad.emit(entidad.id)
                                    self.inventario.append(entidad)
                                    index = self.entidades.index(entidad)
                                    self.entidades.pop(index)
                                    self.tomar_elemento = False
                                    self.senal_reproducir_item.emit()
                                    self.senal_inventario.emit(self.inventario)
                    elif entidad.nombre == "Lobo" and entidad.caer_en_bomba:
                        f.efecto_poder(self, entidad)
                        if entidad.x == self.conejo.x and entidad.y == self.conejo.y:
                            self.actualizar_vida()
                    else:
                        if entidad.x == self.conejo.x and entidad.y == self.conejo.y:
                            self.actualizar_vida()

    def clicks(self, x: int, y: int, inv: bool, tipo: str):
        click = [x, y, inv, tipo]
        seguir = True
        self.lista_clicks.append(click)
        if len(self.lista_clicks) == 2 and not self.tiempo_pausado:
            if self.lista_clicks[0][2] and not self.lista_clicks[1][2]:
                x = self.lista_clicks[1][0]
                y = self.lista_clicks[1][1]
                for entidad in self.entidades:
                    if entidad.x <= x <= entidad.x + p.TAMAÑO_ICONO:
                        if entidad.y <= y <= entidad.y + p.TAMAÑO_ICONO:
                            seguir = False
                            self.senal_hay_entidades.emit()
                if f.poner_bomba(self.canones, x, y):
                    seguir = False
                if f.poner_bomba(self.paredes, x, y):
                    seguir = False
            else:
                seguir = False
            if seguir:
                tipo_bomba = self.lista_clicks[0][3]
                self.usar_poder(x, y, tipo_bomba)
            self.lista_clicks.pop(0)

    def usar_poder(self, x: int, y: int, tipo_bomba: str):
        for bombas in self.inventario:
            if bombas.tipo == tipo_bomba:
                index = self.inventario.index(bombas)
        label = self.inventario[index]
        label.x = x
        label.y = y
        label.laberinto = self.laberinto
        self.bombas_activas.append(label)
        label.activar_poder()
        if tipo_bomba == "BM":
            self.senal_reproducir_explosion.emit()
        label.senal_poner_bomba.connect(self.senal_mostrar_bombas)
        self.inventario.pop(index)
        self.senal_inventario.emit(self.inventario)
        label.timer_bomba.start()
        label.timer_bomba.timeout.connect(lambda: self.eliminar_poder_mapa(label))
        label.senal_poner_bomba.disconnect(self.senal_mostrar_bombas)

    def eliminar_poder_mapa(self, bomba):
        for bombas in bomba.bombas_activas:
            self.senal_esconder_bomba.emit(bombas[0], bombas[1])

    def cheatcode(self):
        id_villano = []
        for villanos in self.villanos:
            id_villano.append(villanos.id)
            index = self.entidades.index(villanos)
            self.entidades.pop(index)
        self.senal_villanos.emit(id_villano)

    def cheatcode2(self):
        self.puntaje_nivel = float(p.PUNTAJE_INF)
        self.timer.stop()
        self.cheatcode_2 = True