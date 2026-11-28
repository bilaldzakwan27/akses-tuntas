from io import BytesIO
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from core.models import Case, ReportPhoto
from core.photos import MAX_UPLOAD, normalize_photo
from core.services import delete_case, restore_case
from .helpers import AksesTuntasTestCase


def sample_photo():
    stream = BytesIO()
    Image.new('RGB', (48, 32), 'green').save(stream, format='PNG')
    return SimpleUploadedFile('sample.png', stream.getvalue(), content_type='image/png')


class PhotoTests(AksesTuntasTestCase):
    def send_report(self, photo=None):
        page = self.client.get(reverse('core:report'))
        data = {'location': self.location.pk,
                'description': 'Simulasi hambatan jalur masuk gedung.',
                'submission_nonce': page.context['submission_nonce']}
        if photo is not None:
            data['photo'] = photo
        return self.client.post(reverse('core:report'), data)

    def test_photo_optional(self):
        self.assertEqual(self.send_report().status_code, 201)
        self.assertEqual(ReportPhoto.objects.count(), 0)

    def test_photo_persisted_as_jpeg(self):
        self.assertEqual(self.send_report(sample_photo()).status_code, 201)
        photo = ReportPhoto.objects.get()
        with Image.open(BytesIO(bytes(photo.content))) as im:
            self.assertEqual(im.format, 'JPEG')
            self.assertFalse(im.getexif())

    def test_invalid_photo_retains_text_and_creates_no_case(self):
        result = self.send_report(SimpleUploadedFile('bad.png', b'not an image', content_type='image/png'))
        self.assertEqual(result.status_code, 400)
        self.assertContains(result, 'Simulasi hambatan jalur masuk gedung.', status_code=400)
        self.assertEqual(Case.objects.count(), 0)

    def test_oversize_rejected(self):
        with self.assertRaises(ValueError):
            normalize_photo(SimpleUploadedFile('big.jpg', b'x' * (MAX_UPLOAD + 1)))

    def test_photo_access_and_trash(self):
        self.assertEqual(self.send_report(sample_photo()).status_code, 201)
        case = Case.objects.get()
        url = reverse('core:case_photo', args=[case.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.other_manager)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.worker)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.manager)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/jpeg')
        self.assertIn('no-store', response['Cache-Control'])
        self.assigned_case(case)
        self.client.force_login(self.worker)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.checker)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.manager)
        case.refresh_from_db()
        delete_case(actor=self.manager, case_id=case.pk, reason='Data simulasi', expected_version=case.version)
        self.assertEqual(self.client.get(url).status_code, 404)
        case.refresh_from_db()
        restore_case(actor=self.manager, case_id=case.pk, expected_version=case.version)
        self.assertEqual(self.client.get(url).status_code, 200)
