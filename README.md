# Tarea 2: DCConejoChico 🐇

## Consideraciones generales

La tarea considera todos los detalles pedidos a excepción de que el ranking inicial puede no mostrarse si no hay suficientes usuarios registrados en el servidor.

### Cosas implementadas y no implementadas :white_check_mark: :x:

#### Entrega Final: 46 pts (75%)

##### ✅ Ventana Inicio

La Ventana Inicio presenta los items pedidos (botones, logo, sección para insertar el usuario, salón de la fama). Si es que se ingresa un usuario y se aprieta el botón de "Iniciar", se verifica si el usuario cumple con las condiciones y si es que lo hace, y no está en la lista de usuarios bloqueados, se da paso a la Ventana de Juego.

##### ✅ Ventana Juego

Al igual que Ventana Inicio, cumple con todos los items pedidos (tiempo, vidas, puntaje, sección de inventario y el laberinto con entidades en el frontend).

##### ✅ ConejoChico

ConejoChico es una clase `Conejo()`, la cual se mueve mediante señales emitidas del frontend (teclas WASD), donde avanza hasta que se topa con una pared o un cañón. Cuando ConejoChico muere, vuelve al inicio del laberinto y pierde una vida.

##### ✅ Lobos

Los lobos son de la clase `Lobo()`. Dependiendo del tipo (LV o LH), avanzan hasta chocar con una pared y cambian de sentido. Su velocidad varía según el nivel con el PONDERADOR_LABERINTO correspondiente.

##### ✅ Cañón de Zanahorias

El cañón es una clase `Zanahoria()`. El cañón se queda fijo y es considerado pared para las entidades. Las zanahorias se disparan desde la punta del cañón y le hacen daño a ConejoChico si colisionan.

##### ✅ Bomba Manzana

Es de la clase `Bomba()`. Al usarse llama a `activar_poder()`, que emite al frontend las coordenadas del fuego. Luego del TIEMPO_BOMBA, el fuego desaparece. Si un lobo pasa por el fuego, es eliminado.

##### ✅ Bomba Congeladora

Funciona igual que la Bomba Manzana pero en vez de eliminar lobos, reduce su velocidad en un 25% por el resto del nivel.

##### ✅ Fin del nivel

Cuando ConejoChico llega a la salida, el nivel termina, se calcula el puntaje y se avanza al siguiente nivel. El puntaje se envía al servidor.

##### ✅ Fin del Juego

1. DERROTA: se acaban las vidas
2. VICTORIA: se llega al final del nivel 3

En ambos casos se emite un sonido y se muestra una ventana con el resultado.

##### ✅ Recoger (G)

Al presionar G sobre un ítem, se guarda en el inventario y desaparece del mapa.

##### ✅ Cheatcodes (Pausa, K+I+L, I+N+F)

- **Pausa (P):** detiene el timer, villanos y movimiento del conejo. Se reanuda al volver a presionar.
- **K+I+L:** elimina todos los villanos del nivel actual.
- **I+N+F:** tiempo infinito y vidas infinitas. El puntaje del nivel queda fijo en PUNTAJE_INF.

##### ✅ Networking

Cliente y servidor se conectan al mismo puerto. Ambos tienen un Thread escuchando mensajes del otro. Los mensajes se serializan, encriptan y codifican antes de enviarse.

##### ✅ Encriptación y Codificación

Se usan las funciones `serializar_mensaje()`, `separar_mensaje()`, `encriptar_mensaje()` y `codificar_mensaje()` de la entrega intermedia, tanto en cliente como servidor. También se implementó el proceso inverso para desencriptar.

## Ejecución :computer:

Se debe correr primero el servidor, desde la terminal ubicada en la carpeta `servidor/`:
```bash
python main.py <port>
```

Luego el cliente, desde la carpeta `cliente/`:
```bash
python main.py <port>
```

Ambos deben usar el mismo puerto. Ejemplo: `python main.py 5640`

## Librerías :books:

### Librerías externas utilizadas

1. `socket`: conexión TCP/IP
2. `math`: `trunc()`
3. `tabulate`: logs del servidor en consola. **Requiere instalación:** `pip install tabulate`
4. `os`: rutas de archivos
5. `sys`: salida del programa
6. `json`: leer archivos de configuración
7. `pickle`: serializar mensajes por el socket
8. `threading`: threads para escuchar mensajes

### Módulos propios

**Cliente:**
1. `funciones`: funciones auxiliares para `logica.py`
2. `funciones_conexion`: funciones de codificación, encriptación y socket
3. `clases_entidades`: clases `Entidad`, `Conejo`, `Lobo`, `Zanahoria` y `Bomba`

**Servidor:**
1. `funciones`: funciones auxiliares para `main.py`

## Supuestos y consideraciones adicionales :thinking:

1. Los cañones son considerados pared, ConejoChico no puede atravesarlos.
2. Al reiniciar el nivel por pérdida de vida, el inventario se conserva.
3. ConejoChico no es afectado por sus propias bombas.
4. Si el cliente se inicia sin servidor activo, se muestra un aviso y el programa se cierra.
5. Al intentar colocar una bomba en una casilla ocupada por una entidad, se muestra un QMessageBox. Si se intenta sobre una pared o cañón, simplemente no funciona sin aviso.

PD: se usa `exec()` para correr la aplicación y mostrar los QMessageBox(). Confirmado en la issue #309 que está permitido.

## Descuentos
La guía de descuentos se encuentra en el [siguiente link](https://github.com/IIC2233/Syllabus/blob/main/Tareas/Bases%20Generales%20de%20Tareas%20-%20IIC2233.pdf).
