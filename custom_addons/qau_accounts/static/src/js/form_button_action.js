// qau_accounts/static/src/js/form_button_action.js
odoo.define('qau_accounts.form_button_action', function (require) {
    'use strict';

    const { Component } = owl;
    const { useListener } = require('web.custom_hooks');
    const { registry } = require('web.core');
    const { _t } = require('web.core');

    class QAUCreateBudgetHeadButton extends Component {
        setup() {
            super.setup();
            useListener('click', this.onClick);
        }

        onClick() {
            this.trigger('do_action', {
                action: 'action_create_budget_head', // Ensure this matches your action ID
                options: {
                    view_type: 'form',
                    view_mode: 'form',
                    target: 'new',
                },
            });
        }
    }

    QAUCreateBudgetHeadButton.template = 'QAUCreateBudgetHeadButton';
    registry.category('actions').add('qau_accounts.create_budget_head_button', QAUCreateBudgetHeadButton);

    return QAUCreateBudgetHeadButton;
});
