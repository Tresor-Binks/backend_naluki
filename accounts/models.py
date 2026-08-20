from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """
    Manager minimal : on n'utilise PAS django.contrib.auth.models.User ni
    PermissionsMixin (pas de tables groups/permissions requises côté Naluki).
    """

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("L'email est obligatoire.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("role", User.Role.CUSTOMER)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Permet `python manage.py createsuperuser` pour créer rapidement un
        compte admin de test. "Superuser" ici == role admin (pas de notion
        Django is_superuser/is_staff en base).
        """
        extra_fields.setdefault("role", User.Role.ADMIN)
        extra_fields.setdefault("is_verified", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("full_name", extra_fields.get("full_name", "Admin"))
        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser):
    """
    Mappe la table `users` existante. On n'hérite PAS de PermissionsMixin
    (pas de champs is_superuser / groups / user_permissions en base) : les
    autorisations par rôle sont gérées via des classes de permission DRF
    (voir accounts/permissions.py), pas via le framework auth de Django.
    """

    class Role(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        PROFESSIONAL = "professional", "Professional"
        ADMIN = "admin", "Admin"

    id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=150)
    email = models.CharField(max_length=190, unique=True)
    phone = models.CharField(max_length=30, unique=True, null=True, blank=True)
    # La table stocke le hash dans `password_hash` ; on remappe le champ
    # standard `password` d'AbstractBaseUser dessus pour réutiliser
    # make_password()/check_password() sans rien changer côté DB.
    password = models.CharField(max_length=255, db_column="password_hash")
    avatar_url = models.CharField(max_length=255, null=True, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # La table `users` n'a pas de colonne last_login : on désactive ce
    # tracking hérité d'AbstractBaseUser plutôt que d'altérer le schéma.
    last_login = None

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    objects = UserManager()

    class Meta:
        db_table = "users"

    def __str__(self):
        return f"{self.full_name} <{self.email}>"

    # -- Compat minimale avec l'admin Django / permissions DRF -------------
    @property
    def is_staff(self):
        return self.role == self.Role.ADMIN

    @property
    def is_superuser(self):
        return self.role == self.Role.ADMIN

    def has_perm(self, perm, obj=None):
        return self.role == self.Role.ADMIN

    def has_module_perms(self, app_label):
        return self.role == self.Role.ADMIN

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        return self.full_name.split(" ")[0] if self.full_name else self.email
