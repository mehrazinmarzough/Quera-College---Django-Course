from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.contrib import messages
from django.urls import reverse

from blog.models import Post
from blog.forms import PostCreateForm


class PostListCreateView(View):
    def get(self, request):
        posts = Post.objects.all()
        form = PostCreateForm()
        return render(request=request,
                      template_name='blog/post_list.html',
                      context={
                          'posts': posts,
                          'form': form})

    def post(self, request):
        form = PostCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.add_message(request, messages.SUCCESS, 'پست جدید با موفقیت ساخته شد ✨')
            url = reverse('blog:post_list')
            return redirect(url)
        else:
            posts = Post.objects.all()
            messages.add_message(request, messages.ERROR, 'لطفاً خطاهای فرم را برطرف کنید.')
            return render(request=request,
                          template_name='blog/post_list.html',
                          context={
                            'posts': posts,
                            'form': form})


class PostDetailView(View):
    def get(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        return render(request=request,
                      template_name='blog/post_detail.html',
                      context={
                          'post': post
                      })
