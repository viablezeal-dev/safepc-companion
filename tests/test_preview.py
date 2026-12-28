import unittest
from unittest.mock import patch
from scam_check import inspect_message
from app import Companion, SITUATIONS, GUIDES


class Preview(unittest.TestCase):
    def test_messages(self):
        for msg, expected in [
            ('Grandma, I was in an accident', 'family'),
            ('Move your money\nto a SAFE account', 'bank card'),
            ('Keep this a secret', 'isolate'),
            ('Computer blocked. Do not restart', 'pop-up'),
            ('Please read me the code', 'PIN'),
            ('https://bit.ly/test', 'shortened'),
            ('install AnyDesk', 'Remote access'),
        ]:
            self.assertIn(expected, str(inspect_message(msg)))
        self.assertEqual(inspect_message('Lunch on Sunday?'), [])

    def test_windows(self):
        root = Companion()
        self.addCleanup(root.close)
        root.geometry('760x600')
        root.update()
        root.show('situations')
        root.update()
        buttons = root.pages['situations'].winfo_children()[-1].winfo_children()
        self.assertEqual(len(buttons), 7)
        for button, case in zip(buttons, SITUATIONS):
            root.show('situations')
            root.update()
            self.assertGreater(button.winfo_height(), 30)
            button.invoke()
            root.update()
            self.assertIn(GUIDES[case[0]][1], root.guide_text.get('1.0', 'end'))
        root.open_scan(False)
        root.message.insert('1.0', 'Grandpa I need bail')
        root.analyze()
        root.update()
        self.assertIn('family', root.result.get('1.0', 'end'))
        root.message.insert('end', ' more')
        root.update()
        self.assertFalse(root.result.get('1.0','end').strip())
        root.open_scan(True)
        self.assertFalse(root.message.get('1.0','end').strip())

