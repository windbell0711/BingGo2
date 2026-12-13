from typing import Final

flip_ticks = 60
anim_speed = 1

INIT_FEN_DEFAULT: Final = "rbnk1qbnr/pppp1pppp/9/9/9/O1O1O1O1O/1A5A1/9/CMXSWSXMC w kq - 0 1"
init_fen: str = INIT_FEN_DEFAULT

import os
import dotenv
dotenv.load_dotenv('.env')
if not os.getenv("RMT_MODE", ""):
    lazy import tkinter as tk
    root = tk.Tk()
    root.withdraw()
