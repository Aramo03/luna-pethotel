from decimal import Decimal, InvalidOperation

from django.db.models import Q
from rest_framework import filters, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class ShopPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 48


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CategorySerializer
    permission_classes = (AllowAny,)
    queryset = Category.objects.filter(is_active=True)


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = (AllowAny,)
    pagination_class = ShopPagination
    filter_backends = (filters.SearchFilter, filters.OrderingFilter)
    search_fields = ("name", "short_description", "description", "category__name")
    ordering_fields = ("name", "price", "discount_price", "rating", "created_at")
    ordering = ("-is_featured", "-created_at")

    def get_queryset(self):
        queryset = (
            Product.objects.filter(is_available=True, category__is_active=True)
            .select_related("category")
            .prefetch_related("additional_images")
        )

        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category__slug=category)

        suitable_for = self.request.query_params.get("suitable_for", "").lower()
        if suitable_for in {Product.SuitableFor.DOG, Product.SuitableFor.CAT}:
            queryset = queryset.filter(Q(suitable_for=suitable_for) | Q(suitable_for=Product.SuitableFor.BOTH))
        elif suitable_for == Product.SuitableFor.BOTH:
            queryset = queryset.filter(suitable_for=Product.SuitableFor.BOTH)

        featured = self.request.query_params.get("featured", "").lower()
        if featured in {"true", "1", "yes"}:
            queryset = queryset.filter(is_featured=True)
        elif featured in {"false", "0", "no"}:
            queryset = queryset.filter(is_featured=False)

        for param, lookup in (("min_price", "price__gte"), ("max_price", "price__lte")):
            raw_value = self.request.query_params.get(param)
            if raw_value:
                try:
                    amount = Decimal(raw_value)
                    if amount >= 0:
                        queryset = queryset.filter(**{lookup: amount})
                except (InvalidOperation, ValueError):
                    continue

        return queryset
