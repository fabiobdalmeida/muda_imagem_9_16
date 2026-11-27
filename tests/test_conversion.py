import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

from muda_imagem_9_16.conversion import SIZE, convert_images

ROOT = Path(__file__).resolve().parents[1]


class ConversionTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "input_images"
        self.source.mkdir()
        self.output = self.root / "output_images"

    def make_landscape(self):
        path = self.source / "paisagem.png"
        image = Image.new("RGB", (160, 80), "green")
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, 39, 79), fill="red")
        draw.rectangle((120, 0, 159, 79), fill="blue")
        image.save(path)
        return path

    def test_landscape_keeps_its_edges_with_both_backgrounds(self):
        source = self.make_landscape()
        for mode in ("crop", "pad", "blur"):
            with self.subTest(mode=mode):
                result = convert_images([source], self.output / mode, mode=mode, color="#123456")
                self.assertEqual(result.errors, [])
                with Image.open(result.saved[0]) as image:
                    self.assertEqual(image.size, SIZE)
                    left = image.getpixel((20, 960))[:3]
                    right = image.getpixel((1060, 960))[:3]
                    top = image.getpixel((540, 0))[:3]
                    if mode == "crop":
                        self.assertEqual(left, (0, 128, 0))
                        self.assertEqual(right, (0, 128, 0))
                    else:
                        self.assertEqual(left, (255, 0, 0))
                        self.assertEqual(right, (0, 0, 255))
                        expected = (18, 52, 86) if mode == "pad" else (0, 128, 0)
                        self.assertEqual(top, expected)

    def test_exif_orientation_is_applied_before_fitting(self):
        source = self.source / "celular.jpg"
        image = Image.new("RGB", (180, 90), "red")
        ImageDraw.Draw(image).rectangle((90, 0, 179, 89), fill="blue")
        exif = image.getexif()
        exif[274] = 6
        image.save(source, exif=exif)
        result = convert_images([source], self.output, mode="pad")
        self.assertEqual(result.errors, [])
        with Image.open(result.saved[0]) as converted:
            self.assertEqual(converted.size, SIZE)
            self.assertGreater(converted.getpixel((540, 100))[0], 240)
            self.assertGreater(converted.getpixel((540, 1800))[2], 240)
            self.assertIn(converted.getexif().get(274), (None, 1))

    def test_transparent_crop_and_extreme_aspect_ratio(self):
        source = self.source / "transparente.png"
        Image.new("RGBA", (9, 16), (255, 0, 0, 0)).save(source)
        result = convert_images([source], self.output)
        with Image.open(result.saved[0]) as converted:
            self.assertEqual(converted.getpixel((540, 960))[3], 0)

        thin = self.source / "linha.png"
        Image.new("RGB", (5000, 1), "red").save(thin)
        result = convert_images([thin], self.output, mode="pad")
        self.assertEqual(result.errors, [])
        with Image.open(result.saved[0]) as converted:
            self.assertEqual(converted.getpixel((540, 959))[:3], (255, 0, 0))

    def test_directory_skips_other_files_and_continues_after_corrupt_image(self):
        source = self.make_landscape()
        (self.source / "notes.txt").write_text("ignorar", encoding="utf-8")
        (self.source / "a-corrompida.jpg").write_bytes(b"invalid")
        (self.source / "nested").mkdir()
        result = convert_images([self.source, source], self.output)
        self.assertEqual(result.skipped, 1)
        self.assertEqual(len(result.errors), 1)
        self.assertIn("a-corrompida.jpg", result.errors[0])
        self.assertEqual(result.saved, [self.output / "paisagem.png"])

    def test_output_never_overwrites_a_source_or_existing_file(self):
        source = self.make_landscape()
        original = source.read_bytes()
        occupied = source.with_stem("paisagem_2")
        occupied.write_bytes(b"existing")
        result = convert_images([source], self.source)
        self.assertEqual(result.saved, [source.with_stem("paisagem_3")])
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual(occupied.read_bytes(), b"existing")

    def test_legacy_script_is_safe_to_import_and_runs_as_a_command(self):
        self.make_landscape()
        script = ROOT / "muda_imagem_9-16.py"
        import_script = (
            "import runpy, sys; sys.path.insert(0, sys.argv[1]); "
            "runpy.run_path(sys.argv[2], run_name='legacy_muda_imagem')"
        )
        imported = subprocess.run(
            [sys.executable, "-c", import_script, str(ROOT), str(script)],
            cwd=self.root, capture_output=True,
        )
        self.assertEqual(imported.returncode, 0, imported.stderr)
        self.assertFalse(self.output.exists())

        result = subprocess.run(
            [sys.executable, str(script)], cwd=self.root, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        with Image.open(self.output / "paisagem.png") as converted:
            self.assertEqual(converted.size, SIZE)


if __name__ == "__main__":
    unittest.main()
