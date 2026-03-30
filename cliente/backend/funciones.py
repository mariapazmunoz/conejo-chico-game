import parametros as p

def cambiar_tipo_coordenada_x(x: int) ->  int:
    return int(x*p.TAMAÑO_ICONO + p.ANCHO_MENU)

def cambiar_tipo_coordenada_y(y: int) -> int:
    return int(y*p.TAMAÑO_ICONO)

def poner_bomba(lista, x, y) -> bool:
    for elemento in lista:
        x_elemento = cambiar_tipo_coordenada_x(elemento[0])
        y_elemento = cambiar_tipo_coordenada_y(elemento[1])
        if x_elemento <= x and x_elemento + p.TAMAÑO_ICONO >= x:
            if y_elemento <= y and y_elemento + p.TAMAÑO_ICONO >= y:
                return True
    return False

def definir_segundos(logica, nivel: int):
    if nivel == 1:
        logica.segundos = p.DURACION_NIVEL_INICIAL
    elif nivel == 2:
        logica.segundos = int(p.DURACION_NIVEL_INICIAL * p.PONDERADOR_LABERINTO_2)
    elif nivel == 3:
        logica.segundos = int(p.DURACION_NIVEL_INICIAL * p.PONDERADOR_LABERINTO_3)

def calcular_puntaje(logica) -> None:
    if logica.cantidad_lobos != 0:
        puntaje = (logica.segundos*logica.vidas)/(logica.cantidad_lobos*p.PUNTAJE_LOBO)
        logica.puntaje_nivel = round(puntaje, 2)
    else:
        logica.puntaje_nivel = float(0)
    logica.puntaje_total += logica.puntaje_nivel
    logica.senal_actualizar_puntaje.emit(round(logica.puntaje_total, 2))

def definir_velocidad_lobo(nivel: int) -> float:
    if nivel == 1:
        return p.VELOCIDAD_LOBO
    elif nivel == 2:
        return p.VELOCIDAD_LOBO / p.PONDERADOR_LABERINTO_2
    elif nivel == 3:
        return (p.VELOCIDAD_LOBO / p.PONDERADOR_LABERINTO_2) / p.PONDERADOR_LABERINTO_3

def efecto_poder(logica, lobo) -> None:
    if logica.bombas_activas:
        x = lobo.x
        y = lobo.y
        for bombas in logica.bombas_activas:
            for bomba in bombas.bombas_activas:
                if cambiar_tipo_coordenada_x(bomba[0]) == x:
                    if cambiar_tipo_coordenada_y(bomba[1]) == y:
                        if bomba[2] == "BM":
                            logica.senal_esconder_entidad.emit(lobo.id)
                            index = logica.entidades.index(lobo)
                            logica.entidades.pop(index)
                            logica.cantidad_lobos += 1
                        else:
                            lobo.caer_en_bomba = False
                            lobo.timer_movimiento.stop()
                            tiempo = int(lobo.tiempo_movimiento * 1000 * 1.25)
                            lobo.timer_movimiento.setInterval(tiempo)
                            lobo.timer_movimiento.start()