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

from openstack.resource_optimization.v1 import service
from openstack.tests.unit import base

# NOTE: Sample data from the Watcher api-ref documentation
FAKE: dict[str, Any] = {
    "created_at": "2018-03-26T11:55:24.075093+00:00",
    "deleted_at": None,
    "host": "controller",
    "id": 1,
    "last_seen_up": "2018-04-26T09:45:37.649314",
    "links": [
        {
            "rel": "self",
            "href": "http://controller:9322/v1/services/1",
        },
        {
            "rel": "bookmark",
            "href": "http://controller:9322/services/1",
        },
    ],
    "name": "watcher-applier",
    "status": "ACTIVE",
    "updated_at": "2018-04-26T09:45:37.653061+00:00",
}


class TestService(base.TestCase):
    def test_basic(self):
        sot = service.Service()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('services', sot.resources_key)
        self.assertEqual('/services', sot.base_path)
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
        # All service fields are available since API version 1.0, so
        # services are requested without a microversion.
        self.assertIsNone(sot._max_microversion)

    def test_instantiate(self):
        sot = service.Service(**FAKE)

        self.assertEqual(FAKE['id'], sot.id)
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['host'], sot.host)
        self.assertEqual(FAKE['status'], sot.status)
        self.assertEqual(FAKE['last_seen_up'], sot.last_seen_up)
        self.assertEqual(FAKE['links'], sot.links)
        self.assertEqual(FAKE['created_at'], sot.created_at)
        self.assertEqual(FAKE['updated_at'], sot.updated_at)
        self.assertEqual(FAKE['deleted_at'], sot.deleted_at)
