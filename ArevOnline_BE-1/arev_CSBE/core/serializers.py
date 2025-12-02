from djoser.serializers import UserSerializer as BaseUserSerializer, UserCreateSerializer as BaseUserCreateSerializer, SendEmailResetSerializer
from rest_framework.serializers import ModelSerializer,SerializerMethodField, Serializer, CharField
from .models import Category, WebConfig, Product, Newsletter
from django.contrib.contenttypes.models import ContentType
from images.serializers import ImageItemSerializer
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from djoser.utils import decode_uid
from django.contrib.auth.tokens import default_token_generator
from django.contrib import messages


class UserCreateSerializer(BaseUserCreateSerializer):
    class Meta(BaseUserCreateSerializer.Meta):
        fields = [ 'email', 'password',
                   'first_name', 'last_name']

class UserSerializer(BaseUserSerializer):
    class Meta(BaseUserSerializer.Meta):
        fields = ['email', 'first_name', 'last_name']

User = get_user_model()

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    # Si ton USERNAME_FIELD = 'email', ça marchera tel quel.
    # Sinon, dé-commente ce __init__ pour accepter "email" au lieu de "username".
    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.fields['email'] = serializers.EmailField()
    #     self.fields.pop('username', None)

    @classmethod
    def get_token(cls, user):
        return super().get_token(user)

    def validate(self, attrs):
        # Si tu as gardé le __init__ ci-dessus :
        # attrs['username'] = attrs.pop('email', attrs.get('username'))
        data = super().validate(attrs)  # {'refresh': '...', 'access': '...'}
        # Sérialise l'user + insère les tokens via le context
        user_data = UserSerializer(
            self.user,
            context={'request': self.context.get('request'), 'tokens': data}
        ).data

        return {
            **user_data,
            'access_token': str(data.get('access')),
            'refresh_token': str(data.get('refresh')),
        }
    
class WebConfigOutputSerializer(ModelSerializer):
    logo = SerializerMethodField()
    appName = CharField(source="name")
    email = SerializerMethodField()
    chakra = SerializerMethodField()

    class Meta:
        model = WebConfig
        fields = ("appName","logo", "introduction", "email", "chakra")

    def get_email(self, obj):
        et = getattr(obj, "emailTemplate", None)
        if not et:
            return {}
        print(getattr(et, "footer", ""))
        return {
            "title": et.title or "",
            "footer": getattr(et, "footer", "") or "",
            # on privilégie email_content si présent, sinon content
            "content": (getattr(et, "content", "") or "")
        }

    def get_chakra(self, obj):
        ui = getattr(obj, "ui_template", None)
        # renvoie le JSON tel quel, ou un dict vide
        return getattr(ui, "chakra", {}) or {}

    def get_logo(self, obj):
        #request = self.context.get("request")
        logo_item = obj.logo.first()
        url = obj.logo.select_related("image").first().image.image_file.url if logo_item and logo_item.image else None
        return url


class CatProdSerializer(ModelSerializer):
    images = SerializerMethodField()

    def get_images(self, obj):
        request = self.context.get("request")
        # sécurité/robustesse : si pas d’utilisateur ou pas de config -> aucune image
        user = getattr(request, "user", None) if request else None
        if not user or not getattr(user, "is_authenticated", False) or not user.config_id:
            return []
        
        labels = list(user.config.tags_rel.values_list("tag__label", flat=True)
        )
        if not labels:
            return []
        
        qs = obj.image_items.select_related("image")\
            .filter(image__taggings__tag__label__in=labels)\
            .order_by("display_order", "id").distinct()
 
        urls = []
        for item in qs:
            img_field = getattr(getattr(item, "image", None), "image_file", None)
            if not img_field:
                continue
            url = img_field.url
            if request is not None:
                url = request.build_absolute_uri(url)
            urls.append(url)
        return urls
    

class CategorySerializer(CatProdSerializer):
    image = SerializerMethodField()
    class Meta:
        model = Category
        fields = ['name', 'slug', 'description','image']

    def get_image(self, obj):
        images = super().get_images(obj)
        return images[0] if images else None


class ProductSerializer(CatProdSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'description', 
            "images",]

    

class NewsletterSerializer(ModelSerializer):
    # On expose 'pdf' comme URL (string) pour matcher ton interface TS
    pdf = SerializerMethodField()

    class Meta:
        model = Newsletter
        fields = ("id", "title", "pdf")

    def get_pdf(self, obj):
        request = self.context.get("request")
        if not obj.pdf:
            return ""
        # URL absolue pour le front
        return request.build_absolute_uri(obj.pdf.url) if request else obj.pdf.url
    
class OrderEmailSerializer(Serializer):
    title = CharField()
    content = CharField()