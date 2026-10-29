import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Book

# 1x1 픽셀 GIF (ImageField 검증을 통과하는 가장 작은 이미지)
TINY_GIF = (
    b'GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00'
    b'\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;'
)


# Create your tests here.
class IndexViewTests(TestCase):
    url = reverse('books:index')

    def make_seed_books(self, count):
        return [
            Book.objects.create(
                control_no=f'SEED{i:04d}', title=f'추천 도서 {i}', author='저자',
                cover=f'covers/SEED{i:04d}.jpg',
            )
            for i in range(count)
        ]

    def make_posts(self, count):
        return [
            Book.objects.create(title=f'포스트 {i}', author=f'작성자 {i}', description='본문')
            for i in range(count)
        ]

    def test_index_renders_components(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'base.html')
        self.assertTemplateUsed(response, 'books/components/recommendation.html')
        self.assertTemplateUsed(response, 'books/components/user_post.html')

    def test_recommendation_shows_only_seed_books_in_slides_of_four(self):
        self.make_seed_books(10)
        self.make_posts(2)
        response = self.client.get(self.url)

        slides = response.context['recommendation_slides']
        self.assertEqual([len(slide) for slide in slides], [4, 4])
        self.assertTrue(all(book.control_no for slide in slides for book in slide))
        self.assertContains(response, '/media/covers/SEED0000.jpg')
        self.assertContains(response, 'carousel-control-next')
        self.assertContains(
            response, f'href="{reverse("books:detail", args=[slides[0][0].pk])}"'
        )

    def test_recommendation_empty(self):
        response = self.client.get(self.url)
        self.assertEqual(response.context['recommendation_slides'], [])
        self.assertContains(response, '아직 등록된 추천 도서가 없습니다.')

    def test_user_post_empty_shows_placeholder_cards(self):
        self.make_seed_books(8)
        response = self.client.get(self.url)
        self.assertContains(response, 'card h-100 is-empty', count=3)
        self.assertContains(response, 'books/img/no_image.svg')
        self.assertNotContains(response, 'class="pagination')

    def test_user_post_lists_newest_first_with_pagination(self):
        posts = self.make_posts(7)
        response = self.client.get(self.url)

        page_obj = response.context['page_obj']
        self.assertEqual(list(page_obj), posts[::-1][:6])
        self.assertNotContains(response, 'is-empty')
        self.assertContains(response, '작성자 6')
        self.assertContains(response, '?page=2#user-post')

        response = self.client.get(self.url, {'page': 2})
        self.assertEqual(list(response.context['page_obj']), [posts[0]])

    def test_user_post_without_cover_uses_default_image(self):
        self.make_posts(1)
        response = self.client.get(self.url)
        self.assertContains(response, 'books/img/no_image.svg')

    def test_invalid_page_falls_back(self):
        self.make_posts(1)
        response = self.client.get(self.url, {'page': 'abc'})
        self.assertEqual(response.context['page_obj'].number, 1)


class DetailViewTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title='테스트 포스트', author='작성자', publisher='출판사',
            description='첫 줄\n둘째 줄', user_rating=4,
        )
        self.url = reverse('books:detail', args=[self.book.pk])

    def test_detail_shows_book(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['book'], self.book)
        self.assertContains(response, '테스트 포스트')
        self.assertContains(response, '첫 줄<br>둘째 줄')

    def test_detail_404_for_missing_book(self):
        response = self.client.get(reverse('books:detail', args=[self.book.pk + 1]))
        self.assertEqual(response.status_code, 404)

    def test_detail_rating_stars(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'class="star is-filled"', count=4)
        self.assertContains(response, 'class="star"', count=1)

    def test_index_card_links_to_detail(self):
        response = self.client.get(reverse('books:index'))
        self.assertContains(response, f'href="{self.url}"')


# 테스트 중 업로드되는 표지가 실제 media/ 폴더에 쌓이지 않도록 임시 폴더 사용
TEST_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class CrudViewTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.user = get_user_model().objects.create_user(username='reader', password='pw-1234!')
        self.post = Book.objects.create(title='기존 포스트', author='작성자', user_rating=3)
        self.seed = Book.objects.create(control_no='SEED0001', title='추천 도서', author='저자')
        self.data = {
            'title': '새 포스트', 'author': '새 저자', 'publisher': '',
            'user_rating': 5, 'description': '내용',
        }

    def login(self):
        self.client.force_login(self.user)

    def test_login_required(self):
        for url in (
            reverse('books:create'),
            reverse('books:update', args=[self.post.pk]),
            reverse('books:delete', args=[self.post.pk]),
        ):
            response = self.client.post(url, self.data)
            self.assertRedirects(response, f"{reverse('accounts:login')}?next={url}", fetch_redirect_response=False)
        self.assertEqual(Book.objects.count(), 2)

    def test_create_form_renders(self):
        self.login()
        response = self.client.get(reverse('books:create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'books/form.html')
        self.assertContains(response, '새 포스트 작성')

    def test_create_invalid_shows_errors(self):
        self.login()
        response = self.client.post(reverse('books:create'), {**self.data, 'title': ''})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Book.objects.count(), 2)

    def test_seed_book_cannot_be_updated_or_deleted(self):
        self.login()
        self.assertEqual(self.client.get(reverse('books:update', args=[self.seed.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('books:delete', args=[self.seed.pk])).status_code, 404)

    def test_delete_requires_post(self):
        self.login()
        response = self.client.get(reverse('books:delete', args=[self.post.pk]))
        self.assertEqual(response.status_code, 405)

    def test_detail_buttons_only_for_logged_in_user_and_post(self):
        post_url = reverse('books:detail', args=[self.post.pk])
        self.assertNotContains(self.client.get(post_url), 'deleteModal')
        self.login()
        self.assertContains(self.client.get(post_url), reverse('books:update', args=[self.post.pk]))
        self.assertNotContains(self.client.get(reverse('books:detail', args=[self.seed.pk])), 'deleteModal')

    def test_create_saves_book_with_cover(self):
        self.login()
        cover = SimpleUploadedFile('cover.gif', TINY_GIF, content_type='image/gif')
        response = self.client.post(reverse('books:create'), {**self.data, 'cover': cover})
        book = Book.objects.get(title='새 포스트')
        self.assertRedirects(response, reverse('books:detail', args=[book.pk]), fetch_redirect_response=False)
        self.assertIsNone(book.control_no)
        self.assertTrue(book.cover.name.startswith('covers/'))

    def test_update_form_is_prefilled(self):
        self.login()
        response = self.client.get(reverse('books:update', args=[self.post.pk]))
        self.assertContains(response, 'value="기존 포스트"')

    def test_update_changes_existing_book(self):
        self.login()
        response = self.client.post(reverse('books:update', args=[self.post.pk]), self.data)
        self.assertRedirects(response, reverse('books:detail', args=[self.post.pk]), fetch_redirect_response=False)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, '새 포스트')
        self.assertEqual(Book.objects.count(), 2)

    def test_delete_removes_book(self):
        self.login()
        response = self.client.post(reverse('books:delete', args=[self.post.pk]))
        self.assertEqual(response['Location'].split('#')[0], reverse('books:index'))
        self.assertFalse(Book.objects.filter(pk=self.post.pk).exists())

    def test_form_can_upload_files(self):
        self.login()
        response = self.client.get(reverse('books:create'))
        self.assertContains(response, 'enctype="multipart/form-data"')
