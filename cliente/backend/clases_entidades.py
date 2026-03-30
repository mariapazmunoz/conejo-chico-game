from PyQt6.QtCore import QObject, pyqtSignal, QTimer, Qt

import parametros as p
import backend.funciones as f

class Entidad(QObject):
    identificador = 0
    def __init__(self, x, y):
        super().__init__()
        self.id = Entidad.identificador
        Entidad.identificador += 1
        self.x = f.cambiar_tipo_coordenada_x(x)
        self.y = f.cambiar_tipo_coordenada_y(y)
        self.extra = False

    def validar_direccion(self, tecla: str):
        laberinto = self.laberinto
        canones_y_pared = ["CU","CD","CL","CR","P"]
        x = int((self.x - p.ANCHO_MENU)/p.TAMAÑO_ICONO)
        y = int(self.y/p.TAMAÑO_ICONO)
        if tecla == "W":
            if y - 1 >= 0:
                if laberinto[y-1][x] in canones_y_pared:
                    return False
            else:
                return False
        elif tecla == "A":
            if x - 1 >= 0:
                if laberinto[y][x-1] in canones_y_pared:
                    return False
            else:
                return False
        elif tecla == "D":
            if x + 1 < 16:
                if laberinto[y][x+1] in canones_y_pared:
                    return False
            else:
                return False
        elif tecla == "S":
            if y + 1 < 16:
                if laberinto[y+1][x] in canones_y_pared:
                    return False
            else:
                return False
        return True

class Conejo(Entidad):

    def __init__(self, x, y, senal_mover: pyqtSignal):
        super().__init__(x, y)
        self.w = False
        self.s = False
        self.a = False
        self.d = False
        self.tecla = None
        self.coordenada_inicial_x = f.cambiar_tipo_coordenada_x(x)
        self.coordenada_inicial_y = f.cambiar_tipo_coordenada_y(y)
        self.senal_mover = senal_mover
        self.nombre = "Conejo"
        self.tipo_mov = "C"
        self.tiempo_movimiento = 1/(p.VELOCIDAD_CONEJO)
        self.timer_movimiento = QTimer(self)
        self.timer_movimiento.setInterval(int(self.tiempo_movimiento * 1000))
        self.timer_movimiento.timeout.connect(self.mover)

    def mover(self, tecla = None):
        tecla = self.tecla
        if tecla == Qt.Key.Key_W or self.w:
            self.w = True
            if self.validar_direccion("W"):
                self.y -= p.TAMAÑO_ICONO
                self.tipo_mov = "W"
            else:
                self.w = False
                self.extra = False
        elif tecla == Qt.Key.Key_S or self.s:
            self.s = True
            if self.validar_direccion("S"):
                self.y += p.TAMAÑO_ICONO
                self.tipo_mov = "S"
            else:
                self.s = False
                self.extra = False
        elif tecla == Qt.Key.Key_A or self.a:
            self.a = True
            if self.validar_direccion("A"):
                self.x -= p.TAMAÑO_ICONO
                self.tipo_mov = "A"
            else:
                self.a = False
                self.extra = False
        elif tecla == Qt.Key.Key_D or self.d:
            self.d = True
            if self.validar_direccion("D"):
                self.x += p.TAMAÑO_ICONO
                self.tipo_mov = "D"
            else:
                self.d = False
                self.extra = False
        self.senal_mover.emit(self.id, self.tipo_mov, self.x, self.y, self.extra)

class Lobo(Entidad):

    def __init__(self, x: int, y: int, senal_mover: pyqtSignal, tipo = None, velocidad = None):

        super().__init__(x, y)
        self.tipo = tipo
        self.tipo_mov = "LVW"
        self.senal_mover = senal_mover
        if velocidad is None:
            velocidad = p.VELOCIDAD_LOBO
        self.tiempo_movimiento = 1/velocidad
        self.timer_movimiento = QTimer(self)
        self.timer_movimiento.setInterval(int(self.tiempo_movimiento * 1000))
        self.timer_movimiento.timeout.connect(self.mover)
        self.caer_en_bomba = True
        self.nombre = "Lobo"
        self.x = f.cambiar_tipo_coordenada_x(x)
        self.y = f.cambiar_tipo_coordenada_y(y)
        self.w = True
        self.a = True
        self.extra = True

    def mover(self):
        if self.tipo == "LV":
            if self.validar_direccion("W") and self.w:
                self.y -= p.TAMAÑO_ICONO
                self.tipo_mov = "LVW"
            elif self.validar_direccion("S"):
                self.y += p.TAMAÑO_ICONO
                self.w = False
                self.tipo_mov = "LVS"
            else:
                self.w = True
        elif self.tipo == "LH":
            if self.validar_direccion("A") and self.a:
                self.x -= p.TAMAÑO_ICONO
                self.tipo_mov = "LHA"
            elif self.validar_direccion("D"):
                self.x += p.TAMAÑO_ICONO
                self.a = False
                self.tipo_mov = "LHD"
            else:
                self.a = True
        self.senal_mover.emit(self.id, self.tipo_mov, self.x, self.y, self.extra)

class Zanahoria(Entidad):

    def __init__(self, x: int, y: int, senal_mover: pyqtSignal, tipo = None):

        super().__init__(x, y)
        self.tipo = tipo
        self.tipo_mov = tipo
        self.senal_mover = senal_mover
        self.tiempo_movimiento = 1/p.VELOCIDAD_ZANAHORIA
        self.timer_movimiento = QTimer(self)
        self.timer_movimiento.setInterval(int(self.tiempo_movimiento * 1000))
        self.timer_movimiento.timeout.connect(self.mover)
        self.x = f.cambiar_tipo_coordenada_x(x)
        self.y = f.cambiar_tipo_coordenada_y(y)
        self.coordenada_inicial_x = self.x
        self.coordenada_inicial_y = self.y
        self.extra = False
        self.coordenada_x = self.x
        self.coordenada_y = self.y
        self.nombre = "Zanahoria"

    def mover(self):
        if  self.tipo == "CU":
            if self.validar_direccion("W"):
                self.y -= p.TAMAÑO_ICONO
            else:
                self.y = self.coordenada_y
        elif self.tipo == "CD":
            if self.validar_direccion("S"):
                self.y += p.TAMAÑO_ICONO
            else:
                self.y = self.coordenada_y
        elif self.tipo == "CL":
            if self.validar_direccion("A"):
                self.x -= p.TAMAÑO_ICONO
            else:
                self.x = self.coordenada_x
        elif self.tipo == "CR":
            if self.validar_direccion("D"):
                self.x += p.TAMAÑO_ICONO
            else:
                self.x = self.coordenada_x
        self.senal_mover.emit(self.id, self.tipo, int(self.x), int(self.y), self.extra)

class Bomba(Entidad):

    senal_poner_bomba = pyqtSignal(int, int, str)

    def __init__(self, x: int, y: int, senal_poner_bomba: pyqtSignal,  tipo = None):

        super().__init__(x, y)
        self.tipo = tipo
        self.tipo_mov = tipo
        self.senal_poner_bomba = senal_poner_bomba
        self.timer_bomba = QTimer()
        self.timer_bomba.setInterval(p.TIEMPO_BOMBA * 1000)
        self.timer_bomba.setSingleShot(True)
        self.x = f.cambiar_tipo_coordenada_x(x)
        self.y = f.cambiar_tipo_coordenada_y(y)
        self.nombre = "Bomba"
        self.bombas_activas = []

    def validar_direccion(self, indice: int, tecla: str):
        x = int((self.x - p.ANCHO_MENU)/p.TAMAÑO_ICONO)
        y = int(self.y/p.TAMAÑO_ICONO)
        canones_y_pared = ["CU","CD","CL","CR", "P"]
        if tecla == "W":
            if y - indice >= 0:
                if self.laberinto[y-indice][x] in canones_y_pared:
                    return False
            else:
                return False
        elif tecla == "A":
            if x - indice >= 0:
                if self.laberinto[y][x-indice] in canones_y_pared:
                    return False
            else:
                return False
        elif tecla == "D":
            if x + indice < 16:
                if self.laberinto[y][x+indice] in canones_y_pared:
                    return False
            else:
                return False
        elif tecla == "S":
            if y + indice < 16:
                if self.laberinto[y+indice][x] in canones_y_pared:
                    return False
            else:
                return False
        return True

    def activar_poder(self):
        x = int((self.x - p.ANCHO_MENU)/p.TAMAÑO_ICONO)
        y = int(self.y/p.TAMAÑO_ICONO)
        parar_w = True
        parar_a = True
        parar_d = True
        parar_s = True
        for i in range(p.ANCHO_LABERINTO):
            if self.validar_direccion(i, "W") and parar_w:
                self.bombas_activas.append([x, y - i, self.tipo])
            else:
                parar_w = False
            if self.validar_direccion(i, "A") and parar_a:
                self.bombas_activas.append([x - i, y, self.tipo])
            else:
                parar_a = False
            if self.validar_direccion(i, "D") and parar_d:
                self.bombas_activas.append([x + i, y, self.tipo])
            else:
                parar_d = False
            if self.validar_direccion(i, "S") and parar_s:
                self.bombas_activas.append([x, y + i, self.tipo])
            else:
                parar_s = False
        lista_sin_duplicar = []
        for posicion in self.bombas_activas:
            if posicion not in lista_sin_duplicar:
                lista_sin_duplicar.append(posicion)
        self.bombas_activas = lista_sin_duplicar
        for caracteristicas in self.bombas_activas:
            x = caracteristicas[0]
            y = caracteristicas[1]
            tipo = caracteristicas[2]
            self.senal_poner_bomba.emit(x, y, tipo)