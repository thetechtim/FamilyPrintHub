from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.roles import can_change_print_status, can_manage_prints
from accounts.access import family_access_required, has_family_access
from .forms import CommunityNoticeForm, FilterForm, PrintJobForm, StatusForm
from .models import CommunityNotice, PrintJob


def can_edit(request, job):
    return job.status == PrintJob.Status.NEW and (
        has_family_access(request) or can_manage_prints(request.user)
        or (request.user.is_authenticated and request.user.pk == job.requester_id)
    )


@family_access_required
def job_list(request):
    jobs = PrintJob.objects.select_related("requester")
    counts = dict(PrintJob.objects.values("status").annotate(total=Count("id")).values_list("status", "total"))
    metrics = [
        {"value": "", "label": "Alle Wünsche", "count": sum(counts.values())},
        {"value": PrintJob.Status.NEW, "label": "Neu", "count": counts.get(PrintJob.Status.NEW, 0)},
        {"value": PrintJob.Status.PRINTING, "label": "Im Druck", "count": counts.get(PrintJob.Status.PRINTING, 0)},
        {"value": PrintJob.Status.DONE, "label": "Fertig", "count": counts.get(PrintJob.Status.DONE, 0)},
    ]
    form = FilterForm(request.GET or None)
    if form.is_valid():
        if form.cleaned_data["q"]:
            jobs = jobs.filter(title__icontains=form.cleaned_data["q"])
        if form.cleaned_data["status"]:
            jobs = jobs.filter(status=form.cleaned_data["status"])
        if form.cleaned_data["requester"]:
            name = form.cleaned_data["requester"]
            jobs = jobs.filter(Q(requester_label__icontains=name) | Q(
                requester_label="", requester__username__icontains=name
            ))
    return render(request, "printjobs/list.html", {
        "jobs": jobs, "filter_form": form, "metrics": metrics,
        "community_notice": CommunityNotice.objects.filter(pk=1).first(),
        "selected_status": request.GET.get("status", ""), "filtered": bool(request.GET),
    })


@family_access_required
def edit_community_notice(request):
    if not (request.user.is_authenticated and request.user.is_superuser):
        raise PermissionDenied
    notice = CommunityNotice.objects.filter(pk=1).first() or CommunityNotice()
    form = CommunityNoticeForm(request.POST if request.method == "POST" else None, instance=notice)
    if request.method == "POST" and form.is_valid():
        notice = form.save(commit=False)
        notice.pk = 1
        notice.save()
        messages.success(request, "Information wurde gespeichert.")
        return redirect("printjobs:list")
    return render(request, "printjobs/form.html", {"form": form, "heading": "Information für die Familie"})


@family_access_required
def job_detail(request, pk):
    job = get_object_or_404(PrintJob.objects.select_related("requester"), pk=pk)
    manager = can_change_print_status(request.user)
    return render(request, "printjobs/detail.html", {
        "job": job, "can_edit": can_edit(request, job),
        "status_form": StatusForm(job=job) if manager else None,
    })


@family_access_required
def job_create(request):
    form = PrintJobForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        job = form.save(commit=False)
        job.requester = request.user if request.user.is_authenticated else None
        job.save()
        messages.success(request, "Druckwunsch wurde eingetragen.")
        return redirect("printjobs:detail", pk=job.pk)
    return render(request, "printjobs/form.html", {"form": form, "heading": "Neuer Druckwunsch"})


@family_access_required
def job_edit(request, pk):
    job = get_object_or_404(PrintJob, pk=pk)
    if not can_edit(request, job):
        raise PermissionDenied
    form = PrintJobForm(request.POST if request.method == "POST" else None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Druckwunsch wurde gespeichert.")
        return redirect("printjobs:detail", pk=job.pk)
    return render(request, "printjobs/form.html", {"form": form, "heading": "Druckwunsch bearbeiten"})


@family_access_required
@require_POST
def job_delete(request, pk):
    job = get_object_or_404(PrintJob, pk=pk)
    if not can_edit(request, job):
        raise PermissionDenied
    job.delete()
    messages.success(request, "Druckwunsch wurde gelöscht.")
    return redirect("printjobs:list")


@family_access_required
@require_POST
def job_status(request, pk):
    if not can_change_print_status(request.user):
        raise PermissionDenied
    job = get_object_or_404(PrintJob, pk=pk)
    form = StatusForm(request.POST, job=job)
    if form.is_valid():
        job.status = form.cleaned_data["status"]
        job.save(update_fields=["status"])
        messages.success(request, "Druckstatus wurde geändert.")
        return redirect("printjobs:detail", pk=job.pk)
    return render(request, "printjobs/detail.html", {
        "job": job, "can_edit": can_edit(request, job), "status_form": form,
    }, status=400)
