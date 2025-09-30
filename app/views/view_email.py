import random
from django.contrib.auth.hashers import make_password
from django.contrib.auth import get_user_model, authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from drf_yasg.utils import swagger_auto_schema

from app.models import EmailOTP
from app.serializers.serializer_email import (
    UserSerializer,
    SendMassageSerializer,
    ChackMassageSerializer,
    LoginSerializer,
)
from app.utils import send_email_code   # 📌 email yuborish uchun yordamchi funksiya

User = get_user_model()


# ==============================
# 🔹 ADMIN STUDENT RO‘YXATDAN O‘TKAZADI
# ==============================
class Register(APIView):
    @swagger_auto_schema(request_body=UserSerializer)
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"success": True, "detail": "Student qo‘shildi"},
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ==============================
# 🔹 OTP YUBORISH
# ==============================
class SendOTP(APIView):
    @swagger_auto_schema(request_body=SendMassageSerializer)
    def post(self, request):
        serializer = SendMassageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        # Email OTP obyektini olish yoki yaratish
        otp_obj, created = EmailOTP.objects.get_or_create(email=email)

        # OTP yaratamiz
        code = str(random.randint(100000, 999999))
        otp_obj.otp = code
        otp_obj.is_verified = False
        otp_obj.save()

        # Emailga yuborish
        send_email_code(email, code)

        return Response(
            {"success": True, "detail": "OTP yuborildi"},
            status=status.HTTP_200_OK,
        )


# ==============================
# 🔹 OTP TEKSHIRISH
# ==============================
class VerifyOTP(APIView):
    @swagger_auto_schema(request_body=ChackMassageSerializer)
    def post(self, request):
        serializer = ChackMassageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        otp_obj = serializer.validated_data["otp_obj"]

        # OTP to‘g‘ri bo‘lsa userni aktiv qilamiz
        try:
            user = User.objects.get(email=otp_obj.email)
            user.is_active = True   # 🔑 email tasdiqlangandan keyin active qilinadi
            user.save()
        except User.DoesNotExist:
            pass

        return Response(
            {"success": True, "detail": "Email tasdiqlandi va hisob aktiv bo‘ldi"},
            status=status.HTTP_200_OK,
        )


# ==============================
# 🔹 LOGIN (TOKEN olish)
# ==============================
class Login(APIView):
    @swagger_auto_schema(request_body=LoginSerializer)
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "success": True,
                "detail": "Login muvaffaqiyatli",
                "user_id": user.id,
                "email": user.email,
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            },
            status=status.HTTP_200_OK,
        )


# ==============================
# 🔹 PAROLNI O‘ZGARTIRISH
# ==============================
class ChangePassword(APIView):
    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {"error": "User topilmadi"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # yangi parolni hashlab saqlash
        user.password = make_password(password)
        user.is_active = True   # 🔑 Parolni o‘zgartirgandan keyin accountni aktiv qilamiz
        user.save()

        return Response(
            {"success": True, "detail": "Parol yangilandi va hisob aktiv bo‘ldi"},
            status=status.HTTP_200_OK,
        )
    


    
class SendOTPView(APIView):
    def post(self, request):
        email = request.data.get("email")
        if not email:
            return Response({"error": "Email kiritilmadi"}, status=status.HTTP_400_BAD_REQUEST)

        # Tasodifiy 4 xonali OTP yaratamiz
        otp = random.randint(1000, 9999)

        # Emailga yuboramiz
        send_mail(
            "Tasdiqlash kodi",
            f"Sizning OTP kodingiz: {otp}",
            settings.DEFAULT_FROM_EMAIL,
            [email],
        )

        # Session yoki DB da saqlash (oddiy variant uchun session)
        request.session["otp"] = otp
        request.session["email"] = email

        return Response({"success": "OTP yuborildi"}, status=status.HTTP_200_OK)
