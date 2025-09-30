from rest_framework.permissions import BasePermission
from .models import *

# ============================
# 🔹 Admin Permission
# ============================
class IsAdminPermission(BasePermission):
    message = "Siz admin emassiz :)"

    def has_permission(self, request, view):
        return getattr(request.user, "is_admin", False)


# ============================
# 🔹 Teacher Permission
# ============================
# app/add_permission.py


class TeacherPermission(BasePermission):
    message = "Siz teacher emassiz"

    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return False

        # user modelida is_teacher maydoni bo‘lishi kerak
        if getattr(user, "is_teacher", False):
            if user.is_active:
                return True
            self.message = "Avval parolni o‘zgartiring!"
            return False
        return False


# ============================
# 🔹 Student Permission
# ============================
class IsStudentPermission(BasePermission):
    message = "Siz student emassiz :)"

    def has_permission(self, request, view):
        if getattr(request.user, "is_student", False):
            if request.user.is_active:
                return True
            else:
                self.message = "Avval passwordni o‘zgartiring!"
                return False
        return False
