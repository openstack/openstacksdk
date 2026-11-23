Resource Optimization API
=========================

.. automodule:: openstack.resource_optimization.v1._proxy

The Resource Optimization Class
-------------------------------

The resource optimization high-level interface is available through the
``resource_optimization`` member of a
:class:`~openstack.connection.Connection` object. The
``resource_optimization`` member will only be added if the service is
detected. The service is also available through the ``infra_optim``
alias.

Audit Operations
^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: audits, get_audit, create_audit, update_audit, delete_audit

Audit Webhook Operations
^^^^^^^^^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: trigger_audit

Audit Template Operations
^^^^^^^^^^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: audit_templates, get_audit_template, create_audit_template,
             update_audit_template, delete_audit_template

Action Plan Operations
^^^^^^^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: action_plans, get_action_plan, delete_action_plan,
             start_action_plan, cancel_action_plan

Action Operations
^^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: actions, get_action, skip_action, update_action_status_message

Goal Operations
^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: goals, get_goal

Strategy Operations
^^^^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: strategies, get_strategy, strategy_states

Scoring Engine Operations
^^^^^^^^^^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: scoring_engines, get_scoring_engine

Service Operations
^^^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: services, get_service

Data Model Operations
^^^^^^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: get_data_model
