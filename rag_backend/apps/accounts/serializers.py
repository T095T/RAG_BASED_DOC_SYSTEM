from .models import *
from rest_framework import serializers
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model =CustomUser
        fields = [
            'email',
            'password',
            'first_name',
            'last_name',
            'city',
            'state',
            'country',
            'postal_code',
            'phone_number',
            'avatar',
        ]

    def validate_email(self,value):
        if CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value

    def create(self,validated_data):
        return CustomUser.objects.create_user(**validated_data)
    
    def validate_phone_number(self,value):
        value_str = str(value)
        if len(value_str) < 10:
            raise serializers.ValidationError("Phone number must be at least 10 digits")
        if not value_str.isdigit():
            raise serializers.ValidationError("Phone number must be digits only")
        if CustomUser.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("Phone number already exists")
        return value

    
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=CustomUser
        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'is_verified',
            'created_at'
        ]
    
class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'city',
            'state',
            'country',
            'postal_code',
            'phone_number',
            'avatar'
        ]


class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self,data):
        user = authenticate(email=data['email'],password=data['password'])
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        refresh = RefreshToken.for_user(user)

        return{
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': user
        }