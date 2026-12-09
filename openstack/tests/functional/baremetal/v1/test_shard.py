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

from openstack.tests.functional.baremetal.v1 import base


class TestBareMetalShard(base.BaseBaremetalTest):
    min_microversion = '1.82'

    def test_shard(self):
        self.create_node(shard='functional-shard')
        self.create_node(shard='functional-shard')

        shards = {
            shard.name: shard.count
            for shard in self.system_admin_cloud.baremetal.shards()
        }
        self.assertEqual(2, shards.get('functional-shard'))
