"""Read-only checks, triggered by the user. Raw application lists stay in memory."""
import csv
import os
import re
import subprocess
import sys
from pathlib import Path
from health import UNKNOWN

MAC_CHECKS = {
    'FileVault': ('FileVault', 'Helps protect files if your Mac is lost or stolen.'),
    'Application firewall': ('Firewall', 'Limits unwanted incoming connections.'),
}


def run_local(args):
    try:
        return subprocess.run(args, check=True, capture_output=True, stdin=subprocess.DEVNULL,
                              timeout=8, text=True, errors='replace',
                              creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout.strip()
    except (OSError, subprocess.SubprocessError, ValueError):
        return ''


def mac_status():
    disk = run_local(['/usr/bin/fdesetup', 'status'])
    network = run_local(['/usr/libexec/ApplicationFirewall/socketfilterfw', '--getglobalstate'])
    fv = {'FileVault is On.': 'Enabled', 'FileVault is Off.': 'Disabled / review needed'}
    state = UNKNOWN
    if re.fullmatch(r'Firewall is enabled\.\s*\(State = 1\)', network):
        state = 'Enabled'
    elif re.fullmatch(r'Firewall is disabled\.\s*\(State = 0\)', network):
        state = 'Disabled / review needed'
    return {'FileVault': fv.get(disk, UNKNOWN), 'Application firewall': state}


TOOLS = {
    'anydesk': 'AnyDesk', 'teamviewer': 'TeamViewer', 'teamviewer_service': 'TeamViewer',
    'teamviewer_desktop': 'TeamViewer', 'rustdesk': 'RustDesk', 'quickassist': 'Quick Assist',
    'ultraviewer_desktop': 'UltraViewer', 'remoting_host': 'Chrome Remote Desktop',
    'screenconnect.clientservice': 'ConnectWise Control', 'splashtop-streamer': 'Splashtop',
    'srserver': 'Splashtop', 'screensharingd': 'Apple Screen Sharing',
}


def running_support():
    if sys.platform == 'win32':
        tool = Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32' / 'tasklist.exe'
        output = run_local([str(tool), '/FO', 'CSV', '/NH'])
        names = [row[0] for row in csv.reader(output.splitlines())
                 if len(row) >= 2 and row[1].isdigit()]
    elif sys.platform == 'darwin':
        output = run_local(['/bin/ps', '-axo', 'comm='])
        names = [name.strip().split('/')[-1] for name in output.splitlines() if name.strip()]
    else:
        names = []
    if not names:
        return None
    keys = {name.casefold().removesuffix('.exe') for name in names}
    return sorted({TOOLS[key] for key in keys & TOOLS.keys()})


def support_text(found):
    if found is None:
        result = 'Could not check running apps.'
    elif found:
        result = 'Names matching remote support tools: ' + ', '.join(found) + '.'
    else:
        result = 'No familiar remote support names found.'
    return result + (' This limited check cannot tell whether anyone is connected. '
                     'Support apps can be legitimate. If a stranger is controlling your screen, '
                     'disconnect from the internet and use another device to call someone you trust.')
