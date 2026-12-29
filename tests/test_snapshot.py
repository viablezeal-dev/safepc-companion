import os
import tempfile
import tkinter as tk
from pathlib import Path
import unittest
from unittest.mock import patch
import snapshot
from app import Companion


class Pictures(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.root = Companion()
        self.addCleanup(self.root.close)
        self.root.update()
        self.original = self.folder / 'original.png'
        picture = tk.PhotoImage(master=self.root, width=40, height=30)
        picture.put('#ed931a', to=(0, 0, 40, 30))
        picture.write(str(self.original), format='png')

    def test_export(self):
        picture = snapshot.read_png(self.root, self.original)
        review = snapshot.Review(self.root, picture, self.original)
        self.root.update()
        rect = snapshot.bounds((30, 18), (-4, 2), 40, 30)
        self.assertEqual(rect, (0, 2, 30, 18))
        review.cover(*rect)
        target = self.folder / 'redacted.png'
        with patch('snapshot.messagebox.askyesno', return_value=True), \
                patch('snapshot.filedialog.asksaveasfilename', return_value=str(target)), \
                patch('snapshot.messagebox.showinfo'):
            review.save()
        result = snapshot.read_png(self.root, target)
        for x in range(40):
            for y in range(30):
                expected = (0, 0, 0) if x < 30 and 2 <= y < 18 else (237, 147, 26)
                self.assertEqual(result.get(x, y), expected)
        self.assertEqual(snapshot.read_png(self.root, self.original).get(2, 5), (237, 147, 26))

    def test_cancel_and_protect_source(self):
        picture = snapshot.read_png(self.root, self.original)
        review = snapshot.Review(self.root, picture, self.original)
        review.cover(0, 0, 40, 30)
        with patch('snapshot.messagebox.askyesno', return_value=False), \
                patch('snapshot.filedialog.asksaveasfilename') as save:
            review.save()
            save.assert_not_called()
        with patch('snapshot.messagebox.askyesno', return_value=True), \
                patch('snapshot.filedialog.asksaveasfilename', return_value=str(self.original)), \
                patch('snapshot.messagebox.showerror') as error:
            review.save()
            error.assert_called_once()
        review.destroy()
        self.assertEqual(snapshot.read_png(self.root, self.original).get(1, 1), (237, 147, 26))

    def test_malformed(self):
        bad = self.folder / 'fake.png'
        bad.write_bytes(b'not an image')
        with self.assertRaises(ValueError):
            snapshot.read_png(self.root, bad)

    @unittest.skipUnless(os.name == 'nt', 'Windows capture')
    def test_windows_pixels(self):
        # Read only our synthetic test widget, never the desktop.
        paint = tk.Frame(self.root, bg='#ed931a', width=80, height=80)
        paint.place(x=0, y=0)
        paint.lift()
        self.root.update()
        raw = snapshot.screen_region(1, 1, 20, 20, window=paint.winfo_id())
        picture = tk.PhotoImage(master=self.root, data=raw, format='ppm')
        self.assertEqual(picture.get(3, 3), (237, 147, 26))

    @unittest.skipUnless(os.name == 'nt', 'Windows capture')
    def test_capture_cancel(self):
        with patch('snapshot.messagebox.askokcancel', return_value=True), \
                patch('snapshot.screen_region') as capture:
            snapshot.select_region(self.root)
            self.root.update()
            overlay = next(c for c in self.root.winfo_children() if isinstance(c, tk.Toplevel))
            overlay.event_generate('<Escape>')
            self.root.update()
            capture.assert_not_called()
            self.assertTrue(self.root.winfo_viewable())

    def test_mac_draft(self):
        self.root.contact = dict(name='Pat', email='test@example.org', phone='')
        with patch('app.sys.platform', 'darwin'), patch('app.subprocess.run') as run:
            self.root.open_draft()
            self.assertEqual(run.call_args.args[0][0], '/usr/bin/open')
            self.assertTrue(run.call_args.args[0][1].startswith('mailto:test@example.org?'))
