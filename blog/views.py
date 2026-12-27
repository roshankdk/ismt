import json

from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Post


def blog_list(request):
    posts = Post.objects.filter(published=True).select_related('author', 'category')
    return render(request, 'blog/post_list.html', {'posts': posts})


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, published=True)
    return render(request, 'blog/post_detail.html', {'post': post})


def post_to_dict(post):
    return {
        'title': post.title,
        'slug': post.slug,
        'author': post.author.username,
        'content': post.content,
        'created_at': post.created_at,
    }


@csrf_exempt  # API clients (curl, Postman) do not have a CSRF token
@require_http_methods(['GET', 'POST'])
def post_api(request):
    # GET: list all published posts
    if request.method == 'GET':
        posts = Post.objects.filter(published=True).select_related('author')
        return JsonResponse({'posts': [post_to_dict(post) for post in posts]})

    # POST: create a new post
    try:
        data = json.loads(request.body)
    except ValueError:
        return JsonResponse({'error': 'Body must be valid JSON'}, status=400)

    user = authenticate(request, username=data.get('username'), password=data.get('password'))
    if user is None:
        return JsonResponse({'error': 'Wrong username or password'}, status=401)

    post = Post(title=data.get('title', ''), content=data.get('content', ''), author=user)
    try:
        post.full_clean()  # checks required fields and max length
    except ValidationError as e:
        return JsonResponse({'errors': e.message_dict}, status=400)
    post.save()
    return JsonResponse(post_to_dict(post), status=201)
