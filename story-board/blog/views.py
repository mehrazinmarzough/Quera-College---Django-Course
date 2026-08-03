from django.contrib import messages
from django.urls import reverse_lazy
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse

from blog.models import Post
from blog.forms import PostCreateForm


class PostListView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'


class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'


class PostCreateView(CreateView):
    model = Post
    form_class = PostCreateForm
    template_name = 'blog/post_form.html'
    pk_url_kwarg = 'pk'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = kwargs.get('form', PostCreateForm())
        context['mode'] = 'create'
        return context

    def post(self, request, *args, **kwargs):
        form = PostCreateForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save()
            messages.success(request, 'پست جدید با موفقیت ساخته شد ✨')
            return redirect(reverse('blog:post_detail', args=[post.pk]))
        messages.error(request, 'لطفاً خطاهای فرم را برطرف کنید.')
        self.object = None
        context = self.get_context_data(form=form)
        return self.render_to_response(context)


class PostUpdateView(UpdateView):
    model = Post
    form_class = PostCreateForm
    template_name = 'blog/post_form.html'
    pk_url_kwarg = 'pk'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        post = self.get_object()
        context['form'] = kwargs.get('form', PostCreateForm(instance=post))
        context['post'] = post
        context['mode'] = 'update'

        return context

    def post(self, request, *args, **kwargs):
        post = self.get_object()
        self.object = post
        form = PostCreateForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            post = form.save()
            messages.success(request, f'پست {post.title} با موفقیت ویرایش شد ✨')
            return redirect(reverse('blog:post_detail', args=[post.pk]))
        messages.error(request, 'اطلاعات فرم نامعتبر است. لطفاً دوباره بررسی کنید.')
        context = self.get_context_data(form=form)
        return self.render_to_response(context)


class PostDeleteView(DeleteView):
    model = Post
    template_name = 'blog/post_confirm_delete.html'
    pk_url_kwarg = 'pk'

    def post(self, request, *args, **kwargs):
        post = self.get_object()
        title = post.title
        post.delete()
        messages.success(request, f'پست «{title}» حذف شد.')
        return redirect(reverse_lazy('blog:post_list'))
