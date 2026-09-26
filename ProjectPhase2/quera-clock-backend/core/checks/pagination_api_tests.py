from rest_framework.request import Request
from rest_framework.test import APIRequestFactory, APISimpleTestCase

from core.pagination import DefaultPagination


class PaginationAPIChecks(APISimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.items = list(range(25))

    def paginate(self, query_string=""):
        request = Request(
            self.factory.get(f"/items/{query_string}")
        )

        paginator = DefaultPagination()
        page = paginator.paginate_queryset(
            self.items,
            request,
        )

        return paginator, page

    def test_default_pagination_returns_ten_items(self):
        _, page = self.paginate()

        self.assertEqual(len(page), 10)

    def test_limit_parameter_controls_page_size(self):
        _, page = self.paginate("?limit=5")

        self.assertEqual(len(page), 5)

    def test_offset_parameter_controls_start_position(self):
        _, page = self.paginate("?limit=5&offset=10")

        self.assertEqual(len(page), 5)
        self.assertEqual(page, list(range(10, 15)))

    def test_large_limit_is_limited_to_max_limit(self):
        items = list(range(150))

        request = Request(
            self.factory.get("/items/?limit=200")
        )

        paginator = DefaultPagination()
        page = paginator.paginate_queryset(items, request)

        self.assertEqual(len(page), 100)

    def test_paginated_response_contains_standard_keys(self):
        paginator, page = self.paginate("?limit=5")

        response = paginator.get_paginated_response(page)

        self.assertEqual(
            set(response.data.keys()),
            {"count", "next", "previous", "results"},
        )