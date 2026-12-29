from django.test import TestCase

from firewall.tools import generate_firewall_script


class VpnDnsRuleTests(TestCase):
    def test_vpn_dns_is_accepted_before_the_route_policy_only_on_the_primary_server(self):
        lines = generate_firewall_script().splitlines()
        policy = lines.index('iptables -t filter -A FORWARD -i wg+ -j WGWADM_ROUTE_POLICY')
        for protocol in ('udp', 'tcp'):
            rule = f'iptables -t filter -A FORWARD -i wg+ -d $DNS_IP -p {protocol} --dport 53 -j ACCEPT'
            self.assertIn(rule, lines)
            self.assertLess(lines.index(rule), policy)

        # Cluster nodes answer DNS themselves and have no DNS container to reach
        self.assertNotIn('--dport 53', generate_firewall_script(cluster_node=True))
