from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import AuthenticationFailed

from user_app.api.serializers import RegistrationSerializer
from user_app import models


# def get_tokens_for_user(account):
#     if not account.is_active:
#         raise AuthenticationFailed("User is not active")

#     refresh = RefreshToken.for_user(account)
#     return  {
#             'refresh': str(refresh),
#             'access': str(refresh.access_token),
#             }

@api_view(["POST",])
def registration_view(request):
    serializer = RegistrationSerializer(data=request.data)

    if serializer.is_valid():
        account = serializer.save()

        data = {
            "response": "Registration Successful!",
            "username": account.username,
            "email": account.email,
        }

        token, _ = Token.objects.get_or_create(user=account)
        data["token"] = token.key

        return Response(data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    Token.objects.filter(user=request.user).delete()
    return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)

