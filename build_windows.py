"""Build an offline, portable Windows x64 preview from a clean CPython installation."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SOURCES = ('app.py', 'trusted.py', 'scam_check.py', 'health.py', 'device_checks.py',
           'snapshot.py', 'qr_reader.py')
LAUNCHER = r'''
using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;
class SafePC {
    [STAThread]
    static int Main(string[] args) {
        bool testing = args.Length == 1 && args[0] == "--self-test";
        try {
            string folder = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "runtime");
            var options = new ProcessStartInfo(Path.Combine(folder, "pythonw.exe"),
                "-I -S -B boot.py" + (testing ? " --self-test" : ""));
            options.UseShellExecute = false;
            options.WorkingDirectory = folder;
            options.EnvironmentVariables["TCL_LIBRARY"] = Path.Combine(folder,"tcl","tcl8.6");
            options.EnvironmentVariables["TK_LIBRARY"] = Path.Combine(folder,"tcl","tk8.6");
            options.EnvironmentVariables.Remove("TCLLIBPATH");
            using (var child = Process.Start(options)) {
                child.WaitForExit();
                if (child.ExitCode == 0) return 0;
            }
        } catch (Exception) {}
        if (!testing) MessageBox.Show("Extract the entire ZIP to a new folder before opening the app.", "SafePC Companion");
        return 1;
    }
}
'''
BOOT = '''
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from app import Companion, snapshot
snapshot.ct.windll.user32.SetProcessDPIAware()
root = Companion()
if sys.argv[1:] == ['--self-test']:
    root.update()
    assert root.pages['home'].winfo_ismapped()
    root.open_scan(False)
    root.message.insert('1.0', 'Invoice: call to cancel renewal')
    root.analyze()
    assert 'Unexpected bill' in root.result.get('1.0','end')
    root.close()
else:
    root.mainloop()
'''


def assemble(folder):
    base = Path(sys.base_prefix)
    rt = folder / 'runtime'
    rt.mkdir(parents=True)
    names = ('pythonw.exe', f'python3{sys.version_info.minor}.dll', 'LICENSE.txt',
             'vcruntime140.dll', 'vcruntime140_1.dll')
    for name in names:
        shutil.copy2(base / name, rt)
    (rt / 'Lib').mkdir()
    for name in sorted(sys.stdlib_module_names):
        src = base / 'Lib' / name
        if name in {'test', 'idlelib', 'turtledemo', 'ensurepip', 'venv'}:
            continue
        if src.is_dir():
            shutil.copytree(src, rt / 'Lib' / name,
                            ignore=shutil.ignore_patterns('__pycache__', 'test', 'tests', '*.pyc'))
        elif src.with_suffix('.py').is_file():
            shutil.copy2(src.with_suffix('.py'), rt / 'Lib')
    for lib in ('tcl8.6', 'tk8.6'):
        shutil.copytree(base / 'tcl' / lib, rt / 'tcl' / lib, ignore=shutil.ignore_patterns('demos'))
    (rt / 'DLLs').mkdir()
    for name in ('_tkinter.pyd', '_ctypes.pyd', 'libffi-7.dll', 'tcl86t.dll', 'tk86t.dll',
                 'unicodedata.pyd', 'select.pyd', '_socket.pyd', '_queue.pyd', '_decimal.pyd'):
        shutil.copy2(base / 'DLLs' / name, rt / 'DLLs')
    for name in SOURCES:
        shutil.copy2(ROOT / name, rt)
    (rt / 'boot.py').write_text(BOOT, encoding='utf8')
    source = folder.parent / 'Launcher.cs'
    source.write_text(LAUNCHER, encoding='utf8')
    compiler = Path(os.environ['SystemRoot']) / 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    launch = folder / 'SafePC Companion.exe'
    subprocess.run([str(compiler), '/nologo', '/target:winexe', '/platform:x64',
                    '/reference:System.Windows.Forms.dll', '/out:'+str(launch), str(source)], check=True)
    shutil.copy2(ROOT / 'docs/family-feedback.md', folder / 'Try it.txt')
    (folder / 'Start here.txt').write_text(
        'Extract everything first. Open SafePC Companion.exe and keep the runtime folder beside it.\n'
        'This unsigned testing preview does not install a service. Do not bypass security warnings.\n'
        'Use fictional test details. See Try it.txt. Remove a saved contact in Edit contact before deleting.\n'
        'The included Python runtime and its licenses are in runtime. This preview does not update itself.\n')
    subprocess.run([str(launch), '--self-test'], check=True, timeout=30)


if __name__ == '__main__':
    if sys.platform != 'win32' or sys.version_info[:2] != (3, 10) or sys.maxsize <= 2**32:
        raise SystemExit('Use a clean 64-bit Windows CPython 3.10 installation with Tk.')
    (ROOT / 'dist').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / 'SafePC Companion'
        assemble(folder)
        print(shutil.make_archive(str(ROOT / 'dist/SafePC-0.6-Windows-x64'), 'zip', tmp, folder.name))
