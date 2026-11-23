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

from openstack.resource_optimization.v1 import data_model
from openstack.tests.functional.resource_optimization.v1 import base


class TestDataModel(base.BaseResourceOptimizationTest):
    min_microversion = '1.3'

    def test_data_model(self):
        proxy = self.operator_cloud.resource_optimization

        model = proxy.get_data_model()
        self.assertIsInstance(model, data_model.DataModel)
        self.assertIsInstance(model.context, list)
        for entry in model.context:
            self.assertIsInstance(entry, dict)
            self.assertIn('node_uuid', entry)

        audit = self.create_audit()
        scoped = proxy.get_data_model(audit=audit)
        self.assertIsInstance(scoped, data_model.DataModel)
        self.assertIsInstance(scoped.context, list)
