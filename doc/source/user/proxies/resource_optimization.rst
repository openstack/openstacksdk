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

Audit Template Operations
^^^^^^^^^^^^^^^^^^^^^^^^^

.. autoclass:: openstack.resource_optimization.v1._proxy.Proxy
   :noindex:
   :members: audit_templates, get_audit_template, create_audit_template,
             update_audit_template, delete_audit_template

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
