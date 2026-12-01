"""Non-GUI self-test for the pure logic of folder_weight.pyw. Run: python test_folder_weight.py"""
import importlib.machinery
import importlib.util
import os
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_loader = importlib.machinery.SourceFileLoader("folder_weight", os.path.join(HERE, "folder_weight.pyw"))
_spec = importlib.util.spec_from_loader("folder_weight", _loader)
fw = importlib.util.module_from_spec(_spec)
_loader.exec_module(fw)


def write(path, n):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"x" * n)


def find(node, name):
    for c in node.folders + node.file_list:
        if c.name == name:
            return c
    raise KeyError(name)


class Formatting(unittest.TestCase):
    def test_detect_unit(self):
        self.assertEqual(fw.detect_unit(0), "B")
        self.assertEqual(fw.detect_unit(1023), "B")
        self.assertEqual(fw.detect_unit(1024), "KB")
        self.assertEqual(fw.detect_unit(5 * 1024 ** 2), "MB")
        self.assertEqual(fw.detect_unit(3 * 1024 ** 3), "GB")
        self.assertEqual(fw.detect_unit(2 * 1024 ** 5), "TB")  # capped at TB

    def test_auto(self):
        self.assertEqual(fw.format_size(512, lang="en"), "512 B")
        self.assertEqual(fw.format_size(1536, lang="en"), "1.5 KB")
        self.assertEqual(fw.format_size(int(899.2 * 1024 ** 3), lang="en"), "899.2 GB")
        self.assertEqual(fw.format_size(1024 ** 2 - 1, lang="en"), "1.0 MB")  # no "1,024.0 KB"

    def test_fixed_unit(self):
        self.assertEqual(fw.format_size(1024 ** 3, "MB", lang="en"), "1,024.0 MB")
        self.assertEqual(fw.format_size(1024 ** 3, "GB", lang="en"), "1.0 GB")
        self.assertEqual(fw.format_size(100, "KB", lang="en"), "0.1 KB")

    def test_spanish_separators(self):
        self.assertEqual(fw.format_size(1024 ** 3, "MB", lang="es"), "1.024,0 MB")
        self.assertEqual(fw.format_number(2513630, lang="en"), "2,513,630")
        self.assertEqual(fw.format_number(2513630, lang="es"), "2.513.630")

    def test_delta(self):
        self.assertEqual(fw.format_delta(-2048, lang="en"), "-2.0 KB")
        self.assertEqual(fw.format_delta(0, lang="en"), "0 B")

    def test_translations_complete(self):
        self.assertEqual(set(fw.STRINGS["en"]), set(fw.STRINGS["es"]))


class Tree(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.root = os.path.join(self.tmp, "root")
        write(os.path.join(self.root, "a", "big.bin"), 1000)
        write(os.path.join(self.root, "a", "b", "small.bin"), 100)
        write(os.path.join(self.root, "a", "b", "small2.bin"), 50)
        write(os.path.join(self.root, "top.bin"), 10)
        self.tree = fw.Scanner(self.root).run()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_scan_totals(self):
        self.assertEqual((self.tree.size, self.tree.files), (1160, 4))
        a = find(self.tree, "a")
        self.assertEqual((a.size, a.files), (1150, 3))
        self.assertIs(a.parent, self.tree)

    def test_remove_propagates(self):
        a = find(self.tree, "a")
        b = find(a, "b")
        small = find(b, "small.bin")
        self.assertEqual(fw.remove_node(small), (-100, -1))
        self.assertNotIn(small, b.file_list)
        self.assertEqual((b.size, b.files), (50, 1))
        self.assertEqual((a.size, a.files), (1050, 2))
        self.assertEqual((self.tree.size, self.tree.files), (1060, 3))
        fw.remove_node(b)  # a whole folder
        self.assertEqual((a.size, a.files), (1000, 1))
        self.assertEqual((self.tree.size, self.tree.files), (1010, 2))
        self.assertEqual(a.folders, [])

    def test_refresh_after_real_delete(self):
        a = find(self.tree, "a")
        b = find(a, "b")
        os.remove(os.path.join(self.root, "a", "b", "small.bin"))
        write(os.path.join(self.root, "a", "b", "new.bin"), 300)
        self.assertEqual(fw.refresh_node(b), (200, 0))
        self.assertEqual((b.size, b.files), (350, 2))
        self.assertEqual((a.size, a.files), (1350, 3))
        self.assertEqual((self.tree.size, self.tree.files), (1360, 4))
        self.assertTrue(all(c.parent is b for c in b.file_list))

    def test_refresh_file(self):
        f = find(find(self.tree, "a"), "big.bin")
        write(f.path, 400)
        self.assertEqual(fw.refresh_node(f), (-600, 0))
        self.assertEqual(f.size, 400)
        self.assertEqual(self.tree.size, 560)

    def test_refresh_missing_marks_deleted(self):
        a = find(self.tree, "a")
        b = find(a, "b")
        shutil.rmtree(b.path)
        self.assertEqual(fw.refresh_node(b), (-150, -2))
        self.assertTrue(b.deleted)
        self.assertEqual((b.size, b.files), (0, 0))
        self.assertIn(b, a.folders)  # stays listed, greyed out
        self.assertEqual((a.size, a.files), (1000, 1))
        self.assertEqual((self.tree.size, self.tree.files), (1010, 2))
        self.assertEqual(fw.refresh_node(b), (0, 0))  # idempotent
        self.assertEqual(self.tree.size, 1010)

    def test_missing_file_and_revival(self):
        f = find(self.tree, "top.bin")
        os.remove(f.path)
        fw.refresh_node(f)
        self.assertTrue(f.deleted)
        self.assertEqual((f.size, f.files, self.tree.size, self.tree.files), (0, 0, 1150, 3))
        write(f.path, 25)
        fw.refresh_node(f)
        self.assertFalse(f.deleted)
        self.assertEqual((self.tree.size, self.tree.files), (1175, 4))

    def test_full_rescan_does_not_list_deleted(self):
        b = find(find(self.tree, "a"), "b")
        shutil.rmtree(b.path)
        fw.refresh_node(b)
        again = fw.Scanner(self.root).run()
        self.assertEqual([c.name for c in find(again, "a").folders], [])
        self.assertEqual(again.size, 1010)

    def test_refresh_root(self):
        write(os.path.join(self.root, "x.bin"), 5)
        self.assertEqual(fw.refresh_node(self.tree), (5, 1))
        self.assertEqual(self.tree.size, 1165)

    def test_cache_roundtrip(self):
        b = find(find(self.tree, "a"), "b")
        shutil.rmtree(b.path)
        fw.refresh_node(b)  # a struck-through row must survive a reopen
        cache = os.path.join(self.tmp, "cfg", "results.bin")
        lone = os.path.join(self.tmp, "lone.bin")
        write(lone, 7)
        loose = fw.File("lone.bin", lone, 7)
        self.assertTrue(fw.save_cache([self.tree, loose], cache))
        saved_at, roots = fw.load_cache(cache)
        self.assertIsNotNone(saved_at)
        t, f = roots
        self.assertEqual((t.path, t.size, t.files), (self.tree.path, 1010, 2))
        a = find(t, "a")
        self.assertIs(a.parent, t)
        self.assertEqual(a.path, os.path.join(self.root, "a"))
        self.assertEqual(find(a, "big.bin").path, os.path.join(self.root, "a", "big.bin"))
        self.assertTrue(find(a, "b").deleted)
        self.assertEqual((f.path, f.size, f.parent), (lone, 7, None))
        # refreshing a loaded node still propagates to its parents
        write(os.path.join(self.root, "a", "more.bin"), 90)
        self.assertEqual(fw.refresh_node(a), (90, 1))
        self.assertEqual(t.size, 1100)

    def test_cache_missing_or_corrupt(self):
        path = os.path.join(self.tmp, "nope.bin")
        self.assertEqual(fw.load_cache(path), (None, []))
        with open(path, "wb") as fh:
            fh.write(b"garbage")
        self.assertEqual(fw.load_cache(path), (None, []))


class Misc(unittest.TestCase):
    def test_is_inside(self):
        p = os.path.join(os.sep, "data", "a")
        self.assertTrue(fw.is_inside(os.path.join(p, "b"), p))
        self.assertFalse(fw.is_inside(p, p))
        self.assertFalse(fw.is_inside(p + "2", p))

    def test_settings_roundtrip_and_recent(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sub", "settings.json")
            s = fw.Settings(path)
            s.set("language", "es")
            for i in range(15):
                s.add_recent(os.path.join(d, f"p{i}"))
            s.add_recent(os.path.join(d, "p10"))
            s.save()
            s2 = fw.Settings(path)
            self.assertEqual(s2.get("language"), "es")
            self.assertEqual(len(s2.recent()), 10)
            self.assertEqual(s2.recent()[0], os.path.join(d, "p10"))
            self.assertEqual(len(set(s2.recent())), 10)

    def test_bad_settings_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.json")
            with open(p, "w") as f:
                f.write("{not json")
            self.assertEqual(fw.Settings(p).recent(), [])

    def test_drives_and_language(self):
        self.assertTrue(fw.list_drives())
        self.assertIn(fw.detect_language(), ("en", "es"))

    def test_config_dir(self):
        self.assertTrue(fw.config_dir().endswith("folder-weight"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
