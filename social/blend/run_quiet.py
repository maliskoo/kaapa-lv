"""renders the current scene without Blender's chatter"""
import os; from kit import render
def go(p):
    fd = os.dup(1); nul = os.open(os.devnull, os.O_WRONLY); os.dup2(nul, 1); e = os.dup(2); os.dup2(nul, 2)
    try: render(p)
    finally: os.dup2(fd, 1); os.dup2(e, 2); os.close(nul); os.close(fd); os.close(e)
