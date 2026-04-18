from typing import ClassVar

from django_filters import rest_framework as filters

from modules.posts.models import Post


class PostFilter(filters.FilterSet):
    created_at_after = filters.DateFilter(field_name="created_at", lookup_expr="date__gte")
    created_at_before = filters.DateFilter(field_name="created_at", lookup_expr="date__lte")

    class Meta:
        model = Post
        fields: ClassVar = ["author", "created_at_after", "created_at_before"]