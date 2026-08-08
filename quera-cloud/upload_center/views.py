import aiofiles
from django.shortcuts import render

from .forms import UploadFileForm


async def handle_uploaded_file(file, file_name):
    """awaitable function to upload a file and put it in media folder"""
    async with aiofiles.open(f"media/{file_name}", "wb+") as destination:
        async for chunk in file.chunks():
            await destination.write(chunk)


async def upload(request):
    # Pass the `request.FILES` and `request.POST` to the form
    # and also pass the file to `handle_uploaded_file` function
    #
    # You should render the `upload.html` template with the
    # proper context

    context = {}
    return render(request, 'upload.html', context)
