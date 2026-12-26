import unittest
from calcula import media

class Media(unittest.TestCase):
    def test_con_decimales(self):
        self.assertEqual(media([7, 8]), 7.5)
