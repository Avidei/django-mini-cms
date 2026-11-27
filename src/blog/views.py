from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django_ratelimit.decorators import ratelimit

from .forms import CommentForm, SearchForm
from .models import Header, Footer, Posts
from django.core.paginator import Paginator, PageNotAnInteger, \
    EmptyPage, InvalidPage

from django.views.decorators.http import require_POST

from taggit.models import Tag

from django.db.models import Count

# ############ POSTGRESS SEACRH ############# #
# from django.contrib.postgres.search import (SearchVector, SearchQuery, SearchRank, TrigramSimilarity)

from django.db.models import Q




# Create your views here.
def posts_list(request, tag_slug=None):
    footer_obj = Footer.objects.first()
    posts_list = Posts.publishedmgr.all()

    tag=None

    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        posts_list = posts_list.filter(tags__in=[tag])

    # PAGINATOR
    paginator = Paginator(posts_list, 11, allow_empty_first_page=True, error_messages={"no_results": "Page does not exist"},)
    page_number = request.GET.get('page', 1)
    try:
        posts = paginator.page(page_number)
    except PageNotAnInteger:
        return render(request, "blog/errors/404.html")
    except EmptyPage:
        return render(request, "blog/errors/404.html")
    except InvalidPage:
        return render(request, "blog/errors/404.html")


    context = {'footer': footer_obj,'posts': posts, 'tag': tag}
    return render(request, "blog/main.html",context)


# def post_detail(request, pk):
#     try:
#         post = Posts.objects.get(pk=id)
#         context = {'post': post}
#     except Posts.DoesNotExist:
#         raise Http404("Post does not exist")
#
#     return render(request, "blog/posts/post_detail.html",context)

# def post_detail(request, year, month, day, slug):
#     post = get_object_or_404(Posts, status=Posts.Status.PUBLISHED,
#                              slug=slug, published__year=year, published__month=month, published__day=day)
#     comments = post.comments.filter(active=True)
#     form = CommentForm()
#
#     footer = Footer.objects.first()
#     context = {'post': post, 'footer': footer, 'comments': comments, 'form': form}
#     return render(request, "blog/posts/post_detail.html",context)

def post_detail(request, year, month, day, slug):
    post = get_object_or_404(Posts, status=Posts.Status.PUBLISHED,
                             slug=slug, published__year=year, published__month=month, published__day=day)


    comments = post.comments.filter(active=True)
    form = CommentForm()

    post_tags_ids = post.tags.values_list('id', flat=True)
    similar_posts = Posts.publishedmgr.filter(tags__in=post_tags_ids).exclude(id=post.id)
    similar_posts = similar_posts.annotate(
       same_tags=Count('tags')).order_by('-same_tags', '-published')[:4]


    footer = Footer.objects.first()
    context = {'post': post, 'footer': footer, 'comments': comments, 'form': form, 'similar_posts':similar_posts}
    return render(request, "blog/post_detail.html",context)

@require_POST
@ratelimit(key='ip', rate='1/m', block=True)
def post_comment(request, post_id):
    post = get_object_or_404(
        Posts,
        id=post_id,
        status=Posts.Status.PUBLISHED
    )

    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.save()
        messages.success(request, '✅ Comment added successfully')
    else:
        messages.error(request, '❌ Error adding comment.')

    return redirect(post.get_absolute_url())


# ############ POSTGRESS SEACRH ############# #
# def post_search(request):
#     form = SearchForm()
#     query = None
#     results = []
#
#     footer = Footer.objects.first()
#
#     if 'query' in request.GET:
#         form = SearchForm(request.GET)
#
#         if form.is_valid():
#             query = form.cleaned_data['query']
#
#             results = (
#                 Posts.publishedmgr
#                 .annotate(
#                     similarity=(
#                             TrigramSimilarity('title', query) +
#                             TrigramSimilarity('body', query)
#                     )
#                 )
#                 .filter(
#                     Q(title__icontains=query) |
#                     Q(body__icontains=query) |
#                     Q(similarity__gt=0.1)
#                 )
#                 .order_by('-similarity')
#             )
#
#     return render(
#         request,
#         "blog/search.html",
#         {
#             'form': form,
#             'query': query,
#             'results': results,
#             'footer': footer,
#         }
#     )

from django.db.models import Q

def post_search(request):
    form = SearchForm()
    query = None
    results = []
    footer = Footer.objects.first()

    if 'query' in request.GET:
        form = SearchForm(request.GET)

        if form.is_valid():
            query = form.cleaned_data['query']

            results = (
                Posts.publishedmgr
                .filter(
                    Q(title__icontains=query) |
                    Q(body__icontains=query)
                )
                .distinct()
            )

    return render(
        request,
        "blog/search.html",
        {
            'form': form,
            'query': query,
            'results': results,
            'footer': footer,
        }
    )


def policy_page(request):
    footer = Footer.objects.first()
    return render(request, "blog/policy.html", {'footer': footer})




