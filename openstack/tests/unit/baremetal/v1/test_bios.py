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

import copy
from typing import Any
from unittest import mock

from openstack.baremetal.v1 import bios
from openstack.tests.unit import base

NODE_ID = "6d85703a-565d-469a-96ce-30b6de53079d"
SETTING_NAME = "ProcVirtualization"

# Item as returned by GET /v1/nodes/{node}/bios?detail=True
FAKE: dict[str, Any] = {
    "allowable_values": ["Enabled", "Disabled"],
    "attribute_type": "Enumeration",
    "created_at": "2016-08-18T22:28:49.946416+00:00",
    "links": [
        {
            "href": (
                f"http://127.0.0.1:6385/v1/nodes/{NODE_ID}/bios/{SETTING_NAME}"
            ),
            "rel": "self",
        },
        {
            "href": (
                f"http://127.0.0.1:6385/nodes/{NODE_ID}/bios/{SETTING_NAME}"
            ),
            "rel": "bookmark",
        },
    ],
    "lower_bound": None,
    "max_length": None,
    "min_length": None,
    "name": SETTING_NAME,
    "read_only": False,
    "reset_required": True,
    "unique": False,
    "updated_at": None,
    "upper_bound": None,
    "value": "Enabled",
}


class TestBiosSetting(base.TestCase):
    def test_basic(self):
        sot = bios.BiosSetting()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('bios', sot.resources_key)
        self.assertEqual('/nodes/%(node_id)s/bios', sot.base_path)
        self.assertFalse(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertFalse(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertFalse(sot.allow_patch)
        self.assertDictEqual(
            {
                'detail': 'detail',
                'fields': {'format': 'csv'},
                'limit': 'limit',
                'marker': 'marker',
            },
            sot._query_mapping._mapping,
        )

    def test_instantiate(self):
        sot = bios.BiosSetting(node_id=NODE_ID, **FAKE)
        self.assertEqual(NODE_ID, sot.node_id)
        self.assertEqual(FAKE['name'], sot.id)
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['allowable_values'], sot.allowable_values)
        self.assertEqual(FAKE['attribute_type'], sot.attribute_type)
        self.assertEqual(FAKE['created_at'], sot.created_at)
        self.assertEqual(FAKE['read_only'], sot.is_read_only)
        self.assertEqual(FAKE['reset_required'], sot.is_reset_required)
        self.assertEqual(FAKE['unique'], sot.is_unique)
        self.assertEqual(FAKE['links'], sot.links)
        self.assertEqual(FAKE['lower_bound'], sot.lower_bound)
        self.assertEqual(FAKE['max_length'], sot.max_length)
        self.assertEqual(FAKE['min_length'], sot.min_length)
        self.assertEqual(FAKE['updated_at'], sot.updated_at)
        self.assertEqual(FAKE['upper_bound'], sot.upper_bound)
        self.assertEqual(FAKE['value'], sot.value)

    def test_translate_response(self):
        # GET /v1/nodes/{node}/bios/{name} returns the setting wrapped in an
        # object keyed by the setting name.
        sot = bios.BiosSetting(node_id=NODE_ID, name=SETTING_NAME)
        response = mock.Mock(status_code=200, headers={})
        response.json.return_value = {SETTING_NAME: copy.deepcopy(FAKE)}
        sot._translate_response(response)
        self.assertEqual(SETTING_NAME, sot.name)
        self.assertEqual(FAKE['value'], sot.value)
        self.assertEqual(FAKE['attribute_type'], sot.attribute_type)
