from drf_spectacular.utils import extend_schema
from rest_framework.authtoken.models import Token
from rest_framework.request import Request
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from modules.auths.repository import get_or_create_user
from modules.auths.services import GoogleOAuthService, OAuthStateValidationError


class GoogleLoginAPIView(APIView):
    permission_classes = []
    @extend_schema(
        tags=["Авторизация"],
        summary="Вход пользователя",
        description="Вход пользователя через Google"

    )
    def get(self, request: Request):
        url = GoogleOAuthService().get_auth_url()
        return Response({"URL": url})


class GoogleCallbackAPIView(APIView):
    permission_classes = []
    @extend_schema(
        tags=["Авторизация"],
        summary="Callback авторизации из Google"
    )
    def get(self, request, *args, **kwargs):
        code = request.GET.get("code")
        state = request.GET.get("state")

        auth_service = GoogleOAuthService()
        try:
            auth_service.check_state(state)
        except OAuthStateValidationError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)


        if not code:
            return Response(
                {"error": "Code not provided"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            tokens = auth_service.exchange_code_for_tokens(code)

            user_data = auth_service.verify_id_token(tokens["id_token"])

            if not user_data.get("email_verified"):
                return Response(
                    {"error": "Email not verified"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            user = get_or_create_user(user_data)
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                "token": str(token),
            })

        except Exception:
            return Response(
                {"error": "Authentication failed"},
                status=status.HTTP_400_BAD_REQUEST
            )