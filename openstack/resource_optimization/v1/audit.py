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

from keystoneauth1 import adapter
from keystoneauth1 import discover

from openstack import exceptions
from openstack import resource
from openstack.resource_optimization.v1 import _common
from openstack import utils


class Audit(_common.Resource):
    """A Watcher audit.

    An audit is a request to optimize a cluster against a
    :class:`~openstack.resource_optimization.v1.goal.Goal`. Watcher
    creates an action plan for every audit.

    Audits are created from an audit template or directly from a goal.
    The ``audit_template_uuid``, ``goal`` and ``strategy`` attributes
    are only used when creating an audit. The server returns the
    relationships in the ``goal_uuid``, ``goal_name``, ``strategy_uuid``
    and ``strategy_name`` attributes instead. Updating an audit sends a
    JSON Patch document built from the modified attributes.
    """

    resource_key = None
    resources_key = 'audits'
    base_path = '/audits'

    # ``status_message``, the newest field exposed by this resource,
    # was added in API version 1.5.
    _max_microversion = '1.5'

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

    #: The UUID of the audit template to create the audit from. Either
    #: this or :attr:`goal` must be provided when creating an audit.
    #: The server does not return this attribute.
    audit_template_uuid = resource.Body('audit_template_uuid')
    #: The UUID or name of the goal to optimize against. Mutually
    #: exclusive with :attr:`audit_template_uuid`. Only used when
    #: creating an audit.
    goal = resource.Body('goal')
    #: The UUID or name of the strategy to use. Only used when creating
    #: an audit.
    strategy = resource.Body('strategy')

    #: The type of this audit: ``ONESHOT``, ``CONTINUOUS`` or ``EVENT``.
    audit_type = resource.Body('audit_type')
    #: Whether to execute the action plan automatically once the audit
    #: succeeds.
    auto_trigger = resource.Body('auto_trigger', type=bool)
    #: The timestamp when this audit was created.
    created_at = resource.Body('created_at')
    #: The timestamp when this audit was soft deleted.
    deleted_at = resource.Body('deleted_at')
    #: The end time of a continuous audit.
    end_time = resource.Body('end_time')
    #: Whether the action plan of this audit may run in parallel with
    #: other action plans.
    force = resource.Body('force', type=bool)
    #: The name of the goal this audit optimizes against.
    goal_name = resource.Body('goal_name')
    #: The UUID of the goal this audit optimizes against. The server
    #: returns this attribute and it is not used when creating an audit.
    goal_uuid = resource.Body('goal_uuid')
    #: The hostname of the Watcher service that runs this audit.
    hostname = resource.Body('hostname')
    #: The launch interval of a continuous audit, in seconds or cron format.
    interval = resource.Body('interval')
    #: A list containing self and bookmark links.
    links = resource.Body('links', type=list)
    #: The name of this audit.
    name = resource.Body('name')
    #: The next time this audit will be launched.
    next_run_time = resource.Body('next_run_time')
    #: The strategy parameters for this audit.
    parameters = resource.Body('parameters', type=dict)
    #: The scope of this audit. The server populates this attribute and
    #: it is not used when creating an audit.
    scope = resource.Body('scope', type=list)
    #: The start time of a continuous audit.
    start_time = resource.Body('start_time')
    #: The current state of this audit.
    state = resource.Body('state')
    #: A message describing the latest state change of this audit. The
    #: server updates this attribute.
    status_message = resource.Body('status_message')
    #: The name of the strategy this audit uses.
    strategy_name = resource.Body('strategy_name')
    #: The UUID of the strategy this audit uses. The server returns
    #: this attribute and it is not used when creating an audit.
    strategy_uuid = resource.Body('strategy_uuid')
    #: The timestamp when this audit was last updated.
    updated_at = resource.Body('updated_at')

    # Watcher identifies audits by UUID while the SDK addresses
    # resources by ``id``. Declaring ``id`` as the alternate ID body
    # field also makes JSON Patch generation correct for a resource
    # built out of an ID, such as when updating through the proxy.
    #: The UUID of this audit.
    id = resource.Body('uuid', alternate_id=True)

    def trigger(
        self,
        session: adapter.Adapter,
        *,
        microversion: str | None = None,
    ) -> None:
        """Trigger this audit through the webhook API.

        Only ``EVENT`` audits in the ``PENDING`` or ``SUCCEEDED`` state
        can be triggered. The server returns ``202 Accepted`` without a
        response body.

        :param session: The session to use for making this request.
        :param microversion: API version to override the negotiated one.
        :returns: ``None``
        :raises: :class:`~openstack.exceptions.NotSupported` when the
            selected API microversion is lower than 1.4.
        :raises: :class:`~openstack.exceptions.NotFoundException` when
            the audit does not exist.
        :raises: :class:`~openstack.exceptions.SDKException` when the
            server rejects the audit type or state.
        """
        if microversion is None:
            microversion = utils.select_microversion(session, minimum='1.4')
        elif discover.normalize_version_number(microversion) < (1, 4):
            raise exceptions.NotSupported(
                'Audit trigger requires API microversion 1.4 or later, '
                f'but {microversion} was requested.'
            )
        # Watcher requires an empty JSON object in the request body.
        response = session.post(
            utils.urljoin('/webhooks', self.id),
            json={},
            microversion=microversion,
        )
        exceptions.raise_from_response(response)

    @classmethod
    def _transform_create_request(
        cls,
        session: adapter.Adapter,
        request: resource._Request,
        *,
        microversion: str | None,
    ) -> resource._Request:
        # Watcher marks ``scope`` as read-only in the audit creation
        # schema, even though it is returned in audit representations.
        # Never send it, for example when creating an audit from an
        # instance built out of an existing audit.
        assert isinstance(request.body, dict)  # narrow type
        request.body.pop('scope', None)
        return request
