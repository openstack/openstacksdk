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
from openstack.resource_optimization.v1 import action_plan
from openstack.tests.functional.resource_optimization.v1 import base


class TestActionPlan(base.BaseResourceOptimizationTest):
    min_microversion = '1.5'

    def setUp(self):
        super().setUp()
        self.audit, self.action_plan = self.create_action_plan()

    def test_action_plan(self):
        conn = self.operator_cloud.resource_optimization
        plan = self.action_plan

        self.assertIsInstance(plan, action_plan.ActionPlan)
        self.assertEqual(self.audit.id, plan.audit_uuid)
        self.assertEqual('dummy', plan.strategy_name)
        self.assertIsNotNone(plan.strategy_uuid)
        self.assertEqual('RECOMMENDED', plan.state)

        found = conn.get_action_plan(plan.id)
        self.assertEqual(plan.id, found.id)
        self.assertEqual(self.audit.id, found.audit_uuid)

        action_plans = list(conn.action_plans())
        self.assertIn(plan.id, [item.id for item in action_plans])

        detailed = list(conn.action_plans(details=True))
        self.assertIn(plan.id, [item.id for item in detailed])

        by_audit = list(conn.action_plans(audit_uuid=self.audit.id))
        self.assertIn(plan.id, [item.id for item in by_audit])

        by_strategy = list(conn.action_plans(strategy=plan.strategy_name))
        self.assertIn(plan.id, [item.id for item in by_strategy])

        cancelled = conn.cancel_action_plan(plan.id)
        self.assertEqual('CANCELLED', cancelled.state)
        self.assertEqual('CANCELLED', conn.get_action_plan(plan.id).state)

        conn.delete_action_plan(plan.id)
        self.assertRaises(
            exceptions.NotFoundException, conn.get_action_plan, plan.id
        )
