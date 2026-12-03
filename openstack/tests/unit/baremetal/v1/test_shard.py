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

from typing import Any

from openstack.baremetal.v1 import shard
from openstack.tests.unit import base


FAKE: dict[str, Any] = {
    "name": "shard1",
    "count": 3,
}


class TestShard(base.TestCase):
    def test_basic(self):
        sot = shard.Shard()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('shards', sot.resources_key)
        self.assertEqual('/shards', sot.base_path)
        self.assertFalse(sot.allow_create)
        self.assertFalse(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertFalse(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertFalse(sot.allow_patch)
        self.assertDictEqual({}, sot._query_mapping._mapping)
        self.assertEqual('1.82', sot._min_microversion)

    def test_instantiate(self):
        sot = shard.Shard(**FAKE)
        self.assertEqual(FAKE['name'], sot.id)
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['count'], sot.count)
