from accounts.models import Profile


class ProfileMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            user = request.user
            if user.is_authenticated:
                profile = Profile.objects.get(user=user)
                request.profile = profile
            else:
                request.profile = None

        except Profile.DoesNotExist:
            request.profile = None

        return self.get_response(request)
