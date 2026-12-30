import unittest

from ai_service.text_processor import analyser, nettoyer


class TextTest(unittest.TestCase):
    def test_html_and_spaces_are_removed(self):
        self.assertEqual(nettoyer("<b>Sac</b>   noir"), "Sac noir")

    def test_keywords_skip_stop_words(self):
        self.assertEqual(analyser("le sac et le sac")["mots_cles"], ["sac"])


if __name__ == "__main__":
    unittest.main()
