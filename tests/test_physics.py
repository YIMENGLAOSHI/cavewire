# -*- coding: utf-8 -*-
"""cavewire 单元测试。"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tether_physics as tp  # noqa: E402


class TestPhysics(unittest.TestCase):
    def test_resistance_copper(self):
        # 50 m, 1 mm² → R = 1.68e-8*50/1e-6 = 0.84 Ω
        self.assertAlmostEqual(tp.copper_resistance(50.0, 1.0), 0.84, places=3)

    def test_drop_ratio(self):
        # I=5/24=0.208 A, R=0.84, Vdrop=0.175 V → ratio 0.0073
        r = tp.voltage_drop_ratio(50.0, 1.0)
        self.assertAlmostEqual(r, 0.0073, places=3)

    def test_kevlar_break(self):
        self.assertGreater(tp.break_force_n(1.31), 50.0)

    def test_selftest(self):
        self.assertEqual(tp.selftest(), 0)

    def test_negative_controls(self):
        d = tp.sweep()
        self.assertTrue(d['negative_control_C1_2G4_coax_must_fail'])
        self.assertTrue(d['negative_control_C2_thin_wire_must_fail'])

    def test_50m_awg16_pass(self):
        r = tp.check_judges(50.0, 1.31, 433e6, coax=False)
        self.assertEqual(r['verdict'], 'PASS', r)

    def test_200m_fails_comms(self):
        r = tp.check_judges(200.0, 1.31, 433e6, coax=False)
        self.assertFalse(r['checks']['J2'], r)


if __name__ == '__main__':
    unittest.main()
