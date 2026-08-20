"""
Filtrage manuel de la liste des lieux à partir des query params, sans
dépendance à django-filter (pour rester léger).

Query params supportés : category, city, area, min_rating, price_level, search
"""

from django.db.models import Q


def filter_places_queryset(queryset, query_params):
    category = query_params.get("category")
    if category:
        queryset = queryset.filter(
            Q(category__slug=category) | Q(category_id=category if category.isdigit() else None)
        )

    city = query_params.get("city")
    if city:
        queryset = queryset.filter(city__iexact=city)

    area = query_params.get("area")
    if area:
        queryset = queryset.filter(area__iexact=area)

    min_rating = query_params.get("min_rating")
    if min_rating:
        queryset = queryset.filter(rating__gte=min_rating)

    price_level = query_params.get("price_level")
    if price_level:
        queryset = queryset.filter(price_level=price_level)

    search = query_params.get("search")
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search) | Q(type__icontains=search) | Q(description__icontains=search)
        )

    return queryset
