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
from openstack.resource_optimization.v1 import scoring_engine
from openstack.tests.functional.resource_optimization.v1 import base


class TestScoringEngine(base.BaseResourceOptimizationTest):
    def test_scoring_engine(self):
        proxy = self.operator_cloud.resource_optimization
        engines = list(proxy.scoring_engines())
        self.assertGreater(
            len(engines), 0, 'no scoring engines registered by Watcher'
        )
        expected = engines[0]

        detailed = list(proxy.scoring_engines(details=True))
        self.assertIn(expected.id, [e.id for e in detailed])
        for engine in detailed:
            self.assertIsNotNone(engine.id)
            self.assertIsNotNone(engine.name)
            self.assertIsNotNone(engine.description)
            self.assertIsNotNone(engine.metainfo)

        found = proxy.get_scoring_engine(expected.id)
        self.assertIsInstance(found, scoring_engine.ScoringEngine)
        self.assertEqual(expected.id, found.id)
        self.assertEqual(expected.name, found.name)

        self.assertRaises(
            exceptions.NotFoundException,
            proxy.get_scoring_engine,
            self.getUniqueString('missing-scoring-engine-'),
        )
