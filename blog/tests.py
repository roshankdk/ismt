from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Post


class BlogPublicTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user('roshan', password='pass12345')
        cls.cat = Category.objects.create(name='Travel')
        cls.post = Post.objects.create(title='Trek to Poon Hill', author=cls.user, category=cls.cat, content='Great views.')
        cls.draft = Post.objects.create(title='Secret Draft', author=cls.user, content='Hidden.', published=False)

    def test_slug_is_generated_and_unique(self):
        self.assertEqual(self.post.slug, 'trek-to-poon-hill')
        dup = Post.objects.create(title='Trek to Poon Hill', author=self.user, content='Again')
        self.assertEqual(dup.slug, 'trek-to-poon-hill-2')

    def test_list_is_public_and_hides_drafts(self):
        r = self.client.get(reverse('blog_list'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Trek to Poon Hill')
        self.assertNotContains(r, 'Secret Draft')

    def test_detail_is_public(self):
        r = self.client.get(self.post.get_absolute_url())
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Great views.')

    def test_unknown_slug_and_draft_return_404(self):
        self.assertEqual(self.client.get('/blog/post/nope/').status_code, 404)
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 404)

    def test_category_slug_is_generated(self):
        self.assertEqual(self.cat.slug, 'travel')


class PostApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user('roshan', password='pass12345')
        Post.objects.create(title='Public Post', author=cls.user, content='Hi')
        Post.objects.create(title='Secret Draft', author=cls.user, content='Hidden.', published=False)

    def create(self, **data):
        return self.client.post(reverse('post_api'), data, content_type='application/json')

    def test_list_returns_only_published_posts(self):
        r = self.client.get(reverse('post_api'))
        self.assertEqual([p['title'] for p in r.json()['posts']], ['Public Post'])

    def test_create_post(self):
        r = self.create(username='roshan', password='pass12345', title='From API', content='Hello')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['slug'], 'from-api')
        self.assertEqual(Post.objects.get(slug='from-api').author, self.user)

    def test_create_with_wrong_password_is_rejected(self):
        r = self.create(username='roshan', password='wrong', title='Nope', content='Nope')
        self.assertEqual(r.status_code, 401)
        self.assertFalse(Post.objects.filter(title='Nope').exists())

    def test_create_with_bad_data_returns_400(self):
        r = self.create(username='roshan', password='pass12345', content='No title')
        self.assertEqual(r.status_code, 400)
        self.assertIn('title', r.json()['errors'])
        r = self.client.post(reverse('post_api'), 'not json', content_type='application/json')
        self.assertEqual(r.status_code, 400)
