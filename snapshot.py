"""User-selected Windows screen region. No clipboard, network or temporary image files."""
import ctypes as ct
from ctypes import wintypes as wt
import os
import struct
import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


def screen_region(x, y, width, height, *, window=None):
    """Read only the selected primary-display pixels as top-down RGB."""
    if os.name != 'nt':
        raise OSError('Windows required')
    user, gdi = ct.windll.user32, ct.windll.gdi32
    if (min(x, y) < 0 or min(width, height) < 1 or width * height > 16000000
            or x + width > user.GetSystemMetrics(0) or y + height > user.GetSystemMetrics(1)):
        raise ValueError('Invalid screen area')

    def api(lib, name, result, *args):
        fn = getattr(lib, name)
        fn.restype, fn.argtypes = result, args
        return fn

    H, I, P = wt.HANDLE, ct.c_int, ct.c_void_p
    acquire = api(user, 'GetDC', H, H)
    release = api(user, 'ReleaseDC', I, H, H)
    compatible = api(gdi, 'CreateCompatibleDC', H, H)
    bitmap = api(gdi, 'CreateCompatibleBitmap', H, H, I, I)
    select = api(gdi, 'SelectObject', H, H, H)
    blit = api(gdi, 'BitBlt', I, H, I, I, I, I, H, I, I, wt.DWORD)
    bits = api(gdi, 'GetDIBits', I, H, H, wt.UINT, wt.UINT, P, P, wt.UINT)
    dispose = api(gdi, 'DeleteObject', I, H)
    close = api(gdi, 'DeleteDC', I, H)
    dc = acquire(window)
    mem = img = old = None
    try:
        if dc:
            mem = compatible(dc)
        if mem:
            img = bitmap(dc, width, height)
        if img:
            old = select(mem, img)
        if not old or not blit(mem, 0, 0, width, height, dc, x, y, 0x00CC0020):
            raise OSError('Screen read failed')
        select(mem, old)
        old = None
        # BITMAPINFOHEADER: negative height requests top-down pixel order.
        header = ct.create_string_buffer(struct.pack('<IiiHH24x', 40, width, -height, 1, 32))
        data = ct.create_string_buffer(width * height * 4)
        if bits(mem, img, 0, height, data, ct.byref(header), 0) != height:
            raise OSError('Pixel conversion failed')
        raw = data.raw
        rgb = bytearray(width * height * 3)
        rgb[0::3], rgb[1::3], rgb[2::3] = raw[2::4], raw[1::4], raw[0::4]
        return f'P6\n{width} {height}\n255\n'.encode() + bytes(rgb)
    finally:
        if old:
            select(mem, old)
        if img:
            dispose(img)
        if mem:
            close(mem)
        if dc:
            release(window, dc)


def bounds(a, b, width, height):
    x, r = sorted(max(0, min(width, int(i))) for i in (a[0], b[0]))
    y, d = sorted(max(0, min(height, int(i))) for i in (a[1], b[1]))
    return x, y, r, d


def drag(canvas, width, height, finish):
    start = None

    def position(e):
        return canvas.canvasx(e.x), canvas.canvasy(e.y)

    def press(e):
        nonlocal start
        start = position(e)

    def move(e):
        canvas.delete('outline')
        if start:
            canvas.create_rectangle(*bounds(start, position(e), width, height),
                                    outline='#ef6823', width=3, tags='outline')

    def release(e):
        nonlocal start
        canvas.delete('outline')
        if start:
            rect = bounds(start, position(e), width, height)
            start = None
            finish(*rect)

    canvas.bind('<ButtonPress-1>', press)
    canvas.bind('<B1-Motion>', move)
    canvas.bind('<ButtonRelease-1>', release)


def read_png(root, path):
    with open(path, 'rb') as source:
        head = source.read(24)
        if len(head) != 24 or not head.startswith(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'):
            raise ValueError('Expected PNG')
        width, height = struct.unpack('>II', head[16:])
        if not (0 < width <= 12000 and 0 < height <= 12000 and width * height <= 16000000):
            raise ValueError('Image too large')
        data = head + source.read(32000000)
        if len(data) > 32000000:
            raise ValueError('File too large')
    return tk.PhotoImage(master=root, data=data, format='png')


def begin(root):
    if os.name == 'nt':
        choice = messagebox.askyesnocancel('Screen help',
            'Take a new picture of part of your screen?\n\nYes — select a screen area\nNo — open a PNG you already saved',
            parent=root, default='cancel')
        if choice is None:
            return
        if choice:
            select_region(root)
            return
    if sys.platform == 'darwin':
        messagebox.showinfo('Choose your screenshot',
            'Use Shift + Command + 4 to select an area, then choose the saved PNG. '
            'Your Mac keeps the original, which may sync to iCloud. Share only the edited copy.', parent=root)
    path = filedialog.askopenfilename(parent=root, title='Choose your own screenshot',
                                      filetypes=[('PNG image', '*.png')])
    if not path:
        return
    try:
        picture = read_png(root, path)
    except (OSError, ValueError, tk.TclError, MemoryError):
        messagebox.showerror('Cannot open picture', 'Try a smaller PNG screenshot.', parent=root)
        return
    Review(root, picture, path)


def select_region(root):
    if not messagebox.askokcancel('Choose a small area',
            'Close private windows first. SafePC will hide. On your main screen, drag a box around just the warning. '
            'Release to preview. Press Esc to cancel.\n\nNothing is saved or shared automatically.', parent=root):
        return
    overlay = tk.Toplevel(root)
    overlay.withdraw()
    width, height = root.winfo_screenwidth(), root.winfo_screenheight()

    def cancel(event=None):
        overlay.destroy()
        root.deiconify()
        root.lift()

    def capture(x, y, w, h):
        if not overlay.winfo_exists():
            return
        try:
            data = screen_region(x, y, w, h)
            picture = tk.PhotoImage(master=root, data=data, format='ppm')
        except (OSError, ValueError, tk.TclError, MemoryError):
            cancel()
            messagebox.showerror('Picture unavailable', 'Try a smaller area on your main screen.', parent=root)
            return
        cancel()
        Review(root, picture)

    def select(x, y, r, d):
        if r - x < 8 or d - y < 8:
            cancel()
            return
        overlay.withdraw()
        root.after(180, capture, x, y, r-x, d-y)

    overlay.overrideredirect(True)
    overlay.attributes('-topmost', True, '-alpha', 0.26)
    overlay.geometry(f'{width}x{height}+0+0')
    surface = tk.Canvas(overlay, bg='#0b1c32', cursor='crosshair', highlightthickness=0)
    surface.pack(fill='both', expand=True)
    drag(surface, width, height, select)
    overlay.bind('<Escape>', cancel)
    overlay.protocol('WM_DELETE_WINDOW', cancel)
    overlay.after(45000, cancel)
    root.withdraw()
    overlay.deiconify()
    overlay.focus_force()


class Review(tk.Toplevel):
    def __init__(self, root, picture, source=None):
        super().__init__(root)
        self.source = source
        self.picture = picture
        self.title('Review picture • SafePC Companion')
        self.transient(root)
        self.geometry(f'{min(940, root.winfo_screenwidth()-40)}x{min(680, root.winfo_screenheight()-100)}')
        self.configure(bg='#edf2f6')
        self.bind('<Escape>', lambda _: self.destroy())
        tk.Label(self, text='Drag over anything private to cover it in black.',
                 font=root.bold_font, bg='#15334b', fg='white', pady=10).pack(fill='x')
        buttons = ttk.Frame(self)
        buttons.pack(side='bottom', fill='x', pady=6)
        ttk.Button(buttons, text='Discard', command=self.destroy).pack(side='left')
        ttk.Button(buttons, text='Save PNG copy', style='Primary.TButton',
                   command=self.save).pack(side='right')
        tk.Label(self, text='Check all edges using the scroll bars. Hide codes, names and account details. '
                 'To start over, discard and take another picture.', wraplength=620, justify='left',
                 font=root.body_font, bg='#edf2f6', fg='#173047', pady=6).pack(fill='x')
        frame = ttk.Frame(self)
        frame.pack(fill='both', expand=True)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        w, h = picture.width(), picture.height()
        view = tk.Canvas(frame, cursor='crosshair', bg='#34485a', highlightthickness=0,
                         scrollregion=(0, 0, w, h))
        view.grid(row=0, column=0, sticky='nsew')
        view.create_image(0, 0, anchor='nw', image=picture)
        for axis, direction, row, column in [('x', 'horizontal', 1, 0), ('y', 'vertical', 0, 1)]:
            bar = ttk.Scrollbar(frame, orient=direction, command=getattr(view, axis+'view'))
            bar.grid(row=row, column=column, sticky='nsew')
            view.configure(**{axis+'scrollcommand': bar.set})
        drag(view, w, h, self.cover)
        self.grab_set()
        self.focus_set()

    def cover(self, x, y, right, bottom):
        if right > x and bottom > y:
            self.picture.put('#000000', to=(x, y, right, bottom))

    def save(self):
        if not messagebox.askyesno('Ready to save?',
                'Is every private detail hidden? A copy stays in the folder you choose. '
                'Cloud folders may sync. No email will be sent.', parent=self, default='no'):
            return
        path = filedialog.asksaveasfilename(parent=self, defaultextension='.png',
            filetypes=[('PNG image', '*.png')], initialfile='Help-picture.png')
        if not path:
            return
        if not path.lower().endswith('.png'):
            messagebox.showerror('Choose a PNG', 'Use a filename ending in .png.', parent=self)
            return
        try:
            if self.source and Path(path).exists() and os.path.samefile(self.source, path):
                messagebox.showerror('Choose another name', 'Save a new copy. The original stays unchanged.', parent=self)
                return
            self.picture.write(path, format='png')
        except (OSError, tk.TclError):
            messagebox.showerror('Unable to save', 'Choose a writable folder and try again.', parent=self)
            return
        messagebox.showinfo('Copy saved', 'Nothing was sent. Attach the saved PNG yourself only if you want to.', parent=self)
        self.destroy()
