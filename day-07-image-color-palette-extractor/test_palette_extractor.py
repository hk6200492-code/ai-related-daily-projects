"""Unit tests for Day 07 - Image Color Palette Extractor."""
import unittest

from main import (
    colour_name, elbow_scan, extract_palette, luminance, make_sample_image,
    parse_ppm, rgb_to_hex, temperature,
)


class TestColourHelpers(unittest.TestCase):
    def test_hex_format(self):
        self.assertEqual(rgb_to_hex((217, 119, 6)), "#D97706")
        self.assertEqual(rgb_to_hex((0, 0, 0)), "#000000")
        self.assertEqual(rgb_to_hex((255, 255, 255)), "#FFFFFF")

    def test_luminance_bounds(self):
        self.assertAlmostEqual(luminance((0, 0, 0)), 0.0)
        self.assertAlmostEqual(luminance((255, 255, 255)), 255.0)

    def test_temperature(self):
        self.assertEqual(temperature((234, 88, 12)), "warm")
        self.assertEqual(temperature((37, 64, 120)), "cool")
        self.assertEqual(temperature((128, 128, 128)), "neutral")

    def test_colour_name(self):
        self.assertEqual(colour_name((220, 30, 30)), "red")
        self.assertEqual(colour_name((30, 40, 80)), "navy")


class TestPPMParser(unittest.TestCase):
    def test_parse_simple_image(self):
        w, h, pixels = parse_ppm("P3\n2 1\n255\n255 0 0  0 0 255\n")
        self.assertEqual((w, h), (2, 1))
        self.assertEqual(pixels, [(255, 0, 0), (0, 0, 255)])

    def test_comments_and_scaling(self):
        _, _, pixels = parse_ppm("P3\n# a comment\n1 1\n100\n100 50 0\n")
        self.assertEqual(pixels, [(255, 128, 0)])

    def test_rejects_non_ppm(self):
        with self.assertRaises(ValueError):
            parse_ppm("P6\n1 1\n255\n0 0 0\n")

    def test_rejects_truncated(self):
        with self.assertRaises(ValueError):
            parse_ppm("P3\n2 2\n255\n0 0 0\n")


class TestPaletteExtraction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pixels = make_sample_image()
        cls.result = extract_palette(cls.pixels, k=5)

    def test_sample_image_size(self):
        self.assertEqual(len(self.pixels), 120 * 80)

    def test_finds_five_colours(self):
        self.assertEqual(len(self.result.colours), 5)

    def test_shares_sum_to_one(self):
        self.assertAlmostEqual(sum(c.share for c in self.result.colours), 1.0, places=6)

    def test_sorted_by_share(self):
        shares = [c.share for c in self.result.colours]
        self.assertEqual(shares, sorted(shares, reverse=True))

    def test_dominant_is_sky_blue(self):
        # Sky is the largest ground-truth region (34%).
        r, g, b = self.result.dominant.rgb
        self.assertGreater(b, r)
        self.assertAlmostEqual(self.result.dominant.share, 0.34, delta=0.04)

    def test_recovers_ground_truth_regions(self):
        # Every extracted centroid should sit near one true region colour.
        truth = [(37, 64, 120), (234, 88, 12), (217, 119, 6), (34, 101, 52), (28, 25, 23)]
        for c in self.result.colours:
            nearest = min(sum((a - b) ** 2 for a, b in zip(c.rgb, t)) for t in truth)
            self.assertLess(nearest ** 0.5, 25)

    def test_deterministic_with_seed(self):
        again = extract_palette(self.pixels, k=5)
        self.assertEqual([c.hex for c in again.colours],
                         [c.hex for c in self.result.colours])

    def test_single_colour_image(self):
        result = extract_palette([(10, 20, 30)] * 50, k=1)
        self.assertEqual(result.colours[0].rgb, (10, 20, 30))
        self.assertEqual(result.inertia, 0.0)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            extract_palette([], k=5)
        with self.assertRaises(ValueError):
            extract_palette(self.pixels, k=0)

    def test_more_colours_lower_inertia(self):
        scan = dict(elbow_scan(self.pixels, ks=range(2, 8)))
        self.assertGreater(scan[2], scan[5])
        self.assertGreater(scan[5], scan[7])


if __name__ == "__main__":
    unittest.main()
