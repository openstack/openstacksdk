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

from openstack.resource_optimization.v1 import scoring_engine
from openstack.tests.unit import base

# NOTE: Sample data from the Watcher api-ref documentation
FAKE: dict[str, Any] = {
    "description": "Dummy Scorer calculating the maximum value",
    "links": [
        {
            "rel": "self",
            "href": (
                "http://controller:9322/v1/scoring_engines/"
                "1ac42282-4e77-473e-898b-62ea007f1deb"
            ),
        },
        {
            "rel": "bookmark",
            "href": (
                "http://controller:9322/scoring_engines/"
                "1ac42282-4e77-473e-898b-62ea007f1deb"
            ),
        },
    ],
    "metainfo": "",
    "name": "dummy_max_scorer",
    "uuid": "1ac42282-4e77-473e-898b-62ea007f1deb",
}


class TestScoringEngine(base.TestCase):
    def test_basic(self):
        sot = scoring_engine.ScoringEngine()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('scoring_engines', sot.resources_key)
        self.assertEqual('/scoring_engines', sot.base_path)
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
        # All scoring engine fields are available since API version 1.0,
        # so scoring engines are requested without a microversion.
        self.assertIsNone(sot._max_microversion)

    def test_instantiate(self):
        sot = scoring_engine.ScoringEngine(**FAKE)

        self.assertEqual(FAKE['uuid'], sot.id)
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['description'], sot.description)
        self.assertEqual(FAKE['metainfo'], sot.metainfo)
        self.assertEqual(FAKE['links'], sot.links)
