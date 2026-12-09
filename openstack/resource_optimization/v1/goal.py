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


class Goal(_common.Resource):
    """A Watcher goal.

    A goal is a human readable, observable and measurable end result
    having one objective to be achieved, for example "minimize the energy
    consumption" or "minimize the number of compute nodes".
    """

    resource_key = None
    resources_key = 'goals'
    base_path = '/goals'

    # capabilities
    allow_create = False
    allow_fetch = True
    allow_commit = False
    allow_delete = False
    allow_list = True

    _query_mapping = resource.QueryParameters(include_sorting_defaults=True)

    #: The timestamp when this goal was created.
    created_at = resource.Body('created_at')
    #: The timestamp when this goal was soft deleted.
    deleted_at = resource.Body('deleted_at')
    #: The efficacy specification of this goal.
    efficacy_specification = resource.Body('efficacy_specification')
    #: The localized display name of this goal.
    display_name = resource.Body('display_name')
    #: A list containing self and bookmark links.
    links = resource.Body('links')
    #: The name of this goal.
    name = resource.Body('name')
    #: The timestamp when this goal was last updated.
    updated_at = resource.Body('updated_at')
    #: The ID of this goal.
    id = resource.Body('uuid', alternate_id=True)
