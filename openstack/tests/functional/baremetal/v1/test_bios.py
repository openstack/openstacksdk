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
from openstack.tests.functional.baremetal.v1 import base


class TestBareMetalBios(base.BaseBaremetalTest):
    min_microversion = '1.40'

    def test_bios(self):
        # A newly enrolled fake-hardware node has not cached any BIOS
        # settings yet.
        node = self.create_node()

        settings = list(self.operator_cloud.baremetal.bios_settings(node))
        self.assertEqual([], settings)

        self.assertRaises(
            exceptions.NotFoundException,
            self.operator_cloud.baremetal.get_bios_setting,
            node,
            'NonExistentSetting',
        )
