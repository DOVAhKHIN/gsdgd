import tkinter as tk
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from views.views import LoginWindow

if __name__ == '__main__':
    root = tk.Tk()
    app = LoginWindow(root)
    root.mainloop()