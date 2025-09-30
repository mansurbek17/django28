from rest_framework import serializers
from ..models import User, Student,  Parents



# ---------------------------
# User Serializer (Student uchun yangi user yaratish)
# ---------------------------
class AddUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields ="__all__"
        extra_kwargs = {
            "password": {"write_only": True}
        }
        ref_name = "StudentAddUserSerializer"

    def create(self, validated_data):
        # foydalanuvchi yaratish
        user = User.objects.create_user(**validated_data)
        return user


# ---------------------------
# Student Serializer
# ---------------------------
class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = "__all__"
        read_only_fields = ["user"]

    def create(self, validated_data):
        request = self.context.get("request")
        user = request.user

        # Student flaglarini yangilash
        user.is_active = True
        user.is_student = True
        user.save()

        course_data = validated_data.pop("course", [])
        student = Student.objects.create(user=user, **validated_data)
        student.course.set(course_data)
        return student


# ---------------------------
# Student + User qo‘shish uchun Nested Serializer
# ---------------------------
class StudentPostSerializer(serializers.Serializer):
    user = AddUserSerializer()
    student = StudentSerializer()

    def create(self, validated_data):
        user_data = validated_data.pop("user")
        student_data = validated_data.pop("student")

        # yangi user yaratish
        user = User.objects.create_user(**user_data)

        # student yaratish
        course_data = student_data.pop("course", [])
        student = Student.objects.create(user=user, **student_data)
        student.course.set(course_data)

        return student



class ParentsSerializer(serializers.Serializer):
    user = AddUserSerializer()
    student = StudentSerializer()

class ParentsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parents
        fields = "__all__"

# ---------------------------
# Change Password Serializer
# ---------------------------
class ChangePasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs.get("new_password") != attrs.get("confirm_password"):
            raise serializers.ValidationError("Parollar bir xil emas!")
        return attrs
