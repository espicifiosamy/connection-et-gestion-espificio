from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.contenttypes.fields import GenericRelation
from tags.models import TaggedItem
from pathlib import Path
from images.models import ImageItem

class UserManager(BaseUserManager):
    """Manager personnalisé pour User avec email comme identifiant"""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_("L'adresse email doit être renseignée"))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError(_("Le superuser doit avoir is_staff=True."))
        if extra_fields.get("is_superuser") is not True:
            raise ValueError(_("Le superuser doit avoir is_superuser=True."))

        return self.create_user(email, password, **extra_fields)

# Create your models here.
class User(AbstractUser):
    username = None  # on supprime le champ username
    email = models.EmailField(_("Adresse e-mail"), unique=True)
    is_staff = models.BooleanField(
        _("Membre d'Arev"),
        default=False,
        help_text=_("Indique si l'utilisateur peut se connecter au site d’administration de la plateforme."),
    )
    is_superuser = models.BooleanField(
        _("Administrateur Plateforme"),
        default=False,
        help_text=_("Indique que cet utilisateur a tous les droits"),
    )

    config = models.ForeignKey("WebConfig", 
                               verbose_name=_("parametrage"),
                               help_text=_("Preciser le profil d'application à utiliser pour cet utilisateur"),
                               blank=True, null=True, on_delete=models.SET_NULL, related_name="users")

    USERNAME_FIELD = "email"        # champ utilisé pour l'authentification
    REQUIRED_FIELDS = []            # pas d'autre champ obligatoire

    objects = UserManager()         # on attache le manager custom

    def __str__(self):
        return self.email
  
    class Meta:
      verbose_name = _("Utilisateur")
      verbose_name_plural = _("Utilisateur")

class EmailTemplate(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True,max_length=250)
    title = models.CharField(max_length=100)
    content = models.TextField()
    footer = models.CharField(max_length=250, blank=True)

    def __str__(self) -> str:
        return self.name

    class Meta:
        verbose_name = "Modèle d’email"
        verbose_name_plural = "Modèles d’email"

class ChakraTemplate(models.Model):

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    chakra = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Modèle d’UI"
        verbose_name_plural = "Modèles d’UI"

    def __str__(self) -> str:
        return self.name


class WebConfig(models.Model):
    name = models.CharField(_("nom"), max_length=100)
    logo = GenericRelation(ImageItem, related_query_name="for_Webconfig")

    introduction = models.TextField(_("introduction"), help_text=_("Texte d’introduction affiché sur la page d’accueil de l’application"), default="Bienvenue sur cette application")


    emailTemplate = models.ForeignKey(EmailTemplate, 
                               verbose_name=_("Modèle d’email"),
                               help_text=_("Modèle d’email à utiliser pour les notifications envoyées par la    plateforme"),
                               blank=True, null=True, on_delete=models.SET_NULL, related_name="email_templates")  
    
    ui_template = models.ForeignKey(ChakraTemplate,
                               verbose_name=_("Modèle d’UI"),
                               help_text=_("Modèle d’interface utilisateur à utiliser pour cette application"),
                               blank=True, null=True, on_delete=models.SET_NULL, related_name="ui_templates")


    config = models.JSONField(_("configuration"))

    sales_email = models.EmailField(_("email du commercial"))
    category = models.ManyToManyField("Category")
    tags_rel = GenericRelation(TaggedItem, related_query_name="profils") 

    @property
    def logo_item(self):
        return self.logo.first() 

    @property
    def tagged_item(self):
        # ergonomie façon OneToOne : 0..1 objet
        return self.tags_rel.first()
    
    class Meta:
        ordering = ["name"]
        verbose_name = _("Profil")
        verbose_name_plural = _("Profils")

    def __str__(self):
        return f"{self.name}"

class Category(models.Model):
    name = models.CharField(_("nom"), max_length=100)
    slug = models.SlugField(_("slug"), max_length=100, unique=True)
    description = models.TextField(_("description"))
    display_order = models.PositiveSmallIntegerField(_("ordre d'affichage"), default=0)
    color = models.CharField(_("couleur"), max_length=7, default="#FFFFFF", help_text=_("Couleur au format hexadécimal, ex: #RRGGBB"))
    image_items = GenericRelation(ImageItem, related_query_name="for_categories")

    class Meta:
         ordering = ["display_order"]
         verbose_name = _("catégorie")
         verbose_name_plural = _("catégories")


    def __str__(self):
         return f"{self.name}"
    
class Product(models.Model):
    category = models.ForeignKey("Category", on_delete=models.CASCADE, related_name="products")
    name = models.CharField(_("nom"), max_length=100)
    slug = models.SlugField(_("slug"), max_length=100, unique=True)
    description = models.TextField(_("description"))
    display_order = models.PositiveSmallIntegerField(_("ordre d'affichage"), default=0)
    image_items = GenericRelation(ImageItem, related_query_name="for_products")


    REQUIRED_FIELDS = ['category', 'slug']            # pas d'autre champ obligatoire

    class Meta:
        ordering = ["display_order"]
        verbose_name = _("produit ou service")
        verbose_name_plural = _("produits et services")


    def __str__(self):
        return self.name
    

class Newsletter(models.Model):
    title = models.CharField(_("titre"), max_length=100)
    published_on = models.DateField(_("date de publication"), auto_now_add=True, db_index=True)
    # -> PDF stocké comme fichier (dans MEDIA_ROOT)
    pdf = models.FileField(_("PDF"), upload_to="newsletters/%Y/%m", max_length=255)

    class Meta:
        verbose_name = _("newsletter")
        verbose_name_plural = _("newsletters")
        ordering = ("-published_on", "-id")  # la plus récente d'abord

    def __str__(self):
        return self.title

    @property
    def filename(self) -> str:
        return Path(self.pdf.name).name
