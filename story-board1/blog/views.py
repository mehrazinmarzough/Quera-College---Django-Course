from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.contrib import messages
from django.views.generic import DetailView, ListView
from django.urls import reverse

from blog.models import Post
from blog.forms import PostCreateForm


class PostListCreateView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = kwargs.get('form', PostCreateForm())
        return context

    def post(self, request, *args, **kwargs):
        self.object_list = self.get_queryset()
        form = PostCreateForm(request.POST, request.FILES or None)
        if form.is_valid():
            form.save()
            messages.success(request, 'پست جدید با موفقیت ساخته شد ✨')
            return redirect(reverse('blog:post_list'))
        messages.error(request, 'لطفاً خطاهای فرم را برطرف کنید.')
        context = self.get_context_data(form=form)
        return self.render_to_response(context)


class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'
    pk_url_kwarg = "pk"

