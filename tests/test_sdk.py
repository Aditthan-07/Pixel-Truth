import unittest
from pixeltruth import PredictionResult, PixelTruthDetector

class TestPixelTruthSDK(unittest.TestCase):
    def test_prediction_result_ai(self):
        res = PredictionResult(label='AI-Generated', confidence=88.5)
        self.assertTrue(res.is_ai)
        self.assertFalse(res.is_real)
        data = res.to_dict()
        self.assertEqual(data['label'], 'AI-Generated')
        self.assertEqual(data['confidence'], 88.5)

    def test_prediction_result_real(self):
        res = PredictionResult(label='Real-Image', confidence=95.2)
        self.assertFalse(res.is_ai)
        self.assertTrue(res.is_real)

    def test_prediction_result_spaced_labels(self):
        ai_res = PredictionResult(label='AI Generated', confidence=90.0)
        self.assertTrue(ai_res.is_ai)
        self.assertFalse(ai_res.is_real)

        real_res = PredictionResult(label='Real Image', confidence=92.0)
        self.assertFalse(real_res.is_ai)
        self.assertTrue(real_res.is_real)

    def test_prediction_result_with_forensics(self):
        meta = {'ai_metadata_detected': True, 'camera_make': None}
        freq = {'high_freq_energy_ratio': 0.1234}
        res = PredictionResult(
            label='AI-Generated',
            confidence=91.0,
            metadata=meta,
            frequency_metrics=freq
        )
        d = res.to_dict()
        self.assertEqual(d['metadata'], meta)
        self.assertEqual(d['frequency_metrics'], freq)

    def test_detector_missing_file_raises(self):
        detector = PixelTruthDetector()
        with self.assertRaises(FileNotFoundError):
            detector.predict('nonexistent_file_xyz.jpg')

    def test_detector_invalid_type_raises(self):
        detector = PixelTruthDetector()
        with self.assertRaises(TypeError):
            detector.predict(12345)

if __name__ == '__main__':
    unittest.main()
