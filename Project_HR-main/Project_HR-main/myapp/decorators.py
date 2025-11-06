from django.shortcuts import redirect
from django.http import HttpResponseForbidden

def role_required(role_name=None):
    """อนุญาตให้ทุกคนที่ล็อกอินเข้าถึงได้"""
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")
            # ✅ อนุญาตทุกคนที่ล็อกอินแล้วเข้าถึงได้
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
