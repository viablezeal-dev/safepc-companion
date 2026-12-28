import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit, parse_qs
import trusted
from app import Companion


class ContactTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'contact.json'
        mock = patch('trusted.contact_path', return_value=self.path)
        mock.start()
        self.addCleanup(mock.stop)

    def test_invalid(self):
        for email in ('x@y.com?bcc=z@example.org', 'x@y.com\nBcc:me', 'a@b.com,b@c.com', ''):
            with self.assertRaises(ValueError):
                trusted.validate('Sam', '', email)

    def test_storage(self):
        c = trusted.validate('Sam', '555-555-0100')
        trusted.save_contact(c)
        self.assertEqual(trusted.read_contact(), c)
        trusted.save_contact(None)
        self.assertIsNone(trusted.read_contact())

    @patch('app.sys.platform', 'win32')
    @patch('app.os.startfile', create=True)
    def test_draft(self, launch):
        root = Companion()
        self.addCleanup(root.close)
        root.geometry('760x600')
        root.large.set(True)
        root.resize_text()
        root.open_scan(False)
        root.message.insert('end', 'private info 987654')
        root.ask('scan')
        root.update()
        self.assertTrue(root.remove_helper.winfo_ismapped())
        root.fields['name'].insert(0, 'Sam')
        root.fields['email'].insert(0, 'sample+tag@example.org')
        root.save_helper()
        root.update()
        self.assertTrue(root.mail_button.winfo_ismapped())
        launch.assert_not_called()
        root.mail_button.invoke()
        uri = launch.call_args.args[0]
        self.assertNotIn('987654', uri + self.path.read_text())
        self.assertEqual(parse_qs(urlsplit(uri).query)['body'], [trusted.request_text('scan')])
        root.ask('code')
        self.assertIn('security code', root.preview.cget('text'))
        launch.side_effect = OSError
        root.open_draft()
        self.assertIn('Copy', root.help_note.cget('text'))
        with patch('app.messagebox.askyesno', return_value=True):
            root.forget_helper()
        self.assertFalse(self.path.exists())

