from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from cluster.models import ClusterSettings, Worker, WorkerStatus
from user_manager.models import UserAcl

WARNING_TITLE = 'Outdated cluster nodes'
SERVER_WARNING_TITLE = 'WireGuard WebAdmin may be outdated'


@override_settings(CLUSTER_WORKER_CURRENT_VERSION=17)
class WorkerVersionsWarningTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='cluster-admin')
        self.user_acl = UserAcl.objects.create(user=user, user_level=50)
        self.client.force_login(user)
        ClusterSettings.objects.update_or_create(name='cluster_settings', defaults={'enabled': True})
        self.outdated_worker = self.create_worker('node-old', 16)
        self.current_worker = self.create_worker('node-current', 17)

    def create_worker(self, name, worker_version):
        worker = Worker.objects.create(name=name)
        WorkerStatus.objects.create(worker=worker, worker_version=worker_version)
        return worker

    def assert_no_warning(self, url='/user/list/'):
        response = self.client.get(url)
        self.assertNotContains(response, WARNING_TITLE)
        self.assertNotContains(response, SERVER_WARNING_TITLE)

    def test_every_page_lists_only_the_outdated_workers(self):
        for url in ('/user/list/', '/server/list/', '/app_gateway/'):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, WARNING_TITLE)
                self.assertContains(response, f'/cluster/worker/view/?uuid={self.outdated_worker.uuid}')
                self.assertNotContains(response, f'/cluster/worker/view/?uuid={self.current_worker.uuid}')

    def test_newer_worker_recommends_upgrading_the_server(self):
        WorkerStatus.objects.filter(worker=self.outdated_worker).update(worker_version=18)
        response = self.client.get('/user/list/')
        self.assertContains(response, SERVER_WARNING_TITLE)
        self.assertContains(response, f'/cluster/worker/view/?uuid={self.outdated_worker.uuid}')
        self.assertNotContains(response, f'/cluster/worker/view/?uuid={self.current_worker.uuid}')
        self.assertNotContains(response, WARNING_TITLE)

    def test_older_and_newer_workers_show_both_warnings(self):
        self.create_worker('node-newer', 18)
        response = self.client.get('/user/list/')
        self.assertContains(response, WARNING_TITLE)
        self.assertContains(response, SERVER_WARNING_TITLE)

    def test_cluster_pages_do_not_call_a_newer_worker_outdated(self):
        WorkerStatus.objects.filter(worker=self.outdated_worker).update(worker_version=18)
        for url in ('/cluster/', f'/cluster/worker/view/?uuid={self.outdated_worker.uuid}'):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, 'The worker is outdated')

    def test_warning_ends_when_the_worker_is_updated(self):
        WorkerStatus.objects.filter(worker=self.outdated_worker).update(worker_version=17)
        self.assert_no_warning()

    def test_disabled_and_never_connected_workers_are_ignored(self):
        Worker.objects.filter(pk=self.outdated_worker.pk).update(enabled=False)
        Worker.objects.create(name='node-new')
        self.assert_no_warning()
        WorkerStatus.objects.filter(worker=self.outdated_worker).update(worker_version=18)
        self.assert_no_warning()

    def test_no_warning_with_the_cluster_disabled(self):
        ClusterSettings.objects.filter(name='cluster_settings').update(enabled=False)
        self.assert_no_warning()

    def test_only_users_who_manage_the_cluster_see_the_warning(self):
        self.user_acl.user_level = 40
        self.user_acl.save()
        self.assert_no_warning('/server/list/')
        self.client.logout()
        self.assert_no_warning('/accounts/login/')
