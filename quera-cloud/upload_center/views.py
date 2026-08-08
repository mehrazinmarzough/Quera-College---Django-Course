import aiofiles
from django.shortcuts import render

from .forms import UploadFileForm


async def handle_uploaded_file(file, file_name):
    """awaitable function to upload a file and put it in media folder"""
    async with aiofiles.open(f"media/{file_name}", "wb+") as destination:
        for chunk in file.chunks():
            await destination.write(chunk)


async def upload(request):
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            name = form.cleaned_data["file_name"]
            file = form.cleaned_data["file"]

            await handle_uploaded_file(file, name)

            return render(request, 'upload.html', {'form': form, 'success': True})
    else:
        form = UploadFileForm()
    return render(request, 'upload.html', {'form': form})
