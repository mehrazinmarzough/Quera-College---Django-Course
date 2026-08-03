from rest_framework import serializers
import re

from .models import UserProfile


class ProfileSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(max_length=30, required=True)
    email = serializers.EmailField()
    age = serializers.IntegerField(allow_null=True, required=False, min_value=12, max_value=120)
    bio = serializers.CharField(max_length=200, allow_blank=True, required=False)
    is_active = serializers.BooleanField(read_only=True)

    def validate_username(self, value):
        value = (value or "").strip()
        if len(value) < 3 or not re.fullmatch(r"[A-Za-z0-9_]+", value):
            raise serializers.ValidationError(
                "نام کاربری باید حداقل ۳ کاراکتر باشد و فقط شامل حروف انگلیسی، عدد و زیرخط (_) باشد.")

        qs = UserProfile.objects.filter(username=value)
        if getattr(self, "instance", None) is not None:  # making sure that we are updating and not creating
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("این نام کاربری قبلاً استفاده شده است.")

        return value

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError({"non_field_errors": ["حداقل یک فیلد باید ارسال شود."]})

        instance = getattr(self, "instance", None) # none means create, instance means update

        final_age = attrs.get("age")
        final_bio = attrs.get("bio")

        if instance is not None:
            if final_age is None:
                final_age = instance.age
            if final_bio is None:
                final_bio = instance.bio

        if final_age is not None and final_age < 18:
            bio_text = (final_bio or "").strip()
            if len(bio_text) < 10:
                raise serializers.ValidationError(
                    {"bio": ["برای کاربران زیر ۱۸ سال، بیوگرافی حداقل ۱۰ کاراکتر الزامی است."]})

        return attrs

    def create(self, validated_data):
        return UserProfile.objects.create(**validated_data)

    def update(self, instance, validated_data):
        if "username" in validated_data:
            instance.username = validated_data["username"]
        if "email" in validated_data:
            instance.email = validated_data["email"]
        if "age" in validated_data:
            instance.age = validated_data["age"]
        if "bio" in validated_data:
            instance.bio = validated_data["bio"]

        instance.save()
        return instance

