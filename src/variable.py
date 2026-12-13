from typing import Final
import os
import dotenv
lazy import tkinter as tk

dotenv.load_dotenv('.env')

RMT_MODE = bool(os.getenv("RMT_MODE", ""))

flip_ticks = 60
anim_speed = 1

INIT_FEN_DEFAULT: Final = "rbnk1qbnr/pppp1pppp/9/9/9/O1O1O1O1O/1A5A1/9/CMXSWSXMC w kq - 0 1"
init_fen: str = INIT_FEN_DEFAULT

if not RMT_MODE:
    root = tk.Tk()
    root.withdraw()
else:
    root = None