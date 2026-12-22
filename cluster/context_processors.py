from django.conf import settings

from user_manager.models import UserAcl
from .models import ClusterSettings, Worker


def worker_versions_warning(request):
    """
    Enabled workers older or newer than the version of this server, shown on every page to the users who can manage
    the cluster. Newer workers mean that this server is the one to be updated.
    """
    if not request.user.is_authenticated or not ClusterSettings.cluster_enabled():
        return {}
    if not UserAcl.objects.filter(user=request.user).filter(user_level__gte=50).exists():
        return {}
    workers = Worker.objects.filter(enabled=True).order_by('name')
    return {
        'outdated_workers': list(workers.filter(workerstatus__worker_version__lt=settings.CLUSTER_WORKER_CURRENT_VERSION)),
        'newer_workers': list(workers.filter(workerstatus__worker_version__gt=settings.CLUSTER_WORKER_CURRENT_VERSION)),
    }
