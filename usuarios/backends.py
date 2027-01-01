from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q


class EmailOrUsernameBackend(ModelBackend):
    """
    Permite iniciar sesión con nombre de usuario o con correo electrónico.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        if username is None:
            username = kwargs.get(UserModel.USERNAME_FIELD)
        if username is None or password is None:
            return None

        username = username.strip()
        users = UserModel._default_manager.filter(
            Q(**{f"{UserModel.USERNAME_FIELD}__iexact": username}) | Q(email__iexact=username)
        )

        # Probamos candidatos (prioriza coincidencia por username exacto/ci del campo principal)
        for user in users.order_by("id"):
            if user.check_password(password) and self.user_can_authenticate(user):
                return user

        # Ejecutar hasher aunque no exista usuario (mitiga timing attacks)
        UserModel().set_password(password)
        return None
