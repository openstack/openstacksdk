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
from openstack.resource_optimization.v1 import goal
from openstack.tests.functional.resource_optimization.v1 import base


class TestGoal(base.BaseResourceOptimizationTest):
    def test_goal(self):
        # Watcher's default policy requires admin for all Goal reads.
        proxy = self.operator_cloud.resource_optimization
        goals = list(proxy.goals())
        self.assertGreater(
            len(goals), 0, 'no goals found: is the decision engine running?'
        )
        expected = goals[0]

        detailed = list(proxy.goals(details=True))
        self.assertIn(expected.id, [g.id for g in detailed])
        for found in detailed:
            self.assertIsNotNone(found.id)
            self.assertIsNotNone(found.name)
            self.assertIsNotNone(found.display_name)

        found = proxy.get_goal(expected.id)
        self.assertIsInstance(found, goal.Goal)
        self.assertEqual(expected.id, found.id)
        self.assertEqual(expected.name, found.name)

        found = proxy.get_goal(expected.name)
        self.assertEqual(expected.id, found.id)

        self.assertRaises(
            exceptions.NotFoundException,
            proxy.get_goal,
            self.getUniqueString('missing-goal-'),
        )
