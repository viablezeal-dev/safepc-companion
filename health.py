"""Read-only Windows security checks. Missing or ambiguous data is unknown."""
import json
import platform
import subprocess

UNKNOWN = 'Unknown / could not verify'

def interpret(defender, firewall):
    def state(value):
        return 'Enabled' if value is True else 'Disabled / review needed' if value is False else UNKNOWN
    profiles = firewall if isinstance(firewall, list) else []
    fw = UNKNOWN
    if len(profiles) == 3 and {p.get('Name') for p in profiles if isinstance(p, dict)} == {'Domain', 'Private', 'Public'}:
        values = [p.get('Enabled') for p in profiles]
        if any(v is False for v in values):
            fw = 'One or more profiles disabled / review needed'
        elif all(v is True for v in values):
            fw = 'Enabled for all three profiles'
    defender = defender if isinstance(defender, dict) else {}
    return {'Microsoft Defender real-time protection': state(defender.get('RealTimeProtectionEnabled')), 'Windows Firewall profiles': fw}

def check_security():
    if platform.system() != 'Windows':
        return interpret(None, None)
    script = """
$ErrorActionPreference = 'Stop'
$d = $null; $f = $null
try { $d = Get-MpComputerStatus | Select-Object RealTimeProtectionEnabled } catch {}
try { $f = @(Get-NetFirewallProfile | ForEach-Object { @{ Name = [string]$_.Name; Enabled = if ([string]$_.Enabled -eq 'True') { $true } elseif ([string]$_.Enabled -eq 'False') { $false } else { $null } } }) } catch {}
@{ defender = $d; firewall = $f } | ConvertTo-Json -Depth 5 -Compress
"""
    try:
        # Use the system Windows PowerShell executable, not a PATH-resolved command.
        import os
        exe = os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'System32', 'WindowsPowerShell', 'v1.0', 'powershell.exe')
        result = subprocess.run([exe, '-NoProfile', '-NonInteractive', '-Command', script], capture_output=True, text=True, timeout=15, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
        data = json.loads(result.stdout)
        return interpret(data.get('defender'), data.get('firewall'))
    except (OSError, subprocess.SubprocessError, ValueError, AttributeError):
        return interpret(None, None)
