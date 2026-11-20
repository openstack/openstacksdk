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


class AuditTemplate(_common.Resource):
    """A Watcher audit template.

    An audit template stores the settings used to launch
    :class:`~openstack.resource_optimization.v1.audit.Audit` instances,
    such as the goal, the strategy and the strategy parameters.

    Audit templates are created and updated with the ``goal`` and
    ``strategy`` attributes, which accept either a UUID or a name. The
    server returns the resolved relationships in the ``goal_uuid``,
    ``goal_name``, ``strategy_uuid`` and ``strategy_name`` attributes
    instead. Updating an audit template sends a JSON Patch document
    built from the modified attributes.
    """

    resource_key = None
    resources_key = 'audit_templates'
    base_path = '/audit_templates'

    # ``default_parameters``, the newest field exposed by this resource,
    # was added in API version 1.7.
    _max_microversion = '1.7'

    # capabilities
    allow_create = True
    allow_fetch = True
    allow_commit = True
    allow_delete = True
    allow_list = True
    allow_patch = True
    commit_opts = resource.CommitOpts(method='PATCH')

    _query_mapping = resource.QueryParameters(
        'goal',
        'strategy',
        include_sorting_defaults=True,
    )

    #: The UUID or name of the goal of this audit template. This is
    #: used when creating or updating an audit template.
    goal = resource.Body('goal')
    #: The UUID or name of the strategy of this audit template. This is
    #: used when creating or updating an audit template.
    strategy = resource.Body('strategy')

    #: The timestamp when this audit template was created.
    created_at = resource.Body('created_at')
    #: The default strategy parameters for audits created from this
    #: audit template.
    default_parameters = resource.Body('default_parameters', type=dict)
    #: The timestamp when this audit template was soft deleted.
    deleted_at = resource.Body('deleted_at')
    #: A short description of this audit template.
    description = resource.Body('description')
    #: The name of the goal of this audit template.
    goal_name = resource.Body('goal_name')
    #: The UUID of the goal of this audit template. The server returns
    #: this attribute and it is not used when creating or updating an
    #: audit template.
    goal_uuid = resource.Body('goal_uuid')
    #: A list containing self and bookmark links.
    links = resource.Body('links', type=list)
    #: The name of this audit template.
    name = resource.Body('name')
    #: The scope of the audits created from this audit template.
    scope = resource.Body('scope', type=list)
    #: The name of the strategy of this audit template.
    strategy_name = resource.Body('strategy_name')
    #: The UUID of the strategy of this audit template. The server
    #: returns this attribute and it is not used when creating or
    #: updating an audit template.
    strategy_uuid = resource.Body('strategy_uuid')
    #: The timestamp when this audit template was last updated.
    updated_at = resource.Body('updated_at')

    # Watcher identifies audit templates by UUID while the SDK
    # addresses resources by ``id``. Declaring ``id`` as the alternate
    # ID body field also makes JSON Patch generation correct for a
    # resource built out of an ID, such as when updating through the
    # proxy.
    #: The UUID of this audit template.
    id = resource.Body('uuid', alternate_id=True)
