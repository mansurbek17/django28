from rest_framework import serializers
from django.contrib.auth import authenticate
from ..models import User
from app.models import EmailOTP


# ==============================
# 🔹 OTP YUBORISH SERIALIZER
# ==============================
class SendMassageSerializer(serializers.Serializer):
    email = serializers.EmailField()


# ==============================
# 🔹 OTP TEKSHIRISH SERIALIZER
# ==============================
class ChackMassageSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)

    def validate(self, data):
        email = data.get("email")
        otp = data.get("otp")

        try:
            otp_obj = EmailOTP.objects.get(email=email)
        except EmailOTP.DoesNotExist:
            raise serializers.ValidationError({"email": "Bunday email topilmadi"})

        if otp_obj.otp != otp or not otp_obj.is_valid():
            raise serializers.ValidationError({"otp": "OTP noto‘g‘ri yoki muddati tugagan"})

        # ✅ tasdiqlash
        otp_obj.is_verified = True
        otp_obj.save()
        data["otp_obj"] = otp_obj
        return data


# ==============================
# 🔹 LOGIN SERIALIZER
# ==============================
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(max_length=20, write_only=True)

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({
                "success": False,
                "detail": "Bunday foydalanuvchi mavjud emas"
            })

        auth_user = authenticate(username=user.username, password=password)
        if auth_user is None:
            raise serializers.ValidationError({
                "success": False,
                "detail": "Email yoki parol noto‘g‘ri"
            })

        if not auth_user.is_active:
            raise serializers.ValidationError({
                "success": False,
                "detail": "Hisobingiz hali aktiv emas"
            })

        attrs["user"] = auth_user
        return attrs


# ==============================
# 🔹 USER SERIALIZER
# ==============================
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "password", "is_student", "is_teacher", "is_active"]
        extra_kwargs = {
            "password": {"write_only": True}
        }

    def create(self, validated_data):
        user = User(
            email=validated_data["email"],
            is_student=validated_data.get("is_student", False),
            is_teacher=validated_data.get("is_teacher", False),
            is_active=validated_data.get("is_active", False),  # default aktiv emas
        )
        user.set_password(validated_data["password"])  # ✅ parolni hashlash
        user.save()
        return user


# ==============================
# 🔹 EMAIL OTP SERIALIZER
# ==============================
class EmailOTPSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmailOTP
        fields = ["email", "otp", "is_verified"]
        read_only_fields = ["otp", "is_verified"]
    

















# from rest_framework import serializers
# from ..models import *
# from ..models import *
# from django.contrib.auth import authenticate
# from app.models import EmailOTP




# # class LoginSerializer(serializers.Serializer):
# #     email = serializers.EmailField()
# #     password = serializers.CharField(write_only=True)

# #     def validate(self, attrs):
# #         email = attrs.get('email')
# #         password = attrs.get('password')

# #         # Foydalanuvchini tekshirish
# #         try:
# #             user = User.objects.get(email=email)
# #             print(user)
# #         except User.DoesNotExist:
# #             raise serializers.ValidationError({
# #                 "success": False,
# #                 "detail": "User does not exist"
# #             })

# #         # Parolni tekshirish
# #         auth_user = authenticate(email=email, password=password)
# #         if auth_user is None:
# #             raise serializers.ValidationError({
# #                 "success": False,
# #                 "detail": "Email or password is invalid"
# #             })

# #         # Tekshiruvdan o'tgan userni attrs ichiga joylash
# #         attrs["user"] = auth_user
# #         return attrs


# # class SentEmailSerializer(serializers.Serializer):
# #     email = serializers.EmailField()


# # class VerifyOTPSerializer(serializers.Serializer):
# #     email = serializers.EmailField()
# #     otp = serializers.CharField(max_length=6)

# #     def validate(self, data):
# #         email = data.get("email")
# #         otp = data.get("otp")

# #         try:
# #             otp_obj = EmailOTP.objects.get(email=email)
# #         except EmailOTP.DoesNotExist:
# #             raise serializers.ValidationError({"email": "Bunday email topilmadi"})

# #         if otp_obj.otp != otp or not otp_obj.is_valid():
# #             raise serializers.ValidationError({"otp": "OTP noto'g'ri yoki muddati tugagan"})

# #         # Agar hammasi to‘g‘ri bo‘lsa, otp obyektni serializer ichida saqlaymiz
# #         data["otp_obj"] = otp_obj
# #         return data


# # class UserSerializer(serializers.ModelSerializer):
# #     class Meta:
# #         model = User
# #         fields = ["id", "phone", "email", "password",  "is_student", "is_teacher", "is_active"]




# # class EmailOTPSerializer(serializers.ModelSerializer):
# #     class Meta:
# #         model = EmailOTP
# #         fields = ["email", "otp", "is_verified"]
# #         read_only_fields = ["otp", "is_verified"]


# # ==============================
# # 🔹 LOGIN SERIALIZER
# # ==============================
# class LoginSerializer(serializers.Serializer):
#     email = serializers.EmailField()
#     password = serializers.CharField(write_only=True)

#     def validate(self, attrs):
#         email = attrs.get('email')
#         password = attrs.get('password')

#         # Foydalanuvchini email orqali topamiz
#         try:
#             user = User.objects.get(email=email)
#         except User.DoesNotExist:
#             raise serializers.ValidationError({
#                 "success": False,
#                 "detail": "Bunday foydalanuvchi mavjud emas"
#             })

#         # authenticate faqat username qabul qiladi
#         auth_user = authenticate(username=user.username, password=password)
#         if auth_user is None:
#             raise serializers.ValidationError({
#                 "success": False,
#                 "detail": "Email yoki parol noto‘g‘ri"
#             })

#         # faqat email tasdiqlangan bo‘lsa
#         if not auth_user.is_active:
#             raise serializers.ValidationError({
#                 "success": False,
#                 "detail": "Hisobingiz hali aktiv emas"
#             })

#         attrs["user"] = auth_user
#         return attrs


# # ==============================
# # 🔹 OTP JO‘NATISH SERIALIZER
# # ==============================
# class SentEmailSerializer(serializers.Serializer):
#     email = serializers.EmailField()


# # ==============================
# # 🔹 OTP TEKSHIRISH SERIALIZER
# # ==============================
# class VerifyOTPSerializer(serializers.Serializer):
#     email = serializers.EmailField()
#     otp = serializers.CharField(max_length=6)

#     def validate(self, data):
#         email = data.get("email")
#         otp = data.get("otp")

#         try:
#             otp_obj = EmailOTP.objects.get(email=email)
#         except EmailOTP.DoesNotExist:
#             raise serializers.ValidationError({"email": "Bunday email topilmadi"})

#         if otp_obj.otp != otp or not otp_obj.is_valid():
#             raise serializers.ValidationError({"otp": "OTP noto‘g‘ri yoki muddati tugagan"})

#         # ✅ tasdiqlangan deb belgilaymiz
#         otp_obj.is_verified = True
#         otp_obj.save()

#         data["otp_obj"] = otp_obj
#         return data


# # ==============================
# # 🔹 USER SERIALIZER
# # ==============================
# class UserSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = ["id", "email", "password", "is_student", "is_teacher", "is_active"]
#         extra_kwargs = {
#             "password": {"write_only": True}
#         }

#     def create(self, validated_data):
#         user = User(
#             email=validated_data["email"],
#             is_student=validated_data.get("is_student", False),
#             is_teacher=validated_data.get("is_teacher", False),
#             is_active=validated_data.get("is_active", False),  # 🔑 default: aktiv emas
#         )
#         user.set_password(validated_data["password"])  # ✅ parolni hashlash
#         user.save()
#         return user


# # ==============================
# # 🔹 EMAIL OTP SERIALIZER
# # ==============================
# class EmailOTPSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = EmailOTP
#         fields = ["email", "otp", "is_verified"]
#         read_only_fields = ["otp", "is_verified"]
