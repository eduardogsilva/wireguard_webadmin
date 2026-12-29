import os
import subprocess
import tempfile
import time

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from user_manager.models import UserAcl
from wgrrd.functions import TrafficHistoryError, peer_rrd_path, traffic_history
from wgwadmlibrary.tools import user_has_access_to_instance, user_has_access_to_peer
from wireguard.models import Peer, WireGuardInstance

HISTORY_PERIODS = {
    '1h': 1 * 3600, '3h': 3 * 3600, '6h': 6 * 3600,
    '1d': 1 * 86400, '7d': 7 * 86400, '30d': 30 * 86400,
    '90d': 90 * 86400, '180d': 180 * 86400, '365d': 365 * 86400,
}


def _get_peer(user_acl, uuid):
    peer = get_object_or_404(Peer, uuid=uuid)
    if not user_has_access_to_peer(user_acl, peer):
        raise PermissionDenied
    return peer


def _get_instance(user_acl, uuid):
    wireguard_instance = get_object_or_404(WireGuardInstance, uuid=uuid)
    if not user_has_access_to_instance(user_acl, wireguard_instance):
        raise PermissionDenied
    return wireguard_instance


def _instance_rrd_path(wireguard_instance):
    return f'/rrd_data/wginstances/wg{wireguard_instance.instance_id}.rrd'


def traffic_history_response(rrd_path, period):
    """The caller must check the access to the peer or instance first."""
    seconds = HISTORY_PERIODS.get(period)
    if not seconds:
        return JsonResponse({'error': _('Invalid period')}, status=400)
    if not os.path.isfile(rrd_path):
        return JsonResponse({'samples': [], 'has_status': False})
    end = int(time.time())
    try:
        return JsonResponse(traffic_history(rrd_path, end - seconds, end))
    except (TrafficHistoryError, ValueError, KeyError):
        return JsonResponse({'error': _('Traffic history unavailable')}, status=503)


@login_required
@require_GET
@never_cache
def view_traffic_history(request, uuid=None, instance_uuid=None):
    user_acl = get_object_or_404(UserAcl, user=request.user)
    if instance_uuid:
        rrd_path = _instance_rrd_path(_get_instance(user_acl, instance_uuid))
    else:
        rrd_path = peer_rrd_path(_get_peer(user_acl, uuid))
    return traffic_history_response(rrd_path, request.GET.get('period', '6h'))


@login_required
def view_rrd_graph(request):
    user_acl = get_object_or_404(UserAcl, user=request.user)
    if request.GET.get('peer'):
        peer = _get_peer(user_acl, request.GET.get('peer'))
        rrd_file_path = peer_rrd_path(peer)
        graph_title = f'Peer {peer}'
    elif request.GET.get('instance'):
        wireguard_instance = _get_instance(user_acl, request.GET.get('instance'))
        rrd_file_path = _instance_rrd_path(wireguard_instance)
        graph_title = f'Instance wg{wireguard_instance.instance_id}'
    else:
        raise Http404

    if not os.path.exists(rrd_file_path):
        raise Http404

    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
        graph_file = tmp_file.name

    period = request.GET.get('period', '6h')
    if not (period[:-1].isdigit() and period[-1] in ['h', 'd']):
        period = '6h'

    dark_mode = request.GET.get('dark') == '1'

    if dark_mode:
        background = '182233'
        canvas = '111b2b'
        grid = '25344a'
        major_grid = '384a64'
        text = 'c9d7eb'
        tx_color = '65baff'
        rx_color = 'ff809a'
    else:
        background = 'ffffff'
        canvas = 'f5f8fc'
        grid = 'e3eaf3'
        major_grid = 'cbd7e6'
        text = '415570'
        tx_color = '1768cb'
        rx_color = 'd33562'

    command = [
        "rrdtool", "graph", graph_file,
        "--start", f"-{period}",
        "--title", graph_title,
        "--vertical-label", "Bytes/s",
        "--color", f"BACK#{background}",
        "--color", f"CANVAS#{canvas}",
        "--color", f"SHADEA#{background}",
        "--color", f"SHADEB#{background}",
        "--color", f"GRID#{grid}",
        "--color", f"MGRID#{major_grid}",
        "--color", f"FONT#{text}",
        "--color", f"FRAME#{major_grid}",
        "--color", f"AXIS#{text}",
        "--color", f"ARROW#{text}",
        f"DEF:txdata={rrd_file_path}:tx:AVERAGE",
        f"DEF:rxdata={rrd_file_path}:rx:AVERAGE",
        "CDEF:tx_mb=txdata,1048576,/",
        "CDEF:rx_mb=rxdata,1048576,/",
        "VDEF:tx_total=tx_mb,TOTAL",
        "VDEF:rx_total=rx_mb,TOTAL",
        f"LINE2:txdata#{tx_color}:Transmitted ",
        "GPRINT:tx_total:%6.2lf MB",
        "COMMENT:\\n",
        f"LINE2:rxdata#{rx_color}:Received ",
        "GPRINT:rx_total:%6.2lf MB",
        "COMMENT:\\n"
    ]

    try:
        subprocess.run(command, check=True, stdout=subprocess.PIPE)
        with open(graph_file, 'rb') as f:
            image_data = f.read()
    finally:
        os.remove(graph_file)
    return HttpResponse(image_data, content_type="image/png")




