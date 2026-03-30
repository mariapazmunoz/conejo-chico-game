import sys
import json

from PyQt6.QtWidgets import QApplication

from backend.logica import Controlador
from frontend.ventana_inicio import Ventana_Inicio
from frontend.ventana_juego import Ventana_Juego, Ventana_Final

class Simulacion:

    def __init__(self, host: str, port: int):
        self.frontend_inicio = Ventana_Inicio()
        self.frontend_juego = Ventana_Juego()
        self.final = Ventana_Final()
        self.backend = Controlador(host, port)

    def conectar(self):
        # Salón de la fama
        self.backend.senal_ranking.connect(self.frontend_inicio.actualizar_ranking)
        # Mostrar pantalla
        self.frontend_inicio.show()
        # Ventada de inicio -> Ventana juegos
        self.frontend_inicio.senal_empezar_juego.connect(self.frontend_juego.mostrar_pantalla)
        self.frontend_inicio.senal_empezar_juego.connect(self.backend.timer.start)
        self.frontend_inicio.senal_empezar_juego.connect(self.backend.empezar_nivel)
        # Validación de formato de usuario
        self.frontend_inicio.senal_nombre_usuario.connect(self.backend.validacion_formato)
        self.backend.senal_validacion_formato.connect(self.frontend_inicio.validacion_formato)
        # Clicks
        self.frontend_juego.senal_click.connect(self.backend.clicks)
        # Tiempo de juego
        self.backend.senal_actualizar_tiempo.connect(self.frontend_juego.actualizar_tiempo)
        # Vidas de juego
        self.backend.senal_actualizar_vida.connect(self.frontend_juego.actualizar_vida)
        # Puntaje de juego
        self.backend.senal_actualizar_puntaje.connect(self.frontend_juego.actualizar_puntaje)
        # Muestra laberinto
        self.backend.senal_laberinto.connect(self.frontend_juego.mostrar_laberinto)
        # Comparte la tecla
        self.frontend_juego.senal_tecla_mover.connect(self.backend.tecla)
        # Boton pausa -> Pausa el timer
        self.frontend_juego.senal_pausar_tiempo.connect(self.backend.pausar_tiempo)
        # Movimiento entidades
        self.backend.senal_mover_entidad.connect(self.frontend_juego.mover_entidad)
        self.backend.senal_esconder_entidad.connect(self.frontend_juego.esconder_entidad)
        self.backend.senal_inventario.connect(self.frontend_juego.inventario)
        self.backend.senal_mostrar_bombas.connect(self.frontend_juego.mostrar)
        self.backend.senal_esconder_bomba.connect(self.frontend_juego.esconder_bombas)
        # Cheatcode KIL
        self.frontend_juego.senal_cheatcode_1.connect(self.backend.cheatcode)
        self.backend.senal_villanos.connect(self.frontend_juego.cheatcode)
        # Cheatcode INF
        self.frontend_juego.senal_cheatcode_2.connect(self.backend.cheatcode2)
        # Fin del juego (Victoria/Derrota)
        self.backend.senal_victoria.connect(self.frontend_juego.ganar_juego)
        self.backend.senal_derrota.connect(self.frontend_juego.perder_juego)
        self.frontend_juego.senal_datos.connect(self.final.actualizar_texto)
        self.frontend_juego.senal_fin.connect(self.final.show)
        # Desconexión repentina del servidor
        self.backend.senal_mensaje_del_servidor.connect(self.frontend_juego.desconexion_servidor)
        # Se inicia el cliente y no hay servidor activo
        self.backend.senal_no_hay_servidor.connect(self.frontend_inicio.no_hay_servidor)
        # Al finalizar el juego se finaliza se manera correcta
        self.frontend_juego.senal_finalizar_juego.connect(self.backend.salir)
        self.final.senal_finalizar_juego.connect(self.backend.salir)
        # Al querer colocar una bomba donde hay una entidad
        self.backend.senal_hay_entidades.connect(self.frontend_juego.casilla_ocupada)
        # Sonidos de item y explosion
        self.backend.senal_reproducir_item.connect(self.frontend_juego.reproducir_item)
        self.backend.senal_reproducir_explosion.connect(self.frontend_juego.reproducir_explosion)
        self.backend.senal_reproducir_vida.connect(self.frontend_juego.reproducir_vida)
        # Pedir ranking al servidor (debe ir al final, cuando ya están las señales conectadas)
        if self.backend.conectado:
            self.backend.pedir_ranking()

if __name__ == "__main__":

    def hook(type_, value, traceback):
        print(type_)
        print(traceback)

    sys.__excepthook__ = hook
    archivo = open("cliente.json", "r", encoding="utf-8")
    with archivo as json_ar:
        informacion = json.load(json_ar)
    host_game = informacion["host"]
    puerto = int(sys.argv[1])
    app = QApplication([])
    game = Simulacion(host_game, puerto)
    game.conectar()
    sys.exit(app.exec())
