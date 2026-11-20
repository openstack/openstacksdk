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


class Strategy(_common.Resource):
    """A Watcher strategy.

    A strategy is a set of actions and settings used to achieve a
    :class:`~openstack.resource_optimization.v1.goal.Goal`.
    """

    resource_key = None
    resources_key = 'strategies'
    base_path = '/strategies'

    # capabilities
    allow_create = False
    allow_fetch = True
    allow_commit = False
    allow_delete = False
    allow_list = True

    _query_mapping = resource.QueryParameters(
        'goal', include_sorting_defaults=True
    )

    #: The localized display name of this strategy.
    display_name = resource.Body('display_name')
    #: The UUID of the goal this strategy achieves.
    goal_uuid = resource.Body('goal_uuid')
    #: The name of the goal this strategy achieves.
    goal_name = resource.Body('goal_name')
    #: A list containing self and bookmark links.
    links = resource.Body('links')
    #: The name of this strategy.
    name = resource.Body('name')
    #: The parameters specification of this strategy, only included in
    #: detailed listings.
    parameters_spec = resource.Body('parameters_spec')
    #: The ID of this strategy.
    id = resource.Body('uuid', alternate_id=True)


class StrategyState(resource.Resource):
    """One entry in the live state of a strategy.

    Watcher reports the strategy name and the availability of its
    requirements, such as datasources, metrics and cluster data models,
    as separate entries.
    """

    base_path = '/strategies/%(strategy_id)s/state'

    # capabilities
    allow_list = True

    #: The UUID or name used to look up the strategy.
    strategy_id = resource.URI('strategy_id')
    #: Additional information about this entry.
    comment = resource.Body('comment')
    #: Whether the requirement is mandatory; empty for the name entry.
    mandatory = resource.Body('mandatory')
    #: The strategy name or the availability reported for the requirement.
    state = resource.Body('state')
    #: Entry type, e.g. ``Name``, ``Datasource``, ``Metrics`` or ``CDM``.
    type = resource.Body('type')
