"""
Запуск GUI клиента
Запуск: python run_gui.py
"""

import sys
import os

# Добавляем корневую папку в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from client.gui_client import main

if __name__ == "__main__":
    main()