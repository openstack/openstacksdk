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

from openstack.resource_optimization.v1 import goal
from openstack.tests.unit import base

# NOTE: Sample data from the Watcher api-ref documentation
FAKE: dict[str, Any] = {
    "created_at": "2018-03-26T11:55:24.365584+00:00",
    "deleted_at": None,
    "display_name": "Saving Energy",
    "efficacy_specification": [],
    "links": [
        {
            "rel": "self",
            "href": (
                "http://controller:9322/v1/goals/"
                "6f52889a-9dd4-4dbb-8e70-39b56c4836cc"
            ),
        },
        {
            "rel": "bookmark",
            "href": (
                "http://controller:9322/goals/"
                "6f52889a-9dd4-4dbb-8e70-39b56c4836cc"
            ),
        },
    ],
    "name": "saving_energy",
    "updated_at": None,
    "uuid": "6f52889a-9dd4-4dbb-8e70-39b56c4836cc",
}


class TestGoal(base.TestCase):
    def test_basic(self):
        sot = goal.Goal()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('goals', sot.resources_key)
        self.assertEqual('/goals', sot.base_path)
        self.assertFalse(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertFalse(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertDictEqual(
            {
                'limit': 'limit',
                'marker': 'marker',
                'sort_dir': 'sort_dir',
                'sort_key': 'sort_key',
            },
            sot._query_mapping._mapping,
        )
        # All goal fields are available since API version 1.0, so goals
        # are requested without a microversion.
        self.assertIsNone(sot._max_microversion)

    def test_instantiate(self):
        sot = goal.Goal(**FAKE)

        self.assertEqual(FAKE['uuid'], sot.id)
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['display_name'], sot.display_name)
        self.assertEqual(
            FAKE['efficacy_specification'], sot.efficacy_specification
        )
        self.assertEqual(FAKE['links'], sot.links)
        self.assertEqual(FAKE['created_at'], sot.created_at)
        self.assertEqual(FAKE['updated_at'], sot.updated_at)
        self.assertEqual(FAKE['deleted_at'], sot.deleted_at)
