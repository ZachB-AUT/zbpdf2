import os
import sys
import tkinter as tk
from tkinter import font

os.environ["TCL_LIBRARY"] = sys.base_prefix + "/lib/tcl8.6"
os.environ["TK_LIBRARY"] = sys.base_prefix + "/lib/tk8.6"
root = tk.Tk()

print(font.families())

root.mainloop()
