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


class Action(_common.Resource):
    """A Watcher action.

    An action is an atomic task that Watcher executes as part of an
    :class:`~openstack.resource_optimization.v1.action_plan.ActionPlan`.
    Actions are created by Watcher and cannot be created or deleted
    through the API. They can be filtered by action plan or audit, but
    not by both at the same time.

    Watcher exposes two action mutations. A ``PENDING`` action can be
    skipped by changing its state to ``SKIPPED`` while the action plan
    is ``RECOMMENDED`` or ``PENDING``; an optional ``status_message``
    can be supplied. The ``status_message`` of an action that is
    already ``SKIPPED`` can also be updated. These operations are
    exposed through the ``skip_action`` and
    ``update_action_status_message`` proxy methods and require API
    microversion 1.5.
    """

    resource_key = None
    resources_key = 'actions'
    base_path = '/actions'

    # ``status_message`` and the skip/status-message operations were
    # added in API version 1.5. Mutations request that version explicitly.
    _max_microversion = '1.5'

    # capabilities
    allow_create = False
    allow_fetch = True
    allow_commit = False
    allow_delete = False
    allow_list = True
    allow_patch = True

    _query_mapping = resource.QueryParameters(
        'action_plan_uuid',
        'audit_uuid',
        include_sorting_defaults=True,
    )

    #: The UUID of the action plan this action belongs to.
    action_plan_uuid = resource.Body('action_plan_uuid')
    #: The type of this action, for example ``nop`` or ``migrate``.
    action_type = resource.Body('action_type')
    #: The timestamp when this action was created.
    created_at = resource.Body('created_at')
    #: The timestamp when this action was soft deleted.
    deleted_at = resource.Body('deleted_at')
    #: A description of this action, derived by the server from its
    #: type.
    description = resource.Body('description')
    #: The input parameters of this action.
    input_parameters = resource.Body('input_parameters', type=dict)
    #: A list containing self and bookmark links.
    links = resource.Body('links', type=list)
    #: The UUIDs of the actions this action depends on.
    parents = resource.Body('parents', type=list)
    #: The current state of this action.
    state = resource.Body('state')
    #: A message describing the latest state change of this action.
    status_message = resource.Body('status_message')
    #: The timestamp when this action was last updated.
    updated_at = resource.Body('updated_at')

    #: The ID of this action.
    id = resource.Body('uuid', alternate_id=True)
