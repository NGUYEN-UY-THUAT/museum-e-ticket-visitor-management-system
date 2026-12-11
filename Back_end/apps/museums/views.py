from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import services
from .serializers import MuseumQuerySerializer


@api_view(["GET"])
def museum_list(request):
    """GET /api/museums — danh sách có lọc / sắp xếp / phân trang.
    Trả về {items, total, page, pageSize, totalPages}; ?all=1 trả về toàn bộ (mảng)."""
    q = MuseumQuerySerializer(data=request.query_params)
    q.is_valid(raise_exception=True)
    p = q.validated_data
    if p["all"]:
        return Response(sorted(services.museums.all(), key=lambda m: m["id"]))
    return Response(services.search(
        keyword=p["keyword"], city=p["city"], type=p["type"], sort=p["sort"], open_now=p["openNow"],
        lat=p.get("lat"), lng=p.get("lng"), page=p["page"], page_size=p["pageSize"],
    ))


@api_view(["GET"])
def museum_detail(request, pk):
    """GET /api/museums/<id>"""
    m = services.get_museum(pk)
    m["open_now"] = services.is_open_now(m)
    return Response(m)


@api_view(["GET"])
def museum_stats(request):
    """GET /api/museums/stats -> {partner_count, museum_count}"""
    return Response(services.stats())
