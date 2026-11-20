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

from openstack import resource
from openstack.resource_optimization.v1 import _common


class ScoringEngine(_common.Resource):
    """A Watcher scoring engine.

    A scoring engine is a driver that computes a score out of metric
    values, used by some strategies to rank resources.
    """

    resource_key = None
    resources_key = 'scoring_engines'
    base_path = '/scoring_engines'

    # capabilities
    allow_create = False
    allow_fetch = True
    allow_commit = False
    allow_delete = False
    allow_list = True

    _query_mapping = resource.QueryParameters(include_sorting_defaults=True)

    #: A human readable description of this scoring engine.
    description = resource.Body('description')
    #: A list containing self and bookmark links.
    links = resource.Body('links')
    #: The metainfo of this scoring engine, only included in detailed
    #: listings.
    metainfo = resource.Body('metainfo')
    #: The name of this scoring engine.
    name = resource.Body('name')
    #: The ID of this scoring engine.
    id = resource.Body('uuid', alternate_id=True)
