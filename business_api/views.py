from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView
from access_control.services import can_access, get_effective_permissions


User = get_user_model()


def mock_documents():
    users = list(User.objects.filter(is_active=True).order_by("id").values("id", "email"))
    return [
        {"id": index, "title": f"Document of {user['email']}", "owner_id": user["id"]}
        for index, user in enumerate(users, start=1)
    ]


def get_document(pk):
    return next((item for item in mock_documents() if item["id"] == pk), None)


class DocumentListView(APIView):
    resource_code = "documents"

    def get(self, request):
        permissions = get_effective_permissions(request.user, self.resource_code)
        if not (permissions.can_read or permissions.can_read_all):
            raise PermissionDenied("Reading documents is forbidden")
        items = mock_documents()
        if not permissions.can_read_all:
            items = [item for item in items if item["owner_id"] == request.user.id]
        return Response(items)

    def post(self, request):
        if not can_access(request.user, self.resource_code, "create"):
            raise PermissionDenied("Creating documents is forbidden")
        title = request.data.get("title")
        if not title:
            return Response({"title": ["This field is required."]}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {"id": 999, "title": title, "owner_id": request.user.id},
            status=status.HTTP_201_CREATED,
        )


class DocumentDetailView(APIView):
    resource_code = "documents"

    def _object(self, pk):
        item = get_document(pk)
        if item is None:
            raise NotFound("Document not found")
        return item

    def get(self, request, pk):
        item = self._object(pk)
        if not can_access(request.user, self.resource_code, "read", item["owner_id"]):
            raise PermissionDenied("Reading this document is forbidden")
        return Response(item)

    def patch(self, request, pk):
        item = self._object(pk)
        if not can_access(request.user, self.resource_code, "update", item["owner_id"]):
            raise PermissionDenied("Updating this document is forbidden")
        item["title"] = request.data.get("title", item["title"])
        return Response(item)

    def delete(self, request, pk):
        item = self._object(pk)
        if not can_access(request.user, self.resource_code, "delete", item["owner_id"]):
            raise PermissionDenied("Deleting this document is forbidden")
        return Response(status=status.HTTP_204_NO_CONTENT)
