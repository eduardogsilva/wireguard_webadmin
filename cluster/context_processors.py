from django.conf import settings

from user_manager.models import UserAcl
from .models import ClusterSettings, Worker


def outdated_workers_warning(request):
    """Enabled workers older than this version, shown on every page to the users who can manage the cluster."""
    if not request.user.is_authenticated or not ClusterSettings.cluster_enabled():
        return {}
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return {}
    outdated_workers = Worker.objects.filter(
        enabled=True, workerstatus__worker_version__lt=settings.CLUSTER_WORKER_CURRENT_VERSION
    ).order_by('name')
    return {'outdated_workers': list(outdated_workers)}
