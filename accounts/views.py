from rest_framework import generics, permissions, status
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User
from config.exceptions import error_response
from accounts.serializers import LoginSerializer, RegisterSerializer, UserSerializer
from core.media import InvalidImageError, delete_stored_image, store_uploaded_image


def _tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


class RegisterView(generics.CreateAPIView):
    """POST /api/v1/auth/register/"""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"user": UserSerializer(user).data, "tokens": _tokens_for_user(user)},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """POST /api/v1/auth/login/"""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        return Response(
            {"user": UserSerializer(user).data, "tokens": _tokens_for_user(user)}
        )


class MeView(APIView):
    """GET /api/v1/auth/me/"""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class AvatarUploadView(APIView):
    """
    POST /api/v1/auth/me/avatar/  (multipart/form-data, champ "avatar")

    Stocke uniquement le CHEMIN relatif en base (colonne avatar_url) ; l'URL
    complète renvoyée au client est reconstruite via MEDIA_BASE_URL (voir
    core/media.py). L'ancien avatar est supprimé du stockage s'il y en avait un.
    """

    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser]

    def post(self, request):
        uploaded_file = request.FILES.get("avatar")
        if uploaded_file is None:
            return error_response("validation_error", "Champ 'avatar' manquant.", status.HTTP_400_BAD_REQUEST)

        try:
            relative_path = store_uploaded_image(uploaded_file, subdir="avatars")
        except InvalidImageError as exc:
            return error_response("validation_error", str(exc), status.HTTP_400_BAD_REQUEST)

        user = request.user
        old_path = user.avatar_url
        user.avatar_url = relative_path
        user.save(update_fields=["avatar_url", "updated_at"])
        delete_stored_image(old_path)

        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
