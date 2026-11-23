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

from openstack.tests.functional.resource_optimization.v1 import base


class TestWebhook(base.BaseResourceOptimizationTest):
    min_microversion = '1.4'

    def test_trigger_audit(self):
        proxy = self.operator_cloud.resource_optimization
        audit = self.create_audit(audit_type='EVENT')
        self.assertEqual('PENDING', audit.state)

        result = proxy.trigger_audit(audit)

        self.assertIsNone(result)
        # Triggering the audit makes the decision engine schedule an action
        # plan asynchronously. Wait for it so cleanup does not race the
        # decision engine and leaves no resources behind.
        action_plan = self._wait_for_action_plan(audit)
        self.addCleanup(self._delete_action_plan, action_plan)
