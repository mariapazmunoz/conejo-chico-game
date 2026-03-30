import os

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QMainWindow, QLabel, QApplication, QLineEdit, QPushButton, QWidget, QMessageBox
from PyQt6.QtGui import QPixmap, QFont

class Ventana_Inicio(QMainWindow):

    senal_click_pantalla = pyqtSignal(int, int, str)
    senal_pantalla_intro = pyqtSignal()
    senal_empezar_juego = pyqtSignal()
    senal_nombre_usuario = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.init_gui()

    def init_gui(self):

        self.setStyleSheet("background: #FFEBF2;")

        widget = QWidget()
        self.setCentralWidget(widget)

        # Logo del juego
        ruta = os.path.join("frontend","assets","sprites","logo.png")
        logo = QPixmap(ruta)
        self.logo = QLabel(self)
        self.logo.setPixmap(logo)
        self.logo.setGeometry(130, 80, 550, 100)
        self.logo.setScaledContents(True)

        self.alerta = QMessageBox()
        self.alerta.setWindowTitle("Información")
        self.alerta.setText("Usuario no válido")

        self.alerta_2 = QMessageBox()
        self.alerta_2.setWindowTitle("Información")
        self.alerta_2.setText("No hay servidor activo")

        # Texto ¿Una partida?
        self.label1 = QLabel('¿Una partida?', self)
        self.label1.move(320, 200)
        self.label1.setStyleSheet("color: #BF00BF;")
        font = QFont()
        font.setPointSize(28)
        font.setBold(True)
        self.label1.setFont(font)
        self.label1.resize(self.label1.sizeHint())

        # Sección Ingresar Usuario
        self.usuario_edit = QLineEdit('', self)
        self.usuario_edit.setPlaceholderText('Inserte su usuario')
        self.usuario_edit.setGeometry(130, 250, 550, 37)
        es = "background-color: white ;color: #BF00BF;border: 3px solid #BF00BF; border-radius: 5px"
        self.usuario_edit.setStyleSheet(es)

        # Boton Iniciar
        self.boton1 = QPushButton('Iniciar', self)
        self.boton1.move(240, 300)
        es = "background-color: #BF00BF ;color: white; border: 2px solid pink; border-radius: 15px"
        self.boton1.setStyleSheet(es)
        self.boton1.clicked.connect(self.nombre_usuario)

        # Boton Salir
        self.boton2 = QPushButton('Salir', self)
        self.boton2.move(460, 300)
        es = "background-color: #BF00BF;color: white; border: 2px solid pink; border-radius: 15px"
        self.boton2.setStyleSheet(es)
        self.boton2.clicked.connect(QApplication.quit)

        # Sección Salón de la Fama
        self.salon = QLabel("Salón de la Fama", self)
        self.salon.move(290, 370)
        self.salon.setStyleSheet("color: #BF00BF")
        self.salon.setFont(font)
        self.salon.resize(self.salon.sizeHint())

        self.label2 = QLabel(self)
        self.label2.setGeometry(140, 350, 530, 300)
        estilo = "background-color: transparent; border: 7px solid #BF00BF; border-radius: 60px"
        self.label2.setStyleSheet(estilo)

        font = QFont()
        font.setPointSize(20)
        font.setBold(True)

        self.nom1 = QLabel("", self)
        self.nom2 = QLabel("",self)
        self.nom3 = QLabel("", self)
        self.nom4 = QLabel("", self)
        self.nom5 = QLabel("", self)

        ranking = [self.nom1, self.nom2, self.nom3, self.nom4, self.nom5]
        incremento = 0

        for puestos in ranking:
            puestos.setStyleSheet("color: #BF00BF")
            puestos.setFont(font)
            puestos.move(200, 425 + incremento)
            incremento += 40

        self.ranking = {1: self.nom1, 2: self.nom2, 3: self.nom3, 4: self.nom4, 5: self.nom5}

        self.setWindowTitle("DCConejoChico")
        self.move(300, 50)
        self.setMaximumHeight(700)
        self.setMaximumWidth(800)
        self.setMinimumHeight(700)
        self.setMinimumWidth(800)

    def empezar_juego(self):
        self.close()
        self.senal_empezar_juego.emit()

    def nombre_usuario(self):
        self.senal_nombre_usuario.emit(self.usuario_edit.text())

    def validacion_formato(self, validacion):
        if validacion:
            self.empezar_juego()
        else:
            self.alerta.exec()

    def no_hay_servidor(self):
        self.alerta_2.exec()
        self.close()

    def actualizar_ranking(self, lista: list):
        num_puesto = 1
        for puesto in lista:
            mensaje = str(num_puesto )+". "+puesto
            self.ranking[num_puesto].setText(mensaje)
            self.ranking[num_puesto].resize(self.ranking[num_puesto].sizeHint())
            num_puesto  += 1