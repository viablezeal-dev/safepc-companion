import unittest
import tkinter as tk
from unittest.mock import patch
from app import Companion
from device_checks import mac_status, UNKNOWN, running_support, support_text
from qr_reader import decode, explain
from scam_check import inspect_message

# Generated locally from the inert test string https://bit.ly/demo. Never opened.
GRID = '11111110110011101011001111111/10000010001001110010101000001/10111010011110100111101011101/10111010110100000101101011101/10111010100110000101101011101/10000010100110001101001000001/11111110101010101010101111111/00000000110001011000000000000/10001011100111000001111111001/11111001010111101011001111111/11001010101000001101000110001/00101001010010100111111011011/10000011110011111010110000010/10101101000100000101111011111/00110011011101110010110101101/00001001111111011001101000011/00011011000011000000100100010/10111000110101101010001111011/00100010111000001100100000101/00110101000010100110100110011/11100011001011111010111111001/00000000110000000101100010001/11111110110111110011101011101/10000010000101011001100010000/10111010110001000001111111000/10111010000111101010110000010/10111010001111001101010001111/10000010010001100110101111011/11111110101110111010100011010'


class ExtraChecks(unittest.TestCase):
    def test_invoice(self):
        for text in ('Your subscription renewed. Call to cancel.', 'Invoice: please dial our helpline',
                     'Your account was charged. Not you?'):
            self.assertIn('Unexpected bill', str(inspect_message(text)))
        self.assertIn('supplier', str(inspect_message('Invoice: updated bank details')))
        self.assertEqual(inspect_message('The invoice is ready for next week.'), [])

    def test_mac(self):
        with patch('device_checks.run_local', side_effect=['FileVault is On.', 'Firewall is disabled. (State = 0)']):
            self.assertEqual(list(mac_status().values()), ['Enabled', 'Disabled / review needed'])
        with patch('device_checks.run_local', side_effect=['FileVault is Off.', 'Firewall is enabled. (State = 1)']):
            self.assertEqual(list(mac_status().values()), ['Disabled / review needed', 'Enabled'])
        with patch('device_checks.run_local', return_value='unknown status'):
            self.assertEqual(set(mac_status().values()), {UNKNOWN})

    def test_remote(self):
        with patch('device_checks.sys.platform', 'darwin'), patch('device_checks.run_local',
                return_value='/Applications/AnyDesk.app/Contents/MacOS/AnyDesk\n/usr/bin/other'):
            self.assertEqual(running_support(), ['AnyDesk'])
        with patch('device_checks.sys.platform', 'win32'), patch('device_checks.run_local',
                return_value='"TeamViewer.exe","451"\n"QuickAssist.exe","12"\n"Private.exe","156"'):
            self.assertEqual(running_support(), ['Quick Assist', 'TeamViewer'])
        with patch('device_checks.run_local', return_value=''):
            self.assertIsNone(running_support())
        self.assertIn('cannot tell', support_text([]))

    def test_private_payloads(self):
        for item in ('WIFI:T:WPA;P:secret;', 'file:///secret', 'tel:secret', 'javascript:secret',
                     'https://example.org/secret', 'https://secret@site.test/a'):
            self.assertNotIn('secret', explain(item))
        self.assertIn('site.test', explain('https://bank.test@site.test'))
        self.assertIn('shortened', explain('https://bit.ly/demo'))

    def test_screen(self):
        root = Companion()
        self.addCleanup(root.close)
        root.geometry('760x600')
        root.large.set(True)
        root.resize_text()
        root.update()
        buttons = root.pages['home'].winfo_children()[-1].winfo_children()
        self.assertEqual(len(buttons), 6)
        for button in buttons:
            self.assertGreater(button.winfo_height(), 40)
        img = tk.PhotoImage(master=root, width=29, height=29)
        img.put(' '.join('{'+' '.join('#000' if b == '1' else '#fff' for b in row)+'}'
                         for row in GRID.split('/')))
        self.assertEqual(decode(img.zoom(3)), 'https://bit.ly/demo')
        with patch('app.messagebox.askokcancel', return_value=True), \
                patch('app.filedialog.askopenfilename', return_value='sample.png'), \
                patch('snapshot.read_png', return_value=img):
            buttons[3].invoke()
            self.assertIn('shortened', root.guide_text.get('1.0', 'end'))
        img.put('#fff' if img.get(28, 28)[0] == 0 else '#000', to=(28, 28))
        with self.assertRaises(ValueError):
            decode(img)
