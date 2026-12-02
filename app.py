"""SafePC Companion early desktop prototype."""
import tkinter as tk
from tkinter import ttk
from concurrent.futures import ThreadPoolExecutor
from scam_check import inspect_message
from health import check_security

GUIDANCE = """If someone is controlling your computer unexpectedly, disconnect it from the internet (unplug Ethernet or turn off Wi-Fi). End the call. Do not pay or share codes.

From another trusted device, contact your bank using the number on your card if money or account information may be involved. Change affected passwords from that trusted device and contact a trusted technician before reconnecting the affected computer.

Keep evidence such as receipts and messages. In the United States, you can report scams at ReportFraud.ftc.gov. Call emergency services if you are in immediate physical danger."""

class Companion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('SafePC Companion | Development preview')
        self.geometry('850x690'); self.minsize(580, 480)
        self.option_add('*Font', ('Segoe UI', 12))
        style = ttk.Style(self); style.configure('TButton', padding=12, font=('Segoe UI', 12))
        style.configure('TLabel', font=('Segoe UI', 12))
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.protocol('WM_DELETE_WINDOW', self.close)
        frame = ttk.Frame(self, padding=20); frame.pack(fill='both', expand=True)
        ttk.Label(frame, text='SafePC Companion', font=('Segoe UI', 24, 'bold')).pack(anchor='w')
        ttk.Label(frame, text='Computer safety, in plain English. Development preview.').pack(anchor='w', pady=(0, 15))
        self.tabs = ttk.Notebook(frame); self.tabs.pack(fill='both', expand=True)
        self.tabs.enable_traversal()
        home = ttk.Frame(self.tabs, padding=16); self.tabs.add(home, text='Computer check')
        ttk.Label(home, text='Check two built-in Windows protections.', wraplength=480).pack(anchor='w')
        self.check_button = ttk.Button(home, text='Check my computer', command=self.start_check); self.check_button.pack(anchor='w', pady=12)
        self.status = tk.StringVar(value='Not checked yet.')
        ttk.Label(home, textvariable=self.status, wraplength=480, justify='left').pack(anchor='w', pady=10)
        ttk.Label(home, text='This is not a malware scan. Other antivirus products may be active. No settings are changed.', wraplength=480).pack(anchor='w', pady=10)
        scam = ttk.Frame(self.tabs, padding=16); self.tabs.add(scam, text='Suspicious message')
        ttk.Label(scam, text='Paste suspicious text or a link. Remove personal information first.', wraplength=480).pack(anchor='w')
        self.message = tk.Text(scam, height=6, wrap='word', font=('Segoe UI', 12)); self.message.pack(fill='x', pady=8)
        buttons = ttk.Frame(scam); buttons.pack(fill='x')
        ttk.Button(buttons, text='Look for warning signs', command=self.analyze).pack(side='left')
        ttk.Button(buttons, text='Clear', command=self.clear).pack(side='left', padx=8)
        self.result = tk.Text(scam, wrap='word', height=8, font=('Segoe UI', 12), state='disabled'); self.result.pack(fill='both', expand=True, pady=8)
        emergency = ttk.Frame(self.tabs, padding=16); self.tabs.add(emergency, text='I may have been scammed')
        text = tk.Text(emergency, wrap='word', font=('Segoe UI', 13)); text.pack(fill='both', expand=True); text.insert('1.0', GUIDANCE); text.configure(state='disabled')
    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True); self.destroy()
    def start_check(self):
        self.check_button.configure(state='disabled'); self.status.set('Checking…')
        self.poll(self.pool.submit(check_security))
    def poll(self, job):
        if not job.done():
            self.after(150, lambda: self.poll(job)); return
        try: self.status.set('\n\n'.join(f'{k}: {v}' for k,v in job.result().items()))
        except Exception: self.status.set('Could not complete the check. Status unknown.')
        self.check_button.configure(state='normal')
    def show_result(self, value):
        self.result.configure(state='normal'); self.result.delete('1.0', 'end'); self.result.insert('1.0', value); self.result.configure(state='disabled')
    def analyze(self):
        value = self.message.get('1.0', 'end').strip()
        if not value: self.show_result('Enter a message or link first.'); return
        warnings = inspect_message(value)
        findings = '\n\n'.join('• '+w for w in warnings) if warnings else 'No matching warning signs found.'
        self.show_result(findings + '\n\nThis does not establish whether a message or website is safe. Verify independently using a known phone number or website. Links are never opened.')
    def clear(self):
        self.message.delete('1.0', 'end'); self.show_result('')

if __name__ == '__main__':
    Companion().mainloop()
