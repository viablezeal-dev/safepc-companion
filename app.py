"""SafePC Companion 0.6.0 development preview."""
import snapshot
import qr_reader
from tkinter import filedialog
from device_checks import MAC_CHECKS, mac_status, running_support, support_text
import sys
import subprocess
import tkinter as tk
import os, trusted
from tkinter import messagebox
from tkinter import ttk, font
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from scam_check import inspect_message
from health import check_security, UNKNOWN

VERSION = '0.6.0'
BG, NAVY, INK, MUTED, WHITE = '#edf2f6', '#15334b', '#173047', '#45596b', '#ffffff'
GREEN, AMBER, RED = '#176846', '#815300', '#a32525'

CHECKS = {
    'Microsoft Defender real-time protection': (
        'Microsoft Defender', 'Built-in protection against harmful software. Other antivirus products may be active.'),
    'Windows Firewall profiles': (
        'Windows Firewall', 'Helps control network connections to and from your computer.')
}

if sys.platform == 'darwin':
    CHECKS = MAC_CHECKS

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

SITUATIONS = [
    [
        "money",
        "Move money to keep it safe",
        "Leave your money where it is",
        "Hang up. Call the number on your bank card. Ask whether there is a problem with your account.",
        "If you sent money, contact your bank or payment provider immediately and ask if they can stop or reverse it."
    ],
    [
        "family",
        "Help a relative in trouble",
        "Call your relative yourself",
        "Even a familiar voice can be imitated. Hang up and use the number you already have saved. If they don’t answer, try another family member.",
        "Do not send money while you check. If someone is in immediate danger, call emergency services."
    ],
    [
        "popup",
        "Call a number on a pop-up",
        "Don’t call the number",
        "A web page can imitate a Windows warning. Do not click buttons inside the warning. Press Alt + F4 to close the active window.",
        "If the browser asks to restore tabs, decline. If you gave someone access, choose “I need help now” above."
    ],
    [
        "code",
        "Read out a security code",
        "Keep the code private",
        "End the call or chat. Open the official app yourself to check your account. Do not approve unexpected sign-in requests.",
        "Already shared a code? Contact the account provider immediately using a trusted device. Ask them to secure the account and sign out other sessions."
    ],
    [
        "control",
        "Let someone control my PC",
        "Don’t give access",
        "End the call. Do not install software or give the caller an access code.",
        "If they already have control, unplug the network cable or turn off Wi-Fi. Use a different device to contact your bank and a technician you trust."
    ],
    [
        "gift",
        "Pay with gift cards",
        "Keep the card numbers private",
        "Do not read out the numbers or send photos of the cards. End the conversation.",
        "Already shared them? Call the gift card company immediately using the number printed on the card. Ask for a refund and keep the card and receipt."
    ],
    [
        "other",
        "Something else or I’m unsure",
        "Give yourself time",
        "You can say “I need to check this myself. Goodbye.” Hang up or stop replying.",
        "Ask someone you trust to check with you. Use contact details you already know, even if the caller ID looks familiar."
    ]
]

for key, question, title, first, followup in SITUATIONS:
    if key == 'popup' and sys.platform == 'darwin':
        first = 'A web page can imitate a Mac security warning. Do not click buttons inside it. Press Command + W to close the tab.'
    GUIDES[key] = (title, first + '\n\n' + followup)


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
        ttk.Button(nav, text='Check text', command=lambda: self.open_scan(False)).pack(side='left', padx=8)
        ttk.Button(nav, text='Screen help', command=lambda: snapshot.begin(self)).pack(side='left')
        ttk.Button(nav, text='I need help now', style='Urgent.TButton', command=lambda: self.open_guide('emergency')).pack(side='right')
        tk.Label(self, text='Private by design. No links are opened and no computer settings are changed.',
                 font=self.small_font, fg=MUTED, bg=BG, anchor='w').pack(side='bottom', fill='x', padx=20, pady=10)
        self.content = tk.Frame(self, bg=BG)
        self.content.pack(fill='both', expand=True, padx=20)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)
        self.pages = {}
        self.make_home()
        self.make_device()
        self.make_situations()
        self.make_scan()
        self.make_guide()
        self.make_help()
        self.refresh_helper()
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

    def make_help(self):
        self.topic = None
        self.contact = None
        self.contact_error = ''
        try:
            self.contact = trusted.read_contact()
        except (ValueError, OSError):
            self.contact_error = 'Saved contact unavailable. Check the details again.'
        page = self.page('setup')
        self.label(page, 'Choose someone you know', heading=True).pack(fill='x')
        self.label(page, 'Use details you already know. Never add someone at a caller’s request.').pack(fill='x')
        self.fields = {}
        for key, title in [('name', 'First name'), ('phone', 'Phone'), ('email', 'Email')]:
            row = tk.Frame(page, bg=BG)
            row.pack(fill='x', pady=4)
            self.label(row, title).pack(side='left')
            field = ttk.Entry(row, font=self.body_font, width=38)
            field.pack(side='right', fill='x', expand=True, padx=(12, 0))
            self.fields[key] = field
        self.label(page, 'Add a phone number, email, or both. Saved as plain text in your user profile.', muted=True).pack(fill='x')
        self.setup_note = self.label(page, '')
        self.setup_note.configure(fg=RED)
        self.setup_note.pack(fill='x', pady=4)
        row = tk.Frame(page, bg=BG)
        row.pack(fill='x')
        ttk.Button(row, text='Save contact', style='Primary.TButton', command=self.save_helper).pack(side='left')
        ttk.Button(row, text='Cancel', command=lambda: self.show('home')).pack(side='left', padx=5)
        self.remove_helper = ttk.Button(row, text='Forget contact', command=self.forget_helper)
        self.remove_helper.pack(side='right')
        page = self.page('help')
        self.help_title = self.label(page, '', heading=True)
        self.help_title.pack(fill='x')
        self.destination = self.label(page, '')
        self.destination.pack(fill='x', pady=4)
        self.preview = self.label(page, '', bg=WHITE)
        self.preview.configure(padx=12, pady=10)
        self.preview.pack(fill='x')
        self.help_note = self.label(page, '', muted=True)
        self.help_note.pack(fill='x', pady=6)
        row = tk.Frame(page, bg=BG)
        row.pack(fill='x')
        self.mail_button = ttk.Button(row, text='Open email draft', style='Primary.TButton', command=self.open_draft)
        self.mail_button.pack(side='left')
        ttk.Button(row, text='Copy message', command=self.copy_request).pack(side='left', padx=5)
        ttk.Button(row, text='Edit contact', command=self.edit_helper).pack(side='right')
        ttk.Button(page, text='Review a screenshot', command=lambda: snapshot.begin(self)).pack(anchor='w', pady=6)

    def edit_helper(self):
        for key, field in self.fields.items():
            field.delete(0, 'end')
            field.insert(0, (self.contact or {}).get(key, ''))
        self.setup_note.configure(text=self.contact_error)
        self.remove_helper.configure(state='normal' if self.contact or self.contact_error else 'disabled')
        self.show('setup')
        self.fields['name'].focus_set()

    def save_helper(self):
        try:
            contact = trusted.validate(**{k: f.get() for k, f in self.fields.items()})
            trusted.save_contact(contact)
        except ValueError as exc:
            self.setup_note.configure(text=str(exc))
            return
        except OSError:
            self.setup_note.configure(text='Could not save. Check folder permissions.')
            return
        self.contact = contact
        self.contact_error = ''
        self.refresh_helper()
        self.ask(self.topic)

    def forget_helper(self):
        if not messagebox.askyesno('Forget contact?', 'Remove this contact from SafePC Companion?', parent=self):
            return
        try:
            trusted.save_contact(None)
        except OSError:
            self.setup_note.configure(text='Unable to remove this contact.')
            return
        self.contact = None
        self.contact_error = ''
        self.refresh_helper()
        self.show('home')

    def refresh_helper(self):
        name = self.contact['name'] if self.contact else ''
        self.helper_button.configure(text=f'Ask {name} for help' if name else 'Set up a trusted person')

    def ask(self, topic=None):
        self.topic = topic
        if not self.contact:
            self.edit_helper()
            return
        c = self.contact
        self.help_title.configure(text='Ask ' + c['name'] + ' for help')
        lines = []
        if c['phone']:
            lines.append('Call from your phone • ' + c['phone'])
        if c['email']:
            lines.append('Email to ' + c['email'])
        self.destination.configure(text='\n'.join(lines))
        self.preview.configure(text=trusted.SUBJECT + '\n' + trusted.request_text(topic))
        self.help_note.configure(text='Check the address before sending. Nothing has been sent.' if c['email']
                                 else 'Call directly or copy the message into your texting app.')
        self.mail_button.configure(state='normal' if c['email'] else 'disabled')
        self.show('help')

    def open_draft(self):
        if not self.contact or not self.contact['email']:
            return
        try:
            uri = trusted.draft_uri(self.contact['email'], self.topic)
            if sys.platform == 'darwin':
                subprocess.run(['/usr/bin/open', uri], check=True, timeout=8)
            else:
                os.startfile(uri)
            self.help_note.configure(text='Check your email app. If it did not open, use Copy message.')
        except (OSError, AttributeError, ValueError, subprocess.SubprocessError):
            self.help_note.configure(text='Could not open email. Use Copy message instead.')

    def copy_request(self):
        try:
            self.clipboard_clear()
            self.clipboard_append(trusted.request_text(self.topic))
            self.help_note.configure(text='Copied. Paste into a message to your trusted person.')
        except tk.TclError:
            self.help_note.configure(text='Could not copy. Please use the text above.')
    def make_home(self):
        page = self.page('home')
        self.label(page, 'What do you need help with?', heading=True).pack(fill='x')
        grid = tk.Frame(page, bg=BG)
        grid.pack(fill='both', expand=True, pady=6)
        actions = [
            ('Check a message or bill', lambda: self.open_scan(False)),
            ('A call or pop-up', lambda: self.show('situations')),
            ('Check a website', lambda: self.open_scan(True)),
            ('Check a QR code', self.check_qr),
            ('Trusted person', self.ask),
            ('Computer & remote access', lambda: self.show('device')),
        ]
        for i, (title, action) in enumerate(actions):
            col, row = i % 2, i // 2
            grid.columnconfigure(col, weight=1, uniform='home')
            grid.rowconfigure(row, weight=1, uniform='home')
            button = tk.Button(grid, text=title, command=action, font=self.bold_font,
                               bg=NAVY if row == 0 else WHITE, fg=WHITE if row == 0 else NAVY,
                               activebackground='#c9ece4', activeforeground=NAVY,
                               highlightcolor=GREEN, highlightthickness=2, relief='flat', wraplength=260)
            button.grid(column=col, row=row, padx=5, pady=5, sticky='nsew')
            button.bind('<Return>', lambda event: event.widget.invoke())
            if i == 4:
                self.helper_button = button

    def check_qr(self):
        if not messagebox.askokcancel('Check a QR code',
                'Choose a PNG screenshot containing just one square black-and-white code. '
                'This offline check does not open the link. It cannot verify who made it.', parent=self):
            return
        path = filedialog.askopenfilename(parent=self, title='Choose a cropped QR screenshot',
                                          filetypes=[('PNG screenshot', '*.png')])
        if not path:
            return
        try:
            content = qr_reader.explain(qr_reader.decode(snapshot.read_png(self, path)))
        except (OSError, ValueError, MemoryError, tk.TclError):
            content = ('Could not read this code. Try a smaller, straight screenshot of just the code '
                       'with a plain white border. Some codes are unsupported. '
                       'Nothing was opened. Use a website you already know.')
        self.guide_key = 'qr'
        self.guide_title.configure(text='QR code check')
        self.replace_text(self.guide_text, content)
        self.show('guide')

    def check_support(self):
        self.remote_button.configure(state='disabled')
        self.remote_info.configure(text='Checking running app names…')
        job = self.pool.submit(running_support)

        def finish():
            if not job.done():
                self.after(100, finish)
                return
            self.remote_button.configure(state='normal')
            self.remote_info.configure(text=support_text(None if job.exception() else job.result()))
        finish()

    def make_device(self):
        page = self.page('device')
        canvas = tk.Canvas(page, bg=BG, highlightthickness=0, takefocus=0)
        scroll = ttk.Scrollbar(page, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        inner = tk.Frame(canvas, bg=BG)
        win = canvas.create_window((0, 0), window=inner, anchor='nw')
        inner.bind('<Configure>', lambda _: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>', lambda event: canvas.itemconfigure(win, width=event.width))
        self.label(inner, 'Computer & remote access', heading=True).pack(fill='x', pady=(0, 6))
        self.remote_button = ttk.Button(inner, text='Check running remote support apps', command=self.check_support)
        self.remote_button.pack(fill='x')
        self.remote_info = self.label(inner, 'Checks common app names on this computer only. Nothing is stopped or removed.')
        self.remote_info.pack(fill='x', pady=5)
        ttk.Button(inner, text='Someone wants access to my computer',
                   command=lambda: self.open_guide('remote')).pack(fill='x', pady=(0, 10))
        card = tk.Frame(inner, bg=WHITE, padx=16, pady=14, highlightbackground='#cbd7e1', highlightthickness=1)
        card.pack(fill='x', pady=(0, 12))
        if sys.platform not in ('win32', 'darwin'):
            card.pack_forget()
            self.label(inner, 'Computer checks require Windows or macOS. You can still check messages and review screenshots.', muted=True).pack(fill='x')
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

    def make_situations(self):
        page = self.page('situations')
        self.label(page, 'What are they asking you to do?', heading=True).pack(fill='x')
        self.label(page, 'You can hang up or stop replying while you check.').pack(fill='x', pady=6)
        grid = tk.Frame(page, bg=BG)
        grid.pack(fill='both', expand=True)
        for col in range(2):
            grid.columnconfigure(col, weight=1, uniform='options')
        for i, (key, question, *_) in enumerate(SITUATIONS):
            grid.rowconfigure(i // 2, weight=1)
            button = tk.Button(grid, text=question, font=self.bold_font, fg=NAVY,
                               bg=WHITE, activebackground='#dbe8f0', relief='flat',
                               highlightthickness=2, highlightcolor=NAVY, wraplength=290,
                               command=lambda k=key: self.open_guide(k))
            button.grid(row=i // 2, column=i % 2, sticky='nsew', padx=4, pady=4,
                        columnspan=2 if i == len(SITUATIONS)-1 else 1)
            button.bind('<Configure>', lambda e: e.widget.configure(wraplength=max(80, e.width-24)))
            button.bind('<Return>', lambda e: e.widget.invoke())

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
        ttk.Button(row, text='Ask for help', command=lambda: self.ask('scan')).pack(side='left')
        self.message.bind('<<Modified>>', self.reset_result)
        self.scan_summary = tk.Label(page, text='Ready to check', font=self.bold_font, fg=INK, bg=BG, anchor='w')
        self.scan_summary.pack(fill='x', pady=(0, 6))
        box, self.result = self.text_area(page, 8, readonly=True)
        box.pack(fill='both', expand=True)

    def open_scan(self, link):
        self.clear()
        self.scan_title.configure(text='Check a website' if link else 'Is this a scam?')
        self.scan_intro.configure(text=('Paste a full website address (http:// or https://). We will not open it.' if link else 'Paste a suspicious email, text or message.') + ' Remove personal details first.')
        self.show('scan')
        self.message.focus_set()

    def make_guide(self):
        page = self.page('guide')
        row = tk.Frame(page, bg=BG)
        row.pack(fill='x')
        ttk.Button(row, text='Call or pop-up help', command=lambda: self.show('situations')).pack(side='left')
        ttk.Button(row, text='Ask for help', command=lambda: self.ask(self.guide_key)).pack(side='right')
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
        self.guide_key = name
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
        self.poll(self.pool.submit(mac_status if sys.platform == 'darwin' else check_security))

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

    def reset_result(self, event):
        if self.message.edit_modified():
            self.message.edit_modified(False)
            self.replace_text(self.result, '')
            self.scan_summary.configure(text='Ready to check', fg=INK)

    def analyze(self):
        self.message.edit_modified(False)
        value = self.message.get('1.0', 'end').strip()
        if not value:
            self.scan_summary.configure(text='Enter a message or link first.', fg=AMBER)
            self.replace_text(self.result, '')
            return
        warnings = inspect_message(value)
        self.scan_summary.configure(text=f'{len(warnings)} warning sign(s) found' if warnings else 'No match. This could still be a scam.', fg=RED if warnings else INK)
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
    if os.name == 'nt':
        # Keep Tk selection coordinates and native screen pixels in the same units.
        snapshot.ct.windll.user32.SetProcessDPIAware()
    root = Companion()
    if sys.argv[1:] == ['--self-test']:
        root.update()
        assert len(root.pages['home'].winfo_children()) >= 2
        root.open_scan(False)
        root.message.insert('1.0', 'Invoice: call to cancel renewal')
        root.analyze()
        assert 'Unexpected bill' in root.result.get('1.0', 'end')
        root.close()
    else:
        root.mainloop()

