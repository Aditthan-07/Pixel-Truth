import unittest
import io
from backend.app import app

class TestPixelTruthAPI(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health_endpoint(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data.get('status'), 'healthy')
        self.assertIn('PixelTruth', data.get('service', ''))
        self.assertIn('models_loaded', data)

    def test_security_headers(self):
        response = self.client.get('/health')
        self.assertEqual(response.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(response.headers.get('X-Frame-Options'), 'DENY')
        self.assertEqual(response.headers.get('Referrer-Policy'), 'no-referrer')

    def test_predict_missing_file(self):
        response = self.client.post('/predict', data={})
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
        self.assertIn('No image file provided', data['error'])

    def test_predict_empty_filename(self):
        data = {'image': (io.BytesIO(b'dummy content'), '')}
        response = self.client.post('/predict', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 400)
        res_json = response.get_json()
        self.assertIn('error', res_json)
        self.assertIn('No file selected', res_json['error'])

    def test_predict_unsupported_extension(self):
        data = {'image': (io.BytesIO(b'dummy content'), 'test.pdf')}
        response = self.client.post('/predict', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 400)
        res_json = response.get_json()
        self.assertIn('error', res_json)
        self.assertIn('Unsupported file type', res_json['error'])

    def test_predict_corrupted_image(self):
        data = {'image': (io.BytesIO(b'not an actual image file'), 'test.png')}
        response = self.client.post('/predict', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 500)
        res_json = response.get_json()
        self.assertIn('error', res_json)
        self.assertIn('Prediction failed', res_json['error'])

    def test_inspect_metadata_success(self):
        from PIL import Image
        img = Image.new('RGB', (40, 40), color='red')
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)

        data = {'image': (buf, 'test.png')}
        response = self.client.post('/inspect/metadata', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200)
        res_json = response.get_json()
        self.assertIn('has_exif', res_json)
        self.assertIn('ai_metadata_detected', res_json)

    def test_inspect_metadata_missing_file(self):
        response = self.client.post('/inspect/metadata', data={})
        self.assertEqual(response.status_code, 400)
        self.assertIn('No image file provided', response.get_json().get('error', ''))

    def test_api_health_alias(self):
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json().get('status'), 'healthy')

    def test_inspect_metadata_empty_filename(self):
        data = {'image': (io.BytesIO(b'dummy'), '')}
        response = self.client.post('/inspect/metadata', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 400)
        self.assertIn('No file selected', response.get_json().get('error', ''))

    def test_inspect_metadata_unsupported_extension(self):
        data = {'image': (io.BytesIO(b'dummy'), 'doc.txt')}
        response = self.client.post('/inspect/metadata', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 400)
        self.assertIn('Unsupported file type', response.get_json().get('error', ''))

if __name__ == '__main__':
    unittest.main()
