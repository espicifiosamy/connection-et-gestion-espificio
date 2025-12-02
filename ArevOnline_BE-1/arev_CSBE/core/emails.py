from djoser.email import (
    ActivationEmail as BaseActivationEmail,
    PasswordResetEmail as BasePasswordResetEmail,
)
from django.utils.encoding import force_str
from djoser.utils import encode_uid
from django.contrib.auth.tokens import default_token_generator
from core.tasks import send_djoser_email
from django.conf import settings
from urllib.parse import urljoin


class ActivationEmail(BaseActivationEmail):
    def send(self, to):
        """
        Ne passe à Celery que des primitives JSON (pas d'objet user, pas de request).
        """
        ctx = dict(self.context or {})
        user = ctx.get("user")

        uid = ctx.get("uid") or encode_uid(user.pk)
        token = ctx.get("token") or default_token_generator.make_token(user)
        base_be = f"{ctx.get("protocol")}://{ctx.get("domain")}/"
        logo_url = ctx.get("logo_url")
        bg_url = base_be + settings.MEDIA_URL + "images/background-light.png"

        payload = {
            "kind": "activation",
            "to": to if isinstance(to, (list, tuple)) else [to],
            "user_id": user.pk,
            "uid": force_str(uid),
            "token": force_str(token),
            "activation_url": ctx.get("activation_url") or ctx.get("url"),
            "site_name": ctx.get("site_name"),
            "domain": ctx.get("domain"),
            "logo_url": logo_url,
            "bg_url": bg_url
        }
        send_djoser_email.delay(payload)


class PasswordResetEmail(BasePasswordResetEmail):
    """
    Email de réinitialisation de mot de passe personnalisé :
    - Envoie un payload complet à la tâche Celery.
    """

    def send(self, to):


        # Récupère le contexte enrichi (fusionné)
        ctx = self.get_context_data()
        #ctx = dict(self.context or {})
        user = ctx.get("user")
        base_be = f"{ctx.get("protocol")}://{ctx.get("domain")}/"
        logo_url = base_be + settings.MEDIA_URL + "images/AREV.avif"
        bg_url = base_be + settings.MEDIA_URL + "images/background-light.png"

        print(bg_url)
        

        # Prépare le payload envoyé à ton worker Celery
        payload = {
            "kind": "password_reset",
            "to": to if isinstance(to, (list, tuple)) else [to],
            "user_id": user.pk,
            "uid": force_str(ctx.get("uid") or ""),
            "token": force_str(ctx.get("token") or ""),
            "frontend_url": ctx.get("frontend_url"),
            "site_name": ctx.get("site_name"),
            "logo_url": logo_url,
            "bg_url": bg_url,
            "protocol": settings.DJOSER.get("PROTOCOL"),
            "domain": settings.DJOSER.get("DOMAIN"),

        }
        send_djoser_email.delay(payload)