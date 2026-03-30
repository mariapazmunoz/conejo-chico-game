# DCConejoChico 🐇

A maze game built with Python and PyQt6 as part of a university course project. The player controls ConejoChico through a series of labyrinths, avoiding wolves and carrot cannons while collecting items to use as weapons.

---

## How to Run

The server must be started before the client. Both use the same port number.

**Terminal 1 — Server:**
```bash
cd entrega_final/servidor
python main.py 5640
```

**Terminal 2 — Client:**
```bash
cd entrega_final/cliente
python main.py 5640
```

---

## How to Play

- Use **WASD** to move ConejoChico through the maze
- ConejoChico slides in the chosen direction until hitting a wall
- Reach the **exit** of each level to advance
- You have **3 lives** — lose one if you touch a wolf or a carrot
- If the **timer runs out**, you lose a life and restart the level

### Items
- Stand on an item and press **G** to pick it up
- Click the item in the inventory panel, then click a map cell to place it
- **Apple bomb:** burns cells in a cross shape, kills any wolf that walks through
- **Freeze bomb:** same range, slows wolves by 25% for the rest of the level

### Cheat Codes
| Keys | Effect |
|------|--------|
| `K` → `I` → `L` | Removes all wolves from the current level |
| `I` → `N` → `F` | Infinite time and lives |
| `P` | Pause / unpause |

---

## Architecture

The game uses a **client-server model** over TCP/IP sockets:

- The **server** handles user validation, stores scores in a `.txt` file, and manages the Hall of Fame ranking
- The **client** runs the full game with a PyQt6 GUI, separated into **backend** (game logic) and **frontend** (display)
- All messages between client and server are **encrypted** and **encoded** into chunked byte blocks before being sent

---

## Tech Stack

- **Python 3.10**
- **PyQt6** — GUI, signals, timers, audio
- **socket / threading** — TCP/IP communication with concurrent client handling
- **pickle** — message serialization
- `tabulate` — server console logs (requires `pip install tabulate`)

---

## Project Structure

```
entrega_final/
├── servidor/
│   ├── main.py         # Server entry point
│   ├── funciones.py    # Encryption, encoding, file I/O
│   └── puntaje.txt     # Persistent score storage
└── cliente/
    ├── main.py         # Client entry point, signal wiring
    ├── parametros.py   # Game constants
    ├── backend/
    │   ├── logica.py           # Game logic and networking
    │   ├── clases_entidades.py # Entity classes (Conejo, Lobo, Zanahoria, Bomba)
    │   └── funciones_conexion.py # Socket utils and encryption
    └── frontend/
        ├── ventana_inicio.py   # Start window
        ├── ventana_juego.py    # Game window
        └── assets/             # Sprites, sounds, level files
```

---

## Notes

- Cannons are treated as walls — ConejoChico cannot walk through them
- Inventory is kept when a life is lost and the level restarts
- If the client starts with no active server, a warning is shown and the program closes
