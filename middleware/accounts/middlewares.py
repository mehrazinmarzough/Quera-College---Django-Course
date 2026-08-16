from accounts.models import Profile


class ProfileMiddleware:
    #TODO
        # - Define __init__(self, get_response) and store get_response on the instance.
        # - Implement __call__(self, request).
        # - If the request has a user and the user is authenticated, try to fetch
        #   the Profile related to that user from the database.
        # - If the profile does not exist, set it to None.
        # - Attach the result to the request as request.profile.
        # - Finally call self.get_response(request) and return the response.
    pass
