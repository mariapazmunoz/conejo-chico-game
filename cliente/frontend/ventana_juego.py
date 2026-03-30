import os

from os.path import join
from PyQt6.QtCore import Qt, pyqtSignal, QUrl
from PyQt6.QtWidgets import QMainWindow, QLabel, QPushButton, QWidget, QMessageBox, QVBoxLayout
from PyQt6.QtGui import QPixmap, QFont, QMouseEvent
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput

import parametros as p

class IconoClickeable(QLabel):

    senal_click = pyqtSignal(int, int, bool, str)

    def __init__(self, tipo: str):
        super().__init__()
        self.tipo = tipo

    def mousePressEvent(self, evento: QMouseEvent):
        self.senal_click.emit(self.pos().x(), self.pos().y(), True, self.tipo)

class Ventana_Juego(QMainWindow):

    senal_iniciar_juego = pyqtSignal()
    senal_fin = pyqtSignal()
    senal_datos = pyqtSignal(str, str, float)
    senal_finalizar_juego = pyqtSignal()
    senal_tecla_mover = pyqtSignal(int)
    senal_cheatcode_1 = pyqtSignal()
    senal_cheatcode_2 = pyqtSignal()
    senal_pausar_tiempo = pyqtSignal()
    senal_click = pyqtSignal(int, int, bool, str)

    def __init__(self):
        super().__init__()
        self.init_gui()

    def init_gui(self):

        self.setStyleSheet("background: #FFEBF2;")

        #Texto Tiempo
        self.label1 = QLabel("Tiempo:",self)
        self.label1.move(40, 30)
        self.label1.setStyleSheet("color: #ea899a;")
        font = QFont()
        font.setPointSize(25)
        font.setBold(True)
        self.label1.setFont(font)
        self.label1.resize(self.label1.sizeHint())
        # Texto Vidas restantes
        self.label2 = QLabel('Vida restantes:', self)
        self.label2.move(40, 70)
        self.label2.setStyleSheet("color: #ea899a;")
        self.label2.setFont(font)
        self.label2.resize(self.label2.sizeHint())
        # Texto Vidas restantes
        self.label3 = QLabel('Puntaje actual:', self)
        self.label3.move(40, 110)
        self.label3.setStyleSheet("color: #ea899a;")
        self.label3.setFont(font)
        self.label3.resize(self.label3.sizeHint())
        # Boton Salir
        self.boton1 = QPushButton('Salir', self)
        self.boton1.move(40, 170)
        es = "background-color: #ea899a ;color: white; border: 2px solid purple; border-radius:15px"
        self.boton1.setStyleSheet(es)
        self.boton1.clicked.connect(self.finalizar_juego)
        # Boton Pausa
        self.boton2 = QPushButton('Pausa', self)
        self.boton2.move(200, 170)
        es = "background-color: #ea899a ;color: white; border: 2px solid purple; border-radius:15px"
        self.boton2.setStyleSheet(es)
        self.boton2.clicked.connect(self.senal_pausar_tiempo)
        # Sección Inventario
        self.salon = QLabel("Inventario", self)
        self.salon.move(110, 220)
        self.salon.setStyleSheet("color: #ea899a;")
        self.salon.setFont(font)
        self.salon.resize(self.salon.sizeHint())
        self.inventario_w = QWidget(self)
        self.inventario_w.setGeometry(25, 260, 300, 400)
        self.inventario_w.setStyleSheet("background-color: #ea899a; border-radius: 15px")
        self.inventario_w.show()

        self.alerta = QMessageBox()
        self.alerta.setWindowTitle("Información")
        self.alerta.setText("Se desconecto el servidor de manera repentina")
        self.alerta_2 = QMessageBox()
        self.alerta_2.setWindowTitle("Información")
        self.alerta_2.setText("La casilla seleccionada está ocupada")

        self.labels_iconos = {}
        self.pixmaps_iconos = {
            "P": QPixmap(join("frontend","assets","sprites","bloque_pared.jpeg")),
            "-": QPixmap(join("frontend","assets","sprites","bloque_fondo.jpeg")),
            "E": QPixmap(join("frontend","assets","sprites","bloque_fondo.jpeg")),
            "S": QPixmap(join("frontend","assets","sprites","bloque_fondo.jpeg")),
            "CU": QPixmap(join("frontend","assets","sprites","canon_arriba.png")),
            "CD": QPixmap(join("frontend","assets","sprites","canon_abajo.png")),
            "CR": QPixmap(join("frontend","assets","sprites","canon_derecha.png")),
            "CL": QPixmap(join("frontend","assets","sprites","canon_izquierda.png")),
            "LH": QPixmap(join("frontend","assets","sprites","lobo_horizontal_derecha_1.png")),
            "LV": QPixmap(join("frontend","assets","sprites","lobo_vertical_arriba_1.png")),
            "BM": QPixmap(join("frontend","assets","sprites","manzana_burbuja.png")),
            "BC": QPixmap(join("frontend","assets","sprites","congelacion_burbuja.png")),
            "C": QPixmap(join("frontend","assets","sprites","conejo.png")) }

        self.pixmaps_entidades = {
            "C": [QPixmap(join("frontend","assets","sprites","conejo.png"))],
            "W": [QPixmap(join("frontend","assets","sprites","conejo_arriba_1.png")), 
                  QPixmap(join("frontend","assets","sprites","conejo_arriba_2.png")),
                  QPixmap(join("frontend","assets","sprites","conejo_arriba_3.png"))],
            "S": [QPixmap(join("frontend","assets","sprites","conejo_abajo_1.png")), 
                  QPixmap(join("frontend","assets","sprites","conejo_abajo_2.png")),
                  QPixmap(join("frontend","assets","sprites","conejo_abajo_3.png"))],
            "A": [QPixmap(join("frontend","assets","sprites","conejo_izquierda_1.png")),
                  QPixmap(join("frontend","assets","sprites","conejo_izquierda_2.png")),
                  QPixmap(join("frontend","assets","sprites","conejo_izquierda_3.png"))],
            "D": [QPixmap(join("frontend","assets","sprites","conejo_derecha_1.png")), 
                  QPixmap(join("frontend","assets","sprites","conejo_derecha_2.png")),
                  QPixmap(join("frontend","assets","sprites","conejo_derechaa_3.png"))],
            "LVS": [QPixmap(join("frontend","assets","sprites","lobo_vertical_abajo_1.png")), 
                    QPixmap(join("frontend","assets","sprites","lobo_vertical_abajo_2.png")),
                    QPixmap(join("frontend","assets","sprites","lobo_vertical_abajo_3.png"))],
            "LVW": [QPixmap(join("frontend","assets","sprites","lobo_vertical_arriba_1.png")), 
                    QPixmap(join("frontend","assets","sprites","lobo_vertical_arriba_2.png")),
                    QPixmap(join("frontend","assets","sprites","lobo_vertical_arriba_3.png"))],
            "LHA": [QPixmap(join("frontend","assets","sprites","lobo_horizontal_izquierda_1.png")), 
                    QPixmap(join("frontend","assets","sprites","lobo_horizontal_izquierda_2.png")),
                    QPixmap(join("frontend","assets","sprites","lobo_horizontal_izquierda_3.png"))],
            "LHD": [QPixmap(join("frontend","assets","sprites","lobo_horizontal_derecha_1.png")), 
                    QPixmap(join("frontend","assets","sprites","lobo_horizontal_derecha_2.png")),
                    QPixmap(join("frontend","assets","sprites","lobo_horizontal_derecha_3.png"))],
            "CU": [QPixmap(join("frontend","assets","sprites","zanahoria_arriba.png"))],
            "CD": [QPixmap(join("frontend","assets","sprites","zanahoria_abajo.png"))],
            "CL": [QPixmap(join("frontend","assets","sprites","zanahoria_izquierda.png"))],
            "CR": [QPixmap(join("frontend","assets","sprites","zanahoria_derecha.png"))]
                               }

        self.labels_inventario: {}
        self.pixmaps_inventario = {
            "BM": QPixmap(join("frontend","assets","sprites","manzana.png")),
            "BC": QPixmap(join("frontend","assets","sprites","congelacion.png"))}

        self.labels_bombas = {}
        self.pixmaps_bombas = {"BM":QPixmap(join("frontend","assets","sprites","explosion.png")),
                               "BC": QPixmap(join("frontend","assets","sprites","congelacion.png"))}

        self.teclas = []
        self.inventario_w = QWidget(self)

        self.audio_ganador = QMediaPlayer(self)
        self.audio_ganador.setAudioOutput(QAudioOutput(self))
        url = QUrl.fromLocalFile(join("frontend", "assets", "sonidos", "victoria.mp3"))
        self.audio_ganador.setSource(url)
        self.audio_perdedor = QMediaPlayer(self)
        self.audio_perdedor.setAudioOutput(QAudioOutput(self))
        url = QUrl.fromLocalFile(join("frontend", "assets", "sonidos", "derrota.mp3"))
        self.audio_perdedor.setSource(url)
        self.audio_item = QMediaPlayer(self)
        self.audio_item.setAudioOutput(QAudioOutput(self))
        url = QUrl.fromLocalFile(join("frontend", "assets", "sonidos", "item.mp3"))
        self.audio_item.setSource(url)
        self.audio_explosion = QMediaPlayer(self)
        self.audio_explosion.setAudioOutput(QAudioOutput(self))
        url = QUrl.fromLocalFile(join("frontend", "assets", "sonidos", "explosion.mp3"))
        self.audio_explosion.setSource(url)
        self.audio_vida = QMediaPlayer(self)
        self.audio_vida.setAudioOutput(QAudioOutput(self))
        url = QUrl.fromLocalFile(join("frontend", "assets", "sonidos", "vida.mp3"))
        self.audio_vida.setSource(url)

        alto = 16 * p.TAMAÑO_ICONO
        ancho = 16 * p.TAMAÑO_ICONO + p.ANCHO_MENU
        self.setMaximumHeight(alto)
        self.setMaximumWidth(ancho)
        self.setMinimumHeight(alto)
        self.setMinimumWidth(ancho)
        self.setWindowTitle("DCConejoChico")
        self.move(200, 80)

    def mousePressEvent(self, evento: QMouseEvent):
        x = evento.pos().x()
        y = evento.pos().y()
        if x >= p.ANCHO_MENU:
            if evento.button() == Qt.MouseButton.LeftButton:
                self.senal_click.emit(x, y, False, "No")

    def mostrar_pantalla(self):
        self.show()

    def ganar_juego(self, usuario, puntaje):
        self.hide()
        self.audio_ganador.play()
        self.senal_datos.emit("Ganaste!",usuario, puntaje)
        self.senal_fin.emit()

    def perder_juego(self, usuario, puntaje):
        self.hide()
        self.audio_perdedor.play()
        self.senal_datos.emit("Perdiste:(", usuario, puntaje)
        self.senal_fin.emit()

    def finalizar_juego(self):
        self.senal_finalizar_juego.emit()
        self.close()

    def desconexion_servidor(self):
        self.alerta.exec()
        self.close()

    def actualizar_vida(self, vidas: int):
        texto = "Vidas restantes: " + str(vidas)
        self.label2.setText(texto)
        self.label2.resize(self.label2.sizeHint())

    def actualizar_tiempo(self, segundos: int):
        texto = "Tiempo: " + str(segundos)+" segundos"
        self.label1.setText(texto)
        self.label1.resize(self.label1.sizeHint())

    def actualizar_puntaje(self, puntaje: float):
        texto = "Puntaje actual: " +str(puntaje)
        self.label3.setText(texto)
        self.label3.resize(self.label3.sizeHint())

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_K:
            self.teclas.append("K")
        elif event.key() == Qt.Key.Key_I:
            self.teclas.append("I")
        elif event.key() == Qt.Key.Key_L:
            self.teclas.append("L")
            if self.teclas[-3:] == ["K","I","L"]:
                self.senal_cheatcode_1.emit()
                self.teclas = []
        elif event.key() == Qt.Key.Key_N:
            self.teclas.append("N")
        elif event.key() == Qt.Key.Key_F:
            self.teclas.append("F")
            if self.teclas[-3:] == ["I","N","F"]:
                self.senal_cheatcode_2.emit()
                self.teclas = []
        self.senal_tecla_mover.emit(event.key())

    def mostrar_laberinto(self, laberinto: list):
        entidades = ["C","LH","LV","CU","CD","CL","CR","BM","BC"]
        for fila in range(p.LARGO_LABERINTO):
            for colum in range(p.ANCHO_LABERINTO):
                tipo = laberinto[fila][colum]
                casilla = QLabel(self)
                if laberinto[fila][colum] in entidades:
                    tipo = "-"
                casilla.setPixmap(self.pixmaps_iconos[tipo])
                t = p.TAMAÑO_ICONO
                casilla.setGeometry(p.ANCHO_MENU + colum*t, fila*t, t, t)
                casilla.setScaledContents(True)
                casilla.show()
        self.mostrar_entidades(laberinto, entidades)

    def mostrar_entidades(self, laberinto: list, entidades: list):
        a = 0
        zanahoria = ["CU","CD","CL","CR"]
        for fila in range(p.LARGO_LABERINTO):
            for colum in range(p.ANCHO_LABERINTO):
                tipo = laberinto[fila][colum]
                casilla_z = QLabel(self)
                casilla = QLabel(self)
                if tipo in entidades:
                    casilla.setStyleSheet("background: transparent;")
                    casilla.setPixmap(self.pixmaps_iconos[tipo])
                    t = p.TAMAÑO_ICONO
                    casilla.setGeometry(p.ANCHO_MENU + colum*t, fila*t, t, t)
                    casilla.setScaledContents(True)
                    casilla.show()
                    self.labels_iconos[a] = casilla
                    a += 1
                if tipo in zanahoria:
                    casilla_z.setStyleSheet("background: transparent;")
                    casilla_z.setPixmap(self.pixmaps_iconos[tipo])
                    t = p.TAMAÑO_ICONO
                    casilla_z.setGeometry(p.ANCHO_MENU + colum*t, fila*t, t, t)
                    casilla_z.setScaledContents(True)
                    casilla_z.show()

    def mover_entidad(self, id_icono: int, tipo: str, x: int, y: int, extra: bool):
        label = self.labels_iconos[id_icono]
        sprite = self.pixmaps_entidades[tipo][0]
        if extra:
            self.pixmaps_entidades[tipo].append(sprite)
            self.pixmaps_entidades[tipo].pop(0)
        label.setPixmap(sprite)
        label.move(int(x), int(y))

    def esconder_entidad(self, id_icono: int):
        label = self.labels_iconos[id_icono]
        label.hide()

    def esconder_bombas(self, x: int, y: int):
        bomba = str(x)+", "+str(y)
        label = self.labels_bombas[bomba]
        label.hide()

    def mostrar(self, x: int, y: int, tipo: str):
        label = QLabel(self)
        label.setStyleSheet("background: transparent;")
        label.setPixmap(self.pixmaps_bombas[tipo])
        t = p.TAMAÑO_ICONO
        label.setGeometry(p.ANCHO_MENU + x*t, y*t, t, t)
        label.setScaledContents(True)
        label.show()
        bomba = str(x)+", "+str(y)
        self.labels_bombas[bomba] = label

    def cheatcode(self, id_villanos):
        for id_propio in id_villanos:
            label = self.labels_iconos[id_propio]
            label.hide()

    def inventario(self, inventario: list):
        self.inventario_w = QWidget(self)
        self.inventario_w.setGeometry(25, 260, 300, 400)
        self.inventario_w.setStyleSheet("background-color: #ea899a; border-radius: 15px")
        self.inventario_w.show()
        layout = QVBoxLayout()
        for items in inventario:
            label = IconoClickeable(items.tipo)
            label.senal_click.connect(self.enviar_tipo)
            if items.tipo == "BM":
                label.setPixmap(self.pixmaps_inventario["BM"])
            else:
                label.setPixmap(self.pixmaps_inventario["BC"])
            label.setFixedSize(60, 60)
            label.setScaledContents(True)
            layout.addWidget(label)
            layout.setAlignment(label, Qt.AlignmentFlag.AlignHCenter)
        self.inventario_w.setLayout(layout)

    def enviar_tipo(self, x: int, y: int, si: bool, tipo: str):
        self.senal_click.emit(x, y, si, tipo)

    def reproducir_item(self):
        self.audio_item.play()

    def reproducir_explosion(self):
        self.audio_explosion.play()

    def reproducir_vida(self):
        self.audio_vida.play()

    def casilla_ocupada(self):
        self.alerta_2.exec()

class Ventana_Final(QMainWindow):

    senal_finalizar_juego = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.init_gui()

    def init_gui(self):

        self.setStyleSheet("background: #FFEBF2;")
        self.setWindowTitle("Fin del juego")
        self.move(200, 80)
        ruta = os.path.join("frontend","assets","sprites","logo.png")
        logo = QPixmap(ruta)
        self.logo = QLabel(self)
        self.logo.setPixmap(logo)
        self.logo.setGeometry(260, 80, 550, 100)
        self.logo.setScaledContents(True)
        self.label_resultado = QLabel("Resultado", self)
        self.label_resultado.move(430, 210)
        self.label_usuario = QLabel("Usuario", self)
        self.label_usuario.move(100, 340)
        self.label_puntaje = QLabel("Puntaje", self)
        self.label_puntaje.move(100, 420)
        font = QFont()
        font.setPointSize(40)
        font.setBold(True)
        self.labels = [self.label_resultado, self.label_usuario, self.label_puntaje]
        for label in self.labels:
            label.setFont(font)
            label.setStyleSheet("color: #BF00BF;")
        # Boton Salir
        self.boton1 = QPushButton('Salir', self)
        self.boton1.move(480, 560)
        es = "background-color: #ea899a ;color: white; border: 2px solid purple; border-radius:15px"
        self.boton1.setStyleSheet(es)
        self.boton1.clicked.connect(self.finalizar_juego)
        ruta = os.path.join("frontend","assets","sprites","conejo_izquierda_2.png")
        conejo = QPixmap(ruta)
        foto = QLabel(self)
        foto.setPixmap(conejo)
        foto.setGeometry(660, 300, 220, 220)
        foto.setStyleSheet("background-color: transparent")
        foto.setScaledContents(True)
        
        alto = 16*p.TAMAÑO_ICONO
        ancho = 16*p.TAMAÑO_ICONO + p.ANCHO_MENU
        self.setMaximumHeight(alto)
        self.setMaximumWidth(ancho)
        self.setMinimumHeight(alto)
        self.setMinimumWidth(ancho)

    def actualizar_texto(self, resultado, usuario, puntaje):
        datos = [resultado, usuario, str(puntaje)]
        if resultado == "Perdiste:(":
            self.labels[1].setText("Lo lamento, " + datos[1] + ":")
        else:
            self.labels[1].setText("Felicidades, " + datos[1]+":")
        self.labels[0].setText(datos[0])
        self.labels[2].setText("Obtuviste " + datos[2] + " puntos")

        for label in self.labels:
            label.resize(label.sizeHint())

    def finalizar_juego(self):
        self.senal_finalizar_juego.emit()
        self.close()