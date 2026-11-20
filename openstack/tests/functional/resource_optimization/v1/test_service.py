# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

from openstack import exceptions
from openstack.resource_optimization.v1 import service
from openstack.tests.functional.resource_optimization.v1 import base


class TestService(base.BaseResourceOptimizationTest):
    def test_service(self):
        proxy = self.operator_cloud.resource_optimization
        services = list(proxy.services())
        self.assertGreater(len(services), 0, 'no Watcher services registered')
        expected = services[0]

        detailed = list(proxy.services(details=True))
        self.assertIn(expected.id, [s.id for s in detailed])
        for found in detailed:
            self.assertIsNotNone(found.id)
            self.assertIsNotNone(found.name)
            self.assertIsNotNone(found.host)
            self.assertIsNotNone(found.status)
            self.assertIsNotNone(found.last_seen_up)

        found = proxy.get_service(expected.id)
        self.assertIsInstance(found, service.Service)
        self.assertEqual(expected.id, found.id)
        self.assertEqual(expected.name, found.name)

        found = proxy.get_service(expected.name)
        self.assertEqual(expected.id, found.id)

        self.assertRaises(
            exceptions.NotFoundException,
            proxy.get_service,
            self.getUniqueString('missing-service-'),
        )
