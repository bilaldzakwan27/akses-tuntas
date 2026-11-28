from django.conf import settings
from .models import Facility, StaffProfile
from .roadmap import PLANNED_FEATURE_CATALOG, PLANNED_FEATURES


def app_context(request):
    profile = None
    if request.user.is_authenticated:
        profile = StaffProfile.objects.select_related("facility").filter(user=request.user).first()
    facility = profile.facility if profile else Facility.objects.order_by("pk").first()
    return {
        "facility": facility,
        "is_demo": settings.AKSES_DEMO,
        "staff_profile": profile,
        "planned_features": PLANNED_FEATURES,
        "planned_feature_catalog": PLANNED_FEATURE_CATALOG,
    }
