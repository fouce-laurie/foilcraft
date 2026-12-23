import math
import unittest

from ground_station_web.server import GroundStation


class PoseInterpolationTest(unittest.TestCase):
    def test_navigation_and_truth_are_compared_at_same_sim_time(self):
        truth = [
            {'stamp': 10.0, 'north_m': 0.0, 'east_m': 0.0, 'down_m': 2.0,
             'speed_mps': 1.0, 'heading_rad': 3.10, 'received_at': 20.0,
             'frame_id': 'world_ned'},
            {'stamp': 10.2, 'north_m': 2.0, 'east_m': 4.0, 'down_m': 4.0,
             'speed_mps': 3.0, 'heading_rad': -3.10, 'received_at': 20.2,
             'frame_id': 'world_ned'},
        ]
        navigation = [
            {'stamp': 10.0, 'north_m': 1.0, 'east_m': 0.0, 'down_m': 2.0,
             'heading_rad': 3.10, 'received_at': 20.0, 'frame_id': 'map_ned'},
            {'stamp': 10.2, 'north_m': 3.0, 'east_m': 4.0, 'down_m': 4.0,
             'heading_rad': -3.10, 'received_at': 20.2, 'frame_id': 'map_ned'},
        ]

        aligned_truth = GroundStation.interpolate_pose_history(truth, 10.1)
        aligned_navigation = GroundStation.interpolate_pose_history(navigation, 10.1)

        self.assertEqual(aligned_truth['stamp'], aligned_navigation['stamp'])
        self.assertAlmostEqual(aligned_truth['north_m'], 1.0)
        self.assertAlmostEqual(aligned_navigation['north_m'], 2.0)
        self.assertAlmostEqual(aligned_truth['speed_mps'], 2.0)
        self.assertLess(abs(abs(aligned_navigation['heading_rad']) - math.pi), 0.05)

    def test_history_edges_are_bounded_and_exact_samples_are_preserved(self):
        history = [
            {'stamp': 1.0, 'north_m': 2.0, 'east_m': 4.0, 'down_m': 6.0,
             'heading_rad': 0.2, 'received_at': 2.0, 'frame_id': 'map_ned'},
            {'stamp': 1.2, 'north_m': 4.0, 'east_m': 6.0, 'down_m': 8.0,
             'heading_rad': 0.4, 'received_at': 2.1, 'frame_id': 'map_ned'},
        ]

        exact = GroundStation.interpolate_pose_history(history, 1.2)
        near_edge = GroundStation.interpolate_pose_history(history, 1.21)
        too_old = GroundStation.interpolate_pose_history(history, 0.5)

        self.assertEqual(exact['north_m'], 4.0)
        self.assertEqual(near_edge['stamp'], 1.2)
        self.assertIsNone(too_old)


if __name__ == '__main__':
    unittest.main()
