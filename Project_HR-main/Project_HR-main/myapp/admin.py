from django.contrib import admin, messages
from django.db.models import Count
from django.utils.html import format_html, format_html_join
from django.urls import NoReverseMatch, path, reverse
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponseNotAllowed
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django import forms
from django.utils.translation import gettext_lazy as _
from django.middleware.csrf import get_token

# ✅ ต้อง import models ให้ครบ
from myapp.models import employee, candidate, new, repair, job

# ============================================================
# (โค้ดส่วน EmployeeAdmin, CandidateAdmin, RepairAdmin, JobAdmin, NewsAdmin)
# ============================================================

# ============================================================
#  USER ROLE MANAGEMENT (สิทธิ์ผู้ใช้)
# ============================================================

# ✅ ยกเลิก register เดิมของ User ก่อน register ใหม่
admin.site.unregister(User)

# 1️⃣ กำหนดตัวเลือก Role
ROLE_CHOICES = (
    ('admin', 'ผู้ดูแลระบบ'),
    ('employee', 'พนักงาน'),
    ('intern', 'นิสิตฝึกงาน'),
)

# 2️⃣ ฟอร์มที่ใช้ในหน้า admin สำหรับแก้ role
class UserRoleForm(forms.ModelForm):
    role = forms.ChoiceField(choices=ROLE_CHOICES, required=False, label="สิทธิ์ผู้ใช้")

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'role']


# 3️⃣ คลาสจัดการในหน้า Admin
@admin.register(User)
class UserRoleAdmin(BaseUserAdmin):
    form = UserRoleForm
    list_display = ("username", "email", "display_role", "is_active", "role_dropdown")
    list_filter = ()
    ordering = ("username",)

    # ✅ แสดง badge role
    def display_role(self, obj):
        if obj.is_superuser:
            return format_html('<span class="badge bg-danger">ผู้ดูแลระบบ</span>')
        elif obj.is_staff:
            return format_html('<span class="badge bg-info">พนักงาน</span>')
        else:
            return format_html('<span class="badge bg-success">นิสิตฝึกงาน</span>')
    display_role.short_description = "สิทธิ์ผู้ใช้"

    # ✅ Dropdown เปลี่ยนสิทธิ์ได้ทันที
    def role_dropdown(self, obj):
        token = get_token(self.request)
        roles = [
            ("admin", "ผู้ดูแลระบบ"),
            ("employee", "พนักงาน"),
            ("intern", "นิสิตฝึกงาน"),
        ]
        current_role = (
            "admin" if obj.is_superuser else
            "employee" if obj.is_staff else
            "intern"
        )
        options_html = "".join([
            f'<option value="{r[0]}" {"selected" if r[0]==current_role else ""}>{r[1]}</option>'
            for r in roles
        ])
        action_url = reverse("admin:auth_user_change_role", args=[obj.pk])
        return format_html(
            f"""
            <form method="post" action="{action_url}" style="display:inline;">
                <input type="hidden" name="csrfmiddlewaretoken" value="{token}">
                <select name="role" onchange="this.form.submit()" class="form-select"
                        style="padding:2px 6px;border-radius:6px;">
                    {options_html}
                </select>
            </form>
            """
        )
    role_dropdown.short_description = "เปลี่ยนสิทธิ์"

    # ✅ ให้ self.request ใช้ใน role_dropdown ได้
    def get_queryset(self, request):
        self.request = request
        return super().get_queryset(request)

    # ✅ URL สำหรับเปลี่ยนสิทธิ์
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("<int:user_id>/change-role/", self.admin_site.admin_view(self.change_user_role),
                 name="auth_user_change_role"),
        ]
        return custom_urls + urls

    # ✅ ฟังก์ชันเปลี่ยนสิทธิ์
    def change_user_role(self, request, user_id):
        if request.method == "POST":
            role = request.POST.get("role")
            user = User.objects.get(pk=user_id)

            if role == "admin":
                user.is_superuser = True
                user.is_staff = True
            elif role == "employee":
                user.is_superuser = False
                user.is_staff = True
            else:
                user.is_superuser = False
                user.is_staff = False

            user.save()
            messages.success(request, f"เปลี่ยนสิทธิ์ของ {user.username} เป็น {role} แล้ว")

        return redirect("admin:auth_user_changelist")

    # ✅ เพิ่ม Bootstrap ให้ dropdown สวยขึ้น
    class Media:
        css = {
            "all": [
                "https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css"
            ]
        }
