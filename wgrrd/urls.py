from django.urls import path

from wgrrd.views import view_traffic_history, view_rrd_graph

urlpatterns = [
    path('history/<uuid:uuid>/', view_traffic_history, name='peer_history'),
    path('history/instance/<uuid:instance_uuid>/', view_traffic_history, name='instance_history'),
    path('graph/', view_rrd_graph, name='rrd_graph'),
]
