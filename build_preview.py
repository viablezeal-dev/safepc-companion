"""Local, opt-in packaging. Run on the target operating system."""
from pathlib import Path
import subprocess
import sys
import platform


def main():
    if sys.platform not in ('win32', 'darwin'):
        raise SystemExit('Build on Windows or macOS.')
    root = Path(__file__).resolve().parent
    args = [sys.executable, '-m', 'PyInstaller', '--windowed', '--clean',
            '--name', 'SafePC Companion']
    if sys.platform == 'win32':
        args.append('--onefile')
    else:
        args.extend(['--onedir', '--osx-bundle-identifier', 'dev.viablezeal.safepc'])
    subprocess.run(args + ['app.py'], cwd=root, check=True)
    if sys.platform == 'darwin':
        dist = root / 'dist'
        app = dist / 'SafePC Companion.app'
        subprocess.run([str(app / 'Contents/MacOS/SafePC Companion'), '--self-test'],
                       check=True, timeout=45)
        target = dist / f'SafePC-0.6-macOS-{platform.machine()}.zip'
        subprocess.run(['/usr/bin/ditto', '-c', '-k', '--keepParent', str(app), str(target)], check=True)
        print(target)


if __name__ == '__main__':
    main()
