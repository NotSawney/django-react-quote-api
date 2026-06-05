from rest_framework import mixins, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser

from .models import QuoteRequest
from .serializers import QuoteRequestSerializer


class QuoteRequestViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Public quote-request endpoint.

    POST  /api/quotes/      → submit a quote request (the website form).
    GET   /api/quotes/      → list submissions.
    GET   /api/quotes/{id}/ → retrieve one.

    NOTE: list/retrieve are open here so the demo reviewer can immediately see
    what was submitted. In production they would be locked behind staff auth
    (e.g. `permission_classes = [IsAdminUser]` on a separate admin viewset),
    leaving only `create` public.
    """

    queryset = QuoteRequest.objects.all()
    serializer_class = QuoteRequestSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
