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

from __future__ import annotations

from collections.abc import Generator
from typing import Any, ClassVar, Literal

from openstack import proxy
from openstack import resource
from openstack.resource_optimization.v1 import action as _action
from openstack.resource_optimization.v1 import action_plan as _action_plan
from openstack.resource_optimization.v1 import audit as _audit
from openstack.resource_optimization.v1 import (
    audit_template as _audit_template,
)
from openstack.resource_optimization.v1 import data_model as _data_model
from openstack.resource_optimization.v1 import goal as _goal
from openstack.resource_optimization.v1 import (
    scoring_engine as _scoring_engine,
)
from openstack.resource_optimization.v1 import service as _service
from openstack.resource_optimization.v1 import strategy as _strategy
from openstack import utils


class Proxy(proxy.Proxy):
    api_version: ClassVar[Literal['1']] = '1'

    # ====== Audits ======

    def audits(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_audit.Audit, None, None]:
        """Retrieve a generator of audits.

        :param details: Whether to return detailed audit records, which
            are provided by the ``/audits/detail`` endpoint. Watcher
            collection endpoints return summary records by default.
        :param query: Optional query parameters to be sent to restrict
            the audits to be returned. Available parameters include:

            * ``goal``: The UUID or name of a goal to filter audits by.
            * ``strategy``: The UUID or name of a strategy to filter
              audits by.
            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the UUID of the last-seen item from the response
              as the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of audit instances.
        """
        return self._list(_audit.Audit, details=details, **query)

    def get_audit(
        self,
        audit: str | _audit.Audit,
    ) -> _audit.Audit:
        """Get a single audit.

        :param audit: The value can be the UUID or name of an audit, or
            a :class:`~openstack.resource_optimization.v1.audit.Audit`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.audit.Audit`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            audit matching the criteria could be found.
        """
        return self._get(_audit.Audit, audit)

    def create_audit(self, **attrs: Any) -> _audit.Audit:
        """Create a new audit from attributes.

        :param attrs: Keyword arguments that will be used to create an
            :class:`~openstack.resource_optimization.v1.audit.Audit`.
            They are comprised of the writable properties of the
            ``Audit`` class. Either ``audit_template_uuid`` or ``goal``
            must be provided and ``audit_type`` is required. The
            ``scope`` attribute is populated by the server and is
            ignored when creating an audit.
        :returns: The results of audit creation.
        """
        return self._create(_audit.Audit, **attrs)

    def update_audit(
        self,
        audit: str | _audit.Audit,
        **attrs: Any,
    ) -> _audit.Audit:
        """Update an audit.

        The changes are sent to the server as a JSON Patch document.

        :param audit: The value can be the UUID or name of an audit, or
            a :class:`~openstack.resource_optimization.v1.audit.Audit`
            instance.
        :param attrs: The attributes to update on the audit represented
            by the ``audit`` parameter.
        :returns: The updated audit.
        """
        return self._update(_audit.Audit, audit, **attrs)

    def delete_audit(
        self,
        audit: str | _audit.Audit,
        ignore_missing: bool = True,
    ) -> None:
        """Delete an audit.

        :param audit: The value can be the UUID or name of an audit, or
            a :class:`~openstack.resource_optimization.v1.audit.Audit`
            instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the audit could not be found. When set to
            ``True``, no exception will be raised when attempting to
            delete a non-existent audit.
        :returns: ``None``
        """
        self._delete(_audit.Audit, audit, ignore_missing=ignore_missing)

    # ====== Audit templates ======

    def audit_templates(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_audit_template.AuditTemplate, None, None]:
        """Retrieve a generator of audit templates.

        :param details: Whether to return detailed audit template
            records, which are provided by the ``/audit_templates/detail``
            endpoint. Watcher collection endpoints return summary
            records by default.
        :param query: Optional query parameters to be sent to restrict
            the audit templates to be returned. Available parameters
            include:

            * ``goal``: The UUID or name of a goal to filter audit
              templates by.
            * ``strategy``: The UUID or name of a strategy to filter
              audit templates by.
            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the UUID of the last-seen item from the response
              as the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of audit template instances.
        """
        return self._list(
            _audit_template.AuditTemplate, details=details, **query
        )

    def get_audit_template(
        self,
        audit_template: str | _audit_template.AuditTemplate,
    ) -> _audit_template.AuditTemplate:
        """Get a single audit template.

        :param audit_template: The value can be the UUID or name of an
            audit template, or a
            :class:`~openstack.resource_optimization.v1.audit_template.AuditTemplate`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.audit_template.AuditTemplate`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            audit template matching the criteria could be found.
        """
        return self._get(_audit_template.AuditTemplate, audit_template)

    def create_audit_template(
        self, **attrs: Any
    ) -> _audit_template.AuditTemplate:
        """Create a new audit template from attributes.

        :param attrs: Keyword arguments that will be used to create an
            :class:`~openstack.resource_optimization.v1.audit_template.AuditTemplate`.
            They are comprised of the writable properties of the
            ``AuditTemplate`` class. ``name`` and ``goal`` are
            required; use the ``goal`` and ``strategy`` attributes with
            a UUID or a name, not ``goal_uuid`` or ``strategy_uuid``.
        :returns: The results of audit template creation.
        """
        return self._create(_audit_template.AuditTemplate, **attrs)

    def update_audit_template(
        self,
        audit_template: str | _audit_template.AuditTemplate,
        **attrs: Any,
    ) -> _audit_template.AuditTemplate:
        """Update an audit template.

        The changes are sent to the server as a JSON Patch document.
        Use the ``goal`` and ``strategy`` attributes to change the
        relations, not ``goal_uuid`` or ``strategy_uuid``. Watcher
        requires new ``default_parameters`` in the same request when
        the goal or strategy changes on a template that already has
        default parameters.

        :param audit_template: The value can be the UUID or name of an
            audit template, or a
            :class:`~openstack.resource_optimization.v1.audit_template.AuditTemplate`
            instance.
        :param attrs: The attributes to update on the audit template
            represented by the ``audit_template`` parameter.
        :returns: The updated audit template.
        """
        return self._update(
            _audit_template.AuditTemplate, audit_template, **attrs
        )

    def delete_audit_template(
        self,
        audit_template: str | _audit_template.AuditTemplate,
        ignore_missing: bool = True,
    ) -> None:
        """Delete an audit template.

        :param audit_template: The value can be the UUID or name of an
            audit template, or a
            :class:`~openstack.resource_optimization.v1.audit_template.AuditTemplate`
            instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the audit template could not be found. When set
            to ``True``, no exception will be raised when attempting to
            delete a non-existent audit template.
        :returns: ``None``
        """
        self._delete(
            _audit_template.AuditTemplate,
            audit_template,
            ignore_missing=ignore_missing,
        )

    # ====== Action plans ======

    def action_plans(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_action_plan.ActionPlan, None, None]:
        """Retrieve a generator of action plans.

        :param details: Whether to return detailed action plan records,
            which are provided by the ``/action_plans/detail`` endpoint.
            Watcher collection endpoints return summary records by
            default.
        :param query: Optional query parameters to be sent to restrict
            the action plans to be returned. Available parameters
            include:

            * ``audit_uuid``: The UUID of an audit to filter action
              plans by.
            * ``strategy``: The UUID or name of a strategy to filter
              action plans by.
            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the UUID of the last-seen item from the response
              as the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of action plan instances.
        """
        return self._list(_action_plan.ActionPlan, details=details, **query)

    def get_action_plan(
        self,
        action_plan: str | _action_plan.ActionPlan,
    ) -> _action_plan.ActionPlan:
        """Get a single action plan.

        :param action_plan: The UUID of an action plan, or a
            :class:`~openstack.resource_optimization.v1.action_plan.ActionPlan`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.action_plan.ActionPlan`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            action plan matching the criteria could be found.
        """
        return self._get(_action_plan.ActionPlan, action_plan)

    def delete_action_plan(
        self,
        action_plan: str | _action_plan.ActionPlan,
        ignore_missing: bool = True,
    ) -> None:
        """Delete an action plan.

        The server allows action plans in the ``RECOMMENDED``,
        ``SUCCEEDED``, ``FAILED``, ``SUPERSEDED`` or ``CANCELLED`` state
        to be deleted.

        :param action_plan: The UUID of an action plan, or a
            :class:`~openstack.resource_optimization.v1.action_plan.ActionPlan`
            instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the action plan could not be found. When set to
            ``True``, no exception will be raised when attempting to
            delete a non-existent action plan.
        :returns: ``None``
        """
        self._delete(
            _action_plan.ActionPlan,
            action_plan,
            ignore_missing=ignore_missing,
        )

    def start_action_plan(
        self,
        action_plan: str | _action_plan.ActionPlan,
    ) -> _action_plan.ActionPlan:
        """Start an action plan.

        Only action plans in the ``RECOMMENDED`` state can be started.
        The server moves the action plan to ``PENDING`` and hands it to
        the applier.

        :param action_plan: The UUID of an action plan, or a
            :class:`~openstack.resource_optimization.v1.action_plan.ActionPlan`
            instance.
        :returns: The started action plan.
        :raises: :class:`~openstack.exceptions.NotFoundException` when the
            action plan does not exist, or
            :class:`~openstack.exceptions.SDKException` when the server
            rejects the request, for example because the action plan is
            not in the ``RECOMMENDED`` state.
        """
        res = self._get_resource(_action_plan.ActionPlan, action_plan)
        return res.start(self)

    def cancel_action_plan(
        self,
        action_plan: str | _action_plan.ActionPlan,
    ) -> _action_plan.ActionPlan:
        """Cancel an action plan.

        An ``ONGOING`` action plan is moved to ``CANCELLING``, while any
        other state is sent as ``CANCELLED``. The current state is
        fetched first because the target state depends on it, and the
        server validates whether the transition is allowed.

        The state can change between the fetch and the patch. For
        example, if a pending action plan starts in that window, the
        server rejects the ``CANCELLED`` transition; retrying
        ``cancel_action_plan`` will then send ``CANCELLING``.

        :param action_plan: The UUID of an action plan, or a
            :class:`~openstack.resource_optimization.v1.action_plan.ActionPlan`
            instance.
        :returns: The updated action plan.
        :raises: :class:`~openstack.exceptions.NotFoundException` when the
            action plan does not exist, or
            :class:`~openstack.exceptions.SDKException` when the server
            rejects the state transition.
        """
        res = self._get(_action_plan.ActionPlan, action_plan)
        target_state = 'CANCELLING' if res.state == 'ONGOING' else 'CANCELLED'
        return self._patch(
            _action_plan.ActionPlan,
            res,
            [
                {
                    'op': 'replace',
                    'path': '/state',
                    'value': target_state,
                }
            ],
        )

    # ====== Actions ======

    def actions(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_action.Action, None, None]:
        """Retrieve a generator of actions.

        :param details: Whether to return detailed action records, which
            are provided by the ``/actions/detail`` endpoint. Watcher
            collection endpoints return summary records by default.
        :param query: Optional query parameters to be sent to restrict
            the actions to be returned. Available parameters include:

            * ``action_plan_uuid``: The UUID of an action plan to filter
              actions by. Mutually exclusive with ``audit_uuid``.
            * ``audit_uuid``: The UUID of an audit to filter actions by.
              Mutually exclusive with ``action_plan_uuid``.
            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the UUID of the last-seen item from the response
              as the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of action instances.
        """
        return self._list(_action.Action, details=details, **query)

    def get_action(
        self,
        action: str | _action.Action,
    ) -> _action.Action:
        """Get a single action.

        :param action: The UUID of an action, or a
            :class:`~openstack.resource_optimization.v1.action.Action`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.action.Action`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            action matching the criteria could be found.
        """
        return self._get(_action.Action, action)

    def skip_action(
        self,
        action: str | _action.Action,
        status_message: str | None = None,
    ) -> _action.Action:
        """Skip an action.

        Only actions in the ``PENDING`` state can be skipped, and the
        action plan must be in the ``RECOMMENDED`` or ``PENDING``
        state. Skipping requires API microversion 1.5 or later.

        :param action: The UUID of an action, or a
            :class:`~openstack.resource_optimization.v1.action.Action`
            instance.
        :param status_message: An optional message explaining why the
            action was skipped.
        :returns: The updated action.
        :raises: :class:`~openstack.exceptions.NotSupported` when the
            server does not support API microversion 1.5 or later.
        :raises: :class:`~openstack.exceptions.NotFoundException` when
            the action does not exist.
        :raises: :class:`~openstack.exceptions.SDKException` when the
            server rejects the action state transition.
        """
        patch = [{'op': 'replace', 'path': '/state', 'value': 'SKIPPED'}]
        if status_message is not None:
            patch.append(
                {
                    'op': 'replace',
                    'path': '/status_message',
                    'value': status_message,
                }
            )
        res = self._get_resource(_action.Action, action)
        microversion = utils.select_microversion(self, minimum='1.5')
        return res.patch(self, patch, microversion=microversion)

    def update_action_status_message(
        self,
        action: str | _action.Action,
        status_message: str,
    ) -> _action.Action:
        """Update the status message of a skipped action.

        The action must already be in the ``SKIPPED`` state. This
        operation requires API microversion 1.5 or later.

        :param action: The UUID of an action, or a
            :class:`~openstack.resource_optimization.v1.action.Action`
            instance.
        :param status_message: The new status message.
        :returns: The updated action.
        :raises: :class:`~openstack.exceptions.NotSupported` when the
            server does not support API microversion 1.5 or later.
        :raises: :class:`~openstack.exceptions.NotFoundException` when
            the action does not exist.
        :raises: :class:`~openstack.exceptions.SDKException` when the
            server rejects the update.
        """
        res = self._get_resource(_action.Action, action)
        microversion = utils.select_microversion(self, minimum='1.5')
        return res.patch(
            self,
            [
                {
                    'op': 'replace',
                    'path': '/status_message',
                    'value': status_message,
                }
            ],
            microversion=microversion,
        )

    # ====== Goals ======

    def goals(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_goal.Goal, None, None]:
        """Retrieve a generator of goals.

        :param details: Whether to return detailed goal records, which are
            provided by the ``/goals/detail`` endpoint. Watcher collection
            endpoints return summary records by default.
        :param query: Optional query parameters to be sent to restrict the
            goals to be returned. Available parameters include:

            * ``limit``: Requests at most the specified number of items be
              returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use the
              ``limit`` parameter to make an initial limited request and
              use the UUID of the last-seen item from the response as
              the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested attribute.

        :returns: A generator of goal instances.
        """
        return self._list(_goal.Goal, details=details, **query)

    def get_goal(
        self,
        goal: str | _goal.Goal,
    ) -> _goal.Goal:
        """Get a single goal.

        :param goal: The value can be the UUID or name of a goal, or a
            :class:`~openstack.resource_optimization.v1.goal.Goal`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.goal.Goal`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            goal matching the criteria could be found.
        """
        return self._get(_goal.Goal, goal)

    # ====== Strategies ======

    def strategies(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_strategy.Strategy, None, None]:
        """Retrieve a generator of strategies.

        :param details: Whether to return detailed strategy records,
            which are provided by the ``/strategies/detail`` endpoint.
            Watcher collection endpoints return summary records by
            default.
        :param query: Optional query parameters to be sent to restrict
            the strategies to be returned. Available parameters include:

            * ``goal``: The UUID or name of a goal to filter strategies
              by.
            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the UUID of the last-seen item from the response
              as the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of strategy instances.
        """
        return self._list(_strategy.Strategy, details=details, **query)

    def get_strategy(
        self,
        strategy: str | _strategy.Strategy,
    ) -> _strategy.Strategy:
        """Get a single strategy.

        :param strategy: The value can be the UUID or name of a
            strategy, or a
            :class:`~openstack.resource_optimization.v1.strategy.Strategy`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.strategy.Strategy`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            strategy matching the criteria could be found.
        """
        return self._get(_strategy.Strategy, strategy)

    def strategy_states(
        self,
        strategy: str | _strategy.Strategy,
    ) -> Generator[_strategy.StrategyState, None, None]:
        """List the live state entries for a strategy.

        :param strategy: The value can be the UUID or name of a
            strategy, or a
            :class:`~openstack.resource_optimization.v1.strategy.Strategy`
            instance.
        :returns: A generator of
            :class:`~openstack.resource_optimization.v1.strategy.StrategyState`
            entries.
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            strategy matching the criteria could be found.
        """
        res = self._get_resource(_strategy.Strategy, strategy)
        return self._list(
            _strategy.StrategyState, strategy_id=res.id, paginated=False
        )

    # ====== Scoring engines ======

    def scoring_engines(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_scoring_engine.ScoringEngine, None, None]:
        """Retrieve a generator of scoring engines.

        :param details: Whether to return detailed scoring engine
            records, which are provided by the
            ``/scoring_engines/detail`` endpoint. Watcher collection
            endpoints return summary records by default.
        :param query: Optional query parameters to be sent to restrict
            the scoring engines to be returned. Available parameters
            include:

            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the UUID of the last-seen item from the response
              as the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of scoring engine instances.
        """
        return self._list(
            _scoring_engine.ScoringEngine, details=details, **query
        )

    def get_scoring_engine(
        self,
        scoring_engine: str | _scoring_engine.ScoringEngine,
    ) -> _scoring_engine.ScoringEngine:
        """Get a single scoring engine.

        :param scoring_engine: The value can be the UUID or name of a
            scoring engine, or a
            :class:`~openstack.resource_optimization.v1.scoring_engine.ScoringEngine`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.scoring_engine.ScoringEngine`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            scoring engine matching the criteria could be found.
        """
        return self._get(_scoring_engine.ScoringEngine, scoring_engine)

    # ====== Services ======

    def services(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_service.Service, None, None]:
        """Retrieve a generator of services.

        :param details: Whether to return detailed service records,
            which are provided by the ``/services/detail`` endpoint.
            Watcher collection endpoints return summary records by
            default.
        :param query: Optional query parameters to be sent to restrict
            the services to be returned. Available parameters include:

            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the ID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the ID of the last-seen item from the response as
              the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of service instances.
        """
        return self._list(_service.Service, details=details, **query)

    def get_service(
        self,
        service: str | _service.Service,
    ) -> _service.Service:
        """Get a single service.

        :param service: The value can be the ID or name of a service, or
            a :class:`~openstack.resource_optimization.v1.service.Service`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.service.Service`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            service matching the criteria could be found.
        """
        return self._get(_service.Service, service)

    # ====== Data model ======

    def get_data_model(
        self,
        data_model_type: str = 'compute',
        audit: str | _audit.Audit | None = None,
    ) -> _data_model.DataModel:
        """Get the cluster data model.

        The data model is not a standard collection or an individually
        addressable resource. It requires API microversion 1.3 or later.
        Watcher's extended compute attributes, ``server_pinned_az`` and
        ``server_flavor_extra_specs``, are included when the server
        provides API microversion 1.6 and enables extended attributes.

        :param data_model_type: The type of data model to retrieve.
            Watcher currently supports only ``compute``.
        :param audit: An optional audit whose scope should be used to
            filter the data model. The value can be the UUID of an audit,
            or a
            :class:`~openstack.resource_optimization.v1.audit.Audit`
            instance.
        :returns: A
            :class:`~openstack.resource_optimization.v1.data_model.DataModel`
            instance.
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            audit matching the criteria could be found.
        :raises: :class:`~openstack.exceptions.NotSupported` when the
            selected API microversion is lower than 1.3.
        :raises: :class:`~openstack.exceptions.SDKException` when the
            server rejects the data model type or audit scope.
        """
        params: dict[str, Any] = {'data_model_type': data_model_type}
        if audit is not None:
            params['audit_uuid'] = resource.Resource._get_id(audit)

        return self._get(
            _data_model.DataModel,
            requires_id=False,
            **params,
        )

    # ====== Webhooks ======

    def trigger_audit(
        self,
        audit: str | _audit.Audit,
    ) -> None:
        """Trigger an EVENT audit through the webhook API.

        Only ``EVENT`` audits in the ``PENDING`` or ``SUCCEEDED`` state
        can be triggered. The server returns ``202 Accepted`` without a
        response body. This operation requires API microversion 1.4 or
        later.

        :param audit: The value can be the UUID of an audit, or a
            :class:`~openstack.resource_optimization.v1.audit.Audit`
            instance.
        :returns: ``None``
        :raises: :class:`~openstack.exceptions.NotSupported` when the
            selected API microversion is lower than 1.4.
        :raises: :class:`~openstack.exceptions.NotFoundException` when
            the audit does not exist.
        :raises: :class:`~openstack.exceptions.SDKException` when the
            server rejects the audit type or state.
        """
        res = self._get_resource(_audit.Audit, audit)
        res.trigger(self)
