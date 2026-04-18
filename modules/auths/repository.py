from django.contrib.auth import get_user_model

User = get_user_model()


def get_or_create_user(data: dict):
    email = data["email"]
    user, created = User.objects.get_or_create(
        email=email,
        username=email
    )
    return user