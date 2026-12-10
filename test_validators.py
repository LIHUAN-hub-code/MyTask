
import unittest
from validators import validate_title


class TestValidateTitle(unittest.TestCase):

    # T07-01：正常なタスク名
    def test_t07_01_valid_title(self):
        self.assertEqual(validate_title("Python学習"), "Python学習")

    # T07-02：前後の空白文字
    def test_t07_02_strip_whitespace(self):
        self.assertEqual(validate_title("  Python学習  "), "Python学習")

    # T07-03：空文字・スペース・タブ
    def test_t07_03_empty_title(self):
        for title in ["", "   ", "\t"]:
            with self.subTest(title=title):
                with self.assertRaises(ValueError):
                    validate_title(title)

    # T07-04：1文字・99文字
    def test_t07_04_valid_length(self):
        for length in [1, 99]:
            with self.subTest(length=length):
                title = "a" * length
                self.assertEqual(validate_title(title), title)

    # T07-05：100文字
    def test_t07_05_max_length(self):
        title = "a" * 100
        self.assertEqual(validate_title(title), title)

    # T07-06：101文字
    def test_t07_06_over_max_length(self):
        with self.assertRaises(ValueError):
            validate_title("a" * 101)

    # T07-07：空白除去後に100文字
    def test_t07_07_strip_before_length_check(self):
        title = "a" * 100
        self.assertEqual(validate_title(" " + title + " "), title)


if __name__ == "__main__":
    unittest.main()
