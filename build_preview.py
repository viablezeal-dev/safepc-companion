"""Local, opt-in packaging. Run on the target operating system."""
from pathlib import Path
import subprocess
import sys


def main():
    if sys.platform not in ('win32', 'darwin'):
        raise SystemExit('Build on Windows or macOS.')
    root = Path(__file__).resolve().parent
    args = [sys.executable, '-m', 'PyInstaller', '--windowed', '--clean',
            '--name', 'SafePC Companion']
    if sys.platform == 'win32':
        args.append('--onefile')
    subprocess.run(args + ['app.py'], cwd=root, check=True)


if __name__ == '__main__':
    main()
