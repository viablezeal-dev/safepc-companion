"""SafePC Companion 0.2.0 development preview."""
import tkinter as tk
from tkinter import ttk, font
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from scam_check import inspect_message
from health import check_security, UNKNOWN

VERSION = '0.2.0'
BG, NAVY, INK, MUTED, WHITE = '#edf2f6', '#15334b', '#173047', '#45596b', '#ffffff'
GREEN, AMBER, RED = '#176846', '#815300', '#a32525'

CHECKS = {
    'Microsoft Defender real-time protection': (
        'Microsoft Defender', 'Built-in protection against harmful software. Other antivirus products may be active.'),
    'Windows Firewall profiles': (
        'Windows Firewall', 'Helps control network connections to and from your computer.')
}

GUIDES = {
    'emergency': ('I may have been scammed', '''1. Stop communicating with the person. Do not pay, share codes or install anything else.

2. If someone is controlling your computer unexpectedly, disconnect it from the internet by turning off Wi-Fi or unplugging Ethernet.

3. From another trusted device, call your bank using the number on your card if money or account details may be involved. Ask about securing your accounts.

4. Change affected passwords from a trusted device. Contact a trusted technician before reconnecting a computer that may have been accessed.

5. Keep evidence such as messages and receipts. In the United States, report scams at ReportFraud.ftc.gov. Call emergency services if you are in immediate physical danger.'''),
    'phone': ('Someone called me', '''You do not have to stay on the phone.

If a caller claims to be your bank, Microsoft, the government or a family member in trouble, end the call and verify the claim using a number you already know is genuine.

Do not trust caller ID alone. Do not give a caller passwords, verification codes or remote access. Do not pay an unexpected caller using gift cards, cryptocurrency or wire transfers.

If you already shared access or money, use the emergency guidance.'''),
    'remote': ('Remote access', '''Remote support software lets another person view or control a computer. Legitimate technicians use it, but scammers can misuse it too.

Do not install remote support software or share a connection code at the request of an unexpected caller.

If someone is controlling your computer unexpectedly, disconnect it from the internet and seek trusted help.

This version provides education only. It does not inspect installed remote access software or determine whether a remote session is active.'''),
    'trusted': ('Get help from someone you trust', '''It is okay to ask for help. Contact a family member, friend or technician you already know using a phone number you have verified independently.

If a message claims to come from a loved one, call that person directly using their usual number.

If you suspect financial fraud, use the telephone number printed on your bank card or statement.

This version does not store contacts or send messages to anyone.''')
}

def status_kind(value):
    if value in ('Enabled', 'Enabled for all three profiles'):
        return 'good'
    if value in ('Disabled / review needed', 'One or more profiles disabled / review needed'):
        return 'review'
    return 'unknown'

class Companion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f'SafePC Companion | {VERSION} development preview')
        self.geometry('1000x790')
        self.minsize(760, 600)
        self.configure(bg=BG)
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.protocol('WM_DELETE_WINDOW', self.close)
        self.body_font = font.Font(self, family='Segoe UI', size=12)
        self.bold_font = font.Font(self, family='Segoe UI', size=12, weight='bold')
        self.heading_font = font.Font(self, family='Segoe UI', size=21, weight='bold')
        self.brand_font = font.Font(self, family='Segoe UI', size=22, weight='bold')
        self.small_font = font.Font(self, family='Segoe UI', size=10)
        self.style = ttk.Style(self)
        self.style.theme_use('clam')
        for name, fg, bg in [('TButton', INK, WHITE), ('Primary.TButton', WHITE, NAVY), ('Urgent.TButton', WHITE, RED)]:
            self.style.configure(name, foreground=fg, background=bg, font=self.bold_font, padding=(13, 10), borderwidth=1)
            self.style.map(name, background=[('disabled', '#dce3ea'), ('pressed', '#b5c9d7'), ('active', '#dbe8f0' if name == 'TButton' else '#34546a' if name == 'Primary.TButton' else '#822020')],
                           foreground=[('disabled', MUTED), ('pressed', INK)])
        self.make_header()
        nav = tk.Frame(self, bg=BG)
        nav.pack(fill='x', padx=20, pady=(12, 8))
        ttk.Button(nav, text='Home', command=lambda: self.show('home')).pack(side='left')
        ttk.Button(nav, text='Check a message or link', command=lambda: self.open_scan(False)).pack(side='left', padx=8)
        ttk.Button(nav, text='I need help now', style='Urgent.TButton', command=lambda: self.open_guide('emergency')).pack(side='right')
        tk.Label(self, text='Private by design. No links are opened and no computer settings are changed.',
                 font=self.small_font, fg=MUTED, bg=BG, anchor='w').pack(side='bottom', fill='x', padx=20, pady=10)
        self.content = tk.Frame(self, bg=BG)
        self.content.pack(fill='both', expand=True, padx=20)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)
        self.pages = {}
        self.make_home()
        self.make_scan()
        self.make_guide()
        self.show('home')

    def make_header(self):
        bar = tk.Frame(self, bg=NAVY, padx=20, pady=14)
        bar.pack(fill='x')
        mark = tk.Canvas(bar, width=48, height=52, bg=NAVY, highlightthickness=0)
        mark.pack(side='left', padx=(0, 12))
        mark.create_polygon(24, 3, 44, 11, 42, 31, 35, 42, 24, 49, 13, 42, 6, 31, 4, 11, fill='#a8e6ce', outline='')
        mark.create_line(14, 25, 21, 32, 34, 18, width=4, fill=NAVY, capstyle='round', joinstyle='round')
        title = tk.Frame(bar, bg=NAVY)
        title.pack(side='left', fill='x', expand=True)
        tk.Label(title, text='SafePC Companion', font=self.brand_font, bg=NAVY, fg=WHITE, anchor='w').pack(fill='x')
        tk.Label(title, text='Computer safety, in plain English.  |  Development preview',
                 font=self.small_font, bg=NAVY, fg='#d0e2ee', anchor='w').pack(fill='x')
        self.large = tk.BooleanVar(value=False)
        ttk.Checkbutton(bar, text='Larger text', variable=self.large, command=self.resize_text).pack(side='right', padx=(8, 0))

    def resize_text(self):
        large = self.large.get()
        for f, size in [(self.body_font, 12), (self.bold_font, 12), (self.heading_font, 21), (self.small_font, 10)]:
            f.configure(size=size + (3 if large else 0))

    def page(self, name):
        frame = tk.Frame(self.content, bg=BG)
        frame.grid(row=0, column=0, sticky='nsew')
        self.pages[name] = frame
        return frame

    def show(self, name):
        for key, page in self.pages.items():
            if key == name:
                page.grid()
                page.tkraise()
            else:
                page.grid_remove()

    def label(self, parent, text, *, heading=False, muted=False, bg=BG, wrap=650):
        return tk.Label(parent, text=text, font=self.heading_font if heading else self.body_font,
                        bg=bg, fg=MUTED if muted else INK, justify='left', anchor='w', wraplength=wrap)

    def make_home(self):
        page = self.page('home')
        canvas = tk.Canvas(page, bg=BG, highlightthickness=0, takefocus=0)
        scroll = ttk.Scrollbar(page, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        inner = tk.Frame(canvas, bg=BG)
        win = canvas.create_window((0, 0), window=inner, anchor='nw')
        inner.bind('<Configure>', lambda _: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>', lambda event: canvas.itemconfigure(win, width=event.width))
        self.home_canvas = canvas
        self.label(inner, 'How can we help you today?', heading=True).pack(fill='x', pady=(0, 10))
        card = tk.Frame(inner, bg=WHITE, padx=16, pady=14, highlightbackground='#cbd7e1', highlightthickness=1)
        card.pack(fill='x', pady=(0, 12))
        self.summary = tk.Label(card, text='Your computer has not been checked yet.', font=self.bold_font,
                                bg=WHITE, fg=INK, anchor='w', justify='left', wraplength=650)
        self.summary.pack(fill='x')
        self.timestamp = self.label(card, 'Run a check to see the status of two built-in protections.', muted=True, bg=WHITE)
        self.timestamp.pack(fill='x', pady=(4, 10))
        self.status_labels = {}
        for key, (name, description) in CHECKS.items():
            row = tk.Frame(card, bg=WHITE)
            row.pack(fill='x', pady=5)
            left = tk.Frame(row, bg=WHITE)
            left.pack(side='left', fill='x', expand=True)
            tk.Label(left, text=name, font=self.bold_font, bg=WHITE, fg=INK, anchor='w').pack(fill='x')
            self.label(left, description, muted=True, bg=WHITE, wrap=440).pack(fill='x')
            result = tk.Label(row, text='Not checked', bg=WHITE, fg=MUTED, font=self.bold_font, wraplength=200, justify='right')
            result.pack(side='right', padx=(12, 0))
            self.status_labels[key] = result
        self.check_button = ttk.Button(card, text='Check my computer', style='Primary.TButton', command=self.start_check)
        self.check_button.pack(fill='x', pady=(12, 5))
        self.label(card, 'This is not a malware scan or a guarantee that the computer is safe.', muted=True, bg=WHITE).pack(fill='x')
        grid = tk.Frame(inner, bg=BG)
        grid.pack(fill='x', pady=(0, 10))
        for column in (0, 1):
            grid.grid_columnconfigure(column, weight=1, uniform='actions')
        actions = [
            ('Is this a scam?', 'Check a suspicious email, text or message.', lambda: self.open_scan(False)),
            ('Check a website', 'Look for warning signs in a pasted link.', lambda: self.open_scan(True)),
            ('Someone called me', 'Learn how to handle unexpected calls.', lambda: self.open_guide('phone')),
            ('Remote access', 'Learn what remote support software does.', lambda: self.open_guide('remote')),
            ('Someone I trust', 'Find out how to get trusted help.', lambda: self.open_guide('trusted')),
            ('I may have been scammed', 'Steps to protect your accounts and computer.', lambda: self.open_guide('emergency'))
        ]
        for i, (name, desc, command) in enumerate(actions):
            tile = tk.Frame(grid, bg=WHITE, padx=10, pady=10, highlightbackground='#cbd7e1', highlightthickness=1)
            tile.grid(row=i//2, column=i%2, sticky='nsew', padx=4, pady=4)
            ttk.Button(tile, text=name, command=command, style='Urgent.TButton' if i == 5 else 'TButton').pack(fill='x')
            self.label(tile, desc, bg=WHITE, muted=True, wrap=270).pack(fill='x', pady=(5, 0))

    def text_area(self, parent, height, readonly=False):
        box = tk.Frame(parent, bg=WHITE, highlightbackground='#b7c6d3', highlightthickness=1)
        text = tk.Text(box, height=height, wrap='word', font=self.body_font, bg=WHITE, fg=INK,
                       insertbackground=INK, padx=10, pady=10, relief='flat', undo=False)
        scroll = ttk.Scrollbar(box, orient='vertical', command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        text.pack(side='left', fill='both', expand=True)
        if readonly:
            text.configure(state='disabled')
        return box, text

    def make_scan(self):
        page = self.page('scan')
        self.scan_title = self.label(page, 'Is this a scam?', heading=True)
        self.scan_title.pack(fill='x', pady=(0, 8))
        self.scan_intro = self.label(page, '', muted=True)
        self.scan_intro.pack(fill='x', pady=(0, 8))
        box, self.message = self.text_area(page, 5)
        box.pack(fill='x')
        row = tk.Frame(page, bg=BG)
        row.pack(fill='x', pady=10)
        ttk.Button(row, text='Look for warning signs', style='Primary.TButton', command=self.analyze).pack(side='left')
        ttk.Button(row, text='Clear', command=self.clear).pack(side='left', padx=8)
        self.scan_summary = tk.Label(page, text='Ready to check', font=self.bold_font, fg=INK, bg=BG, anchor='w')
        self.scan_summary.pack(fill='x', pady=(0, 6))
        box, self.result = self.text_area(page, 8, readonly=True)
        box.pack(fill='both', expand=True)

    def open_scan(self, link):
        self.scan_title.configure(text='Check a website' if link else 'Is this a scam?')
        self.scan_intro.configure(text=('Paste a full website address (http:// or https://). We will not open it.' if link else 'Paste a suspicious email, text or message.') + ' Remove personal details first.')
        self.show('scan')
        self.message.focus_set()

    def make_guide(self):
        page = self.page('guide')
        self.guide_title = self.label(page, '', heading=True)
        self.guide_title.pack(fill='x', pady=(0, 10))
        box, self.guide_text = self.text_area(page, 12, readonly=True)
        box.pack(fill='both', expand=True)
        ttk.Button(page, text='I may have been scammed', style='Urgent.TButton', command=lambda: self.open_guide('emergency')).pack(anchor='w', pady=10)

    @staticmethod
    def replace_text(widget, value):
        widget.configure(state='normal')
        widget.delete('1.0', 'end')
        widget.insert('1.0', value)
        widget.configure(state='disabled')
        widget.yview_moveto(0)

    def open_guide(self, name):
        title, content = GUIDES[name]
        self.guide_title.configure(text=title)
        self.replace_text(self.guide_text, content)
        self.show('guide')
        self.guide_text.focus_set()

    def start_check(self):
        self.check_button.configure(state='disabled')
        self.summary.configure(text='Checking your computer...', fg=INK)
        self.timestamp.configure(text='Please keep this window open.')
        for label in self.status_labels.values():
            label.configure(text='Checking...', fg=MUTED)
        self.poll(self.pool.submit(check_security))

    def poll(self, job):
        if not job.done():
            self.after(150, lambda: self.poll(job))
            return
        try:
            results = job.result()
        except Exception:
            results = {}
        kinds = []
        for key, label in self.status_labels.items():
            value = results.get(key, UNKNOWN)
            kind = status_kind(value)
            kinds.append(kind)
            label.configure(text=value, fg={'good': GREEN, 'review': RED, 'unknown': AMBER}[kind])
        if 'review' in kinds:
            summary, color = 'At least one checked protection needs review.', RED
        elif 'unknown' in kinds:
            summary, color = 'Some protections could not be verified.', AMBER
        else:
            summary, color = 'Both checked protections report enabled.', GREEN
        self.summary.configure(text=summary, fg=color)
        self.timestamp.configure(text='Last checked: ' + datetime.now().strftime('%Y-%m-%d %I:%M %p'))
        self.check_button.configure(state='normal')

    def analyze(self):
        value = self.message.get('1.0', 'end').strip()
        if not value:
            self.scan_summary.configure(text='Enter a message or link first.', fg=AMBER)
            self.replace_text(self.result, '')
            return
        warnings = inspect_message(value)
        self.scan_summary.configure(text=f'{len(warnings)} warning sign(s) found' if warnings else 'No matching warning signs found', fg=RED if warnings else INK)
        findings = '\n\n'.join('• ' + w for w in warnings) if warnings else 'The current rules did not find a matching warning sign.'
        self.replace_text(self.result, findings + '\n\nThis does not establish whether a message or website is safe. Verify independently using a known phone number or website. Links are never opened.')

    def clear(self):
        self.message.delete('1.0', 'end')
        self.replace_text(self.result, '')
        self.scan_summary.configure(text='Ready to check', fg=INK)
        self.message.focus_set()

    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.destroy()

if __name__ == '__main__':
    Companion().mainloop()
