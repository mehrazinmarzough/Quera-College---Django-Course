from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required, permission_required
from django.views.decorators.http import require_http_methods
from django.shortcuts import render, redirect, get_object_or_404
from .forms import ReportForm
from .models import Report
from django.urls import reverse

# این فایل عمداً ناقص است.
# شما باید منطق مجوزدهی و کنترل دسترسی را اینجا پیاده‌سازی کنید.


def report_list_view(request):
    user = request.user
    if user.is_authenticated and user.has_perm("reports.view_private_report"):
        reports = Report.objects.all()
    else:
        reports = Report.objects.filter(is_public=True)

    return render(request, 'reports/report_list.html', context={'reports': reports})


def report_detail_view(request, pk):
    user = request.user
    req_report = get_object_or_404(Report, pk=pk)
    if req_report.is_public:
        report = req_report
    else:
        if req_report.reporter == user.username or user.has_perm('reports.view_private_report'):
            report = req_report
        else:
            raise PermissionDenied

    return render(request, 'reports/report_detail.html', context={'report': report})


@login_required
@permission_required('reports.add_report', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def report_create_view(request):
    if request.method == 'GET':
        form = ReportForm()
        return render(request, 'reports/report_form.html', context={
            'form': form,
            'mode': 'create'})
    else:
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user.username
            report.save()
            messages.success(request, f"گزارش «{report.title}» با موفقیت ایجاد شد ✨")
            # return reverse('reports:report-detail', [report.pk])
            return redirect('reports:report-detail', pk=report.pk)
        else:
            messages.error(request, "اطلاعات فرم نامعتبر است. لطفاً دوباره بررسی کنید.")
            return render(request, 'reports/report_form.html', context={
                'form': form,
                'mode': 'update'})


@login_required
@require_http_methods(['GET', 'POST'])
def report_update_view(request, pk):
    report = get_object_or_404(Report, pk=pk)
    user = request.user
    eligible = report.reporter == user.username or user.has_perm('reports.edit_any_report')
    if not eligible:
        raise PermissionDenied

    if request.method == 'GET':
        form = ReportForm(instance=report)
        return render(request, 'reports/report_form.html', context={
            'form': form,
            'object': report,
            'mode': 'update',})
    else:
        form = ReportForm(request.POST, instance=report)
        if form.is_valid():
            report = form.save()
            messages.success(request, f"گزارش «{report.title}» با موفقیت ویرایش شد ✨")
            # return reverse('reports:report-detail', [report.pk])
            return redirect('reports:report-detail', pk=report.pk)
        else:
            messages.error(request, "اطلاعات فرم نامعتبر است. لطفاً دوباره بررسی کنید.")
            return render(request, 'reports/report_form.html', context={
                'form': form,
                'object': report,
                'mode': 'update'})


@login_required
@require_http_methods(['GET', 'POST'])
def report_delete_view(request, pk):
    report = get_object_or_404(Report, pk=pk)
    user = request.user
    eligible = report.reporter == user.__str__() or user.groups.filter(name='Supervisors').exists()
    if not eligible:
        raise PermissionDenied

    if request.method == 'GET':
        return render(request, 'reports/report_confirm_delete.html',context={
            'report': report
        })
    else:
        title = report.title
        report.delete()
        messages.success(request, f"گزارش «{title}» حذف شد.")
        # return reverse('reports:report-list')
        return redirect('reports:report-list')
