from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from accounts.models import User
from core.media import absolute_media_url


class UserSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "full_name", "email", "phone", "avatar_url",
            "role", "is_verified", "is_active", "created_at",
        ]
        read_only_fields = fields

    def get_avatar_url(self, obj):
        return absolute_media_url(obj.avatar_url)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    # Un professionnel peut s'inscrire directement en tant que tel ; le rôle
    # admin ne peut jamais être obtenu via l'inscription publique.
    role = serializers.ChoiceField(
        choices=[User.Role.CUSTOMER, User.Role.PROFESSIONAL],
        default=User.Role.CUSTOMER,
        required=False,
    )

    class Meta:
        model = User
        fields = ["full_name", "email", "phone", "password", "role"]

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Un compte existe déjà avec cet email.")
        return value

    def validate_phone(self, value):
        if value and User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("Un compte existe déjà avec ce numéro.")
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class LoginSerializer(serializers.Serializer):
    """
    Connexion par email OU téléphone + mot de passe (le champ `identifier`
    accepte les deux, on détermine lequel c'est en cherchant l'un puis
    l'autre).
    """

    identifier = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        identifier = attrs["identifier"].strip()
        user = (
            User.objects.filter(email=identifier.lower()).first()
            or User.objects.filter(phone=identifier).first()
        )
        if user is None or not user.check_password(attrs["password"]):
            raise serializers.ValidationError("Identifiants invalides.")
        if not user.is_active:
            raise serializers.ValidationError("Ce compte est désactivé.")
        attrs["user"] = user
        return attrs
