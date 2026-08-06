import unittest
import os
import json
import tempfile
import sys
import zipfile
import xml.etree.ElementTree as ET

# Add current directory and lehrer_schueler_programme directory to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

LEHRER_SCHUELER_DIR = os.path.join(BASE_DIR, "lehrer_schueler_programme")
if LEHRER_SCHUELER_DIR not in sys.path:
    sys.path.insert(0, LEHRER_SCHUELER_DIR)

import main as vokabel_main
import crypto_helper
import schueler


class TestVokabeltrainer(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

    def test_encryption_decryption_roundtrip(self):
        original_text = "Hallo Welt! Umlaute: äöü - Special: 12345! @#$%"
        encrypted = vokabel_main.chiffriere(original_text)
        decrypted = vokabel_main.dechiffriere(encrypted)
        self.assertEqual(original_text, decrypted)

    def test_hmac_signature_calculation(self):
        sample_list = [
            {"en": "apple", "de": "Apfel", "score_prozent": 0, "abfragen": 0},
            {"en": "house", "de": "Haus", "score_prozent": 100, "abfragen": 1}
        ]
        sig1 = vokabel_main.berechne_signatur(sample_list)
        self.assertTrue(isinstance(sig1, str))
        self.assertEqual(len(sig1), 64) # SHA256 hex string length

        # Modified list should yield a different signature
        modified_list = [
            {"en": "apple", "de": "Apfel", "score_prozent": 0, "abfragen": 0},
            {"en": "house", "de": "Haus", "score_prozent": 50, "abfragen": 2}
        ]
        sig2 = vokabel_main.berechne_signatur(modified_list)
        self.assertNotEqual(sig1, sig2)

    def test_duplicates_and_validation(self):
        vokabel_main.vokabelliste = [
            {"en": "cat", "de": "Katze"},
            {"en": "dog", "de": "Hund"}
        ]
        self.assertTrue(vokabel_main.ist_duplikat("CAT", "Katze "))
        self.assertTrue(vokabel_main.ist_duplikat("dog", "hund"))
        self.assertFalse(vokabel_main.ist_duplikat("bird", "Vogel"))

        vokabel_main.vokabelliste = [
            {"en": "cat", "de": "Katze"},
            {"en": "Cat", "de": "katze"},
            {"en": "dog", "de": "Hund"}
        ]
        cleaned = vokabel_main.duplikate_bereinigen()
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(cleaned[0]["en"], "cat")
        self.assertEqual(cleaned[1]["en"], "dog")

    def test_language_detection(self):
        res_en = vokabel_main.erkenne_sprache("The quick brown fox jumps over the lazy dog")
        self.assertEqual(res_en, "Englisch")
        res_short = vokabel_main.erkenne_sprache("cat")
        self.assertEqual(res_short, "Englisch")

    def test_text_and_csv_import(self):
        # Create a test TXT file
        txt_path = os.path.join(self.temp_dir.name, "test_vokabeln.txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("table - Tisch\n")
            f.write("chair - Stuhl\n")
            f.write("window - Fenster\n")

        voks_txt = vokabel_main.datei_importieren_universal(txt_path)
        self.assertEqual(len(voks_txt), 3)
        self.assertEqual(voks_txt[0]["en"], "table")
        self.assertEqual(voks_txt[0]["de"], "Tisch")

        # Create a test CSV file
        csv_path = os.path.join(self.temp_dir.name, "test_vokabeln.csv")
        with open(csv_path, "w", encoding="utf-8") as f:
            f.write("Englisch;Deutsch\n")
            f.write("sun;Sonne\n")
            f.write("moon;Mond\n")

        voks_csv = vokabel_main.datei_importieren_universal(csv_path)
        self.assertEqual(len(voks_csv), 2)
        self.assertEqual(voks_csv[0]["en"], "sun")
        self.assertEqual(voks_csv[0]["de"], "Sonne")

    def test_docx_xml_import(self):
        # Generate a minimal synthetic .docx (ZIP with word/document.xml)
        docx_path = os.path.join(self.temp_dir.name, "test_vokabeln.docx")
        
        xml_content = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
        <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
          <w:body>
            <w:tbl>
              <w:tr>
                <w:tc><w:p><w:r><w:t>Englisch</w:t></w:r></w:p></w:tc>
                <w:tc><w:p><w:r><w:t>Deutsch</w:t></w:r></w:p></w:tc>
              </w:tr>
              <w:tr>
                <w:tc><w:p><w:r><w:t>book</w:t></w:r></w:p></w:tc>
                <w:tc><w:p><w:r><w:t>Buch</w:t></w:r></w:p></w:tc>
              </w:tr>
            </w:tbl>
          </w:body>
        </w:document>"""

        with zipfile.ZipFile(docx_path, "w") as z:
            z.writestr("word/document.xml", xml_content)

        voks_docx = vokabel_main.datei_importieren_universal(docx_path)
        self.assertEqual(len(voks_docx), 1)
        self.assertEqual(voks_docx[0]["en"], "book")
        self.assertEqual(voks_docx[0]["de"], "Buch")

    def test_crypto_helper_student_results(self):
        results_data = {
            "schueler_name": "Max Mustermann",
            "punkte": 8,
            "gesamt": 10,
            "alle_antworten": [
                {"gefragt": "book", "richtig": "Buch", "schueler": "Buch", "bewertung": "Richtig"}
            ]
        }
        res_file = os.path.join(self.temp_dir.name, "result.json")
        crypto_helper.encrypt_results(results_data, res_file)
        self.assertTrue(os.path.exists(res_file))

        decrypted = crypto_helper.decrypt_results(res_file)
        self.assertIsNotNone(decrypted)
        self.assertEqual(decrypted["schueler_name"], "Max Mustermann")
        self.assertEqual(decrypted["punkte"], 8)

    def test_schueler_answer_evaluation(self):
        self.assertTrue(schueler.antwort_ist_richtig("Buch", "Buch"))
        self.assertTrue(schueler.antwort_ist_richtig("buch ", "Buch"))
        self.assertTrue(schueler.antwort_ist_richtig("5", "fünf"))
        self.assertTrue(schueler.antwort_ist_richtig("12", "twelve"))
        self.assertFalse(schueler.antwort_ist_richtig("Stuhl", "Tisch"))


if __name__ == "__main__":
    unittest.main()
