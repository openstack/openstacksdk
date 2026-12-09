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
from openstack.resource_optimization.v1 import strategy
from openstack.tests.functional.resource_optimization.v1 import base


class TestStrategy(base.BaseResourceOptimizationTest):
    def test_strategy(self):
        proxy = self.operator_cloud.resource_optimization
        strategies = list(proxy.strategies())
        self.assertGreater(
            len(strategies),
            0,
            'no strategies found: is the decision engine running?',
        )
        expected = strategies[0]

        detailed = list(proxy.strategies(details=True))
        self.assertIn(expected.id, [s.id for s in detailed])
        for found in detailed:
            self.assertIsNotNone(found.id)
            self.assertIsNotNone(found.name)
            self.assertIsNotNone(found.goal_uuid)
            self.assertIsNotNone(found.goal_name)

        filtered = list(proxy.strategies(goal=expected.goal_uuid))
        self.assertIn(expected.id, [s.id for s in filtered])
        for found in filtered:
            self.assertEqual(expected.goal_uuid, found.goal_uuid)

        found = proxy.get_strategy(expected.id)
        self.assertIsInstance(found, strategy.Strategy)
        self.assertEqual(expected.id, found.id)
        self.assertEqual(expected.name, found.name)

        found = proxy.get_strategy(expected.name)
        self.assertEqual(expected.id, found.id)

        states = list(proxy.strategy_states(expected.name))
        for state in states:
            self.assertIsInstance(state, strategy.StrategyState)
        self.assertEqual(
            [expected.name], [s.state for s in states if s.type == 'Name']
        )

        missing = self.getUniqueString('missing-strategy-')
        self.assertRaises(
            exceptions.NotFoundException, proxy.get_strategy, missing
        )
        with self.assertRaises(exceptions.NotFoundException):
            list(proxy.strategy_states(missing))
