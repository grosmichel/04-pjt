from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class ProfileTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.member = get_user_model().objects.create_user(
            username='reader', email='reader@example.com', first_name='독서가',
            gender='M', age=40, weekly_reading_hours=1,
            annual_reading_count=12, favorite_genre='소설/시/희곡',
        )

    def setUp(self):
        self.client.force_login(self.member)

    def test_profile_displays_saved_details_and_links(self):
        response = self.client.get(reverse('accounts:profile'))
        for text in (
            'reader님의 프로필', 'reader@example.com', '이름: 독서가',
            '성별: 남성', '나이: 40', '주간 평균 독서 시간: 1시간',
            '연간 독서량: 12권', '관심 장르: 소설/시/희곡',
            'href="/accounts/profile/">MY PAGE',
            'href="/accounts/update/"', 'action="/accounts/delete/"',
        ):
            self.assertContains(response, text)

    def test_missing_details_and_zero_are_distinct(self):
        member = get_user_model().objects.create_user(username='new_reader')
        self.client.force_login(member)
        response = self.client.get(reverse('accounts:profile'))
        self.assertContains(response, '주간 평균 독서 시간: 미입력')
        self.assertNotContains(response, 'reader@example.com')
        member.weekly_reading_hours = 0
        member.annual_reading_count = 0
        member.save()
        response = self.client.get(reverse('accounts:profile'))
        self.assertContains(response, '주간 평균 독서 시간: 0시간')
        self.assertContains(response, '연간 독서량: 0권')

    def test_profile_and_update_require_login(self):
        self.client.logout()
        for name in ('profile', 'update'):
            url = reverse('accounts:' + name)
            self.assertRedirects(
                self.client.get(url), reverse('accounts:login') + '?next=' + url,
            )

    def test_update_saves_profile_without_changing_permissions(self):
        response = self.client.post(reverse('accounts:update'), {
            'username': self.member.username, 'email': 'changed@example.com',
            'first_name': '새이름', 'gender': 'F', 'age': 30,
            'weekly_reading_hours': '2.5', 'annual_reading_count': 24,
            'favorite_genre': '과학', 'is_staff': 'on', 'is_superuser': 'on',
        })
        self.assertRedirects(response, reverse('accounts:profile'))
        self.member.refresh_from_db()
        self.assertEqual(self.member.email, 'changed@example.com')
        self.assertEqual(self.member.favorite_genre, '과학')
        self.assertFalse(self.member.is_staff)
        self.assertFalse(self.member.is_superuser)
        response = self.client.get(reverse('accounts:profile'))
        self.assertContains(response, '주간 평균 독서 시간: 2.5시간')

    def test_invalid_reading_statistics_show_errors(self):
        response = self.client.post(reverse('accounts:update'), {
            'username': self.member.username, 'age': -1,
            'weekly_reading_hours': '169', 'annual_reading_count': -1,
        })
        self.assertEqual(response.status_code, 200)
        for field in ('age', 'weekly_reading_hours', 'annual_reading_count'):
            self.assertIn(field, response.context['form'].errors)
        self.member.refresh_from_db()
        self.assertEqual(self.member.age, 40)

    def test_signup_saves_optional_profile_details(self):
        self.client.logout()
        response = self.client.post(reverse('accounts:signup'), {
            'username': 'new_member', 'password1': 'A-test-password-294!',
            'password2': 'A-test-password-294!', 'gender': 'F', 'age': 25,
            'weekly_reading_hours': '3', 'annual_reading_count': 10,
            'favorite_genre': '역사',
        })
        self.assertRedirects(response, reverse('books:index'))
        member = get_user_model().objects.get(username='new_member')
        self.assertEqual(member.favorite_genre, '역사')

    def test_delete_requires_post_and_logs_out(self):
        self.assertEqual(self.client.get(reverse('accounts:delete')).status_code, 405)
        self.assertTrue(get_user_model().objects.filter(pk=self.member.pk).exists())
        response = self.client.post(reverse('accounts:delete'))
        self.assertRedirects(response, reverse('books:index'))
        self.assertFalse(get_user_model().objects.filter(pk=self.member.pk).exists())
        self.assertNotIn('_auth_user_id', self.client.session)
