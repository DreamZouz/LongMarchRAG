import PyInstaller.__main__
import os

current_dir = os.path.dirname(os.path.abspath(__file__))

args = [
    'run.py',
    '--name=长征知识问答系统',
    '--windowed',
    '--onefile',
    f'--add-data={os.path.join(current_dir, "data")};data',
    f'--add-data={os.path.join(current_dir, "config")};config',
    '--clean',
    '--noconfirm',
]

PyInstaller.__main__.run(args)
