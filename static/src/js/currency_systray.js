/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class CurrencySystray extends Component {
    static template = "l10n_cl_currency_updater_cl.CurrencySystray";

    setup() {
        this.orm = useService("orm");
        this.state = useState({
            uf: null,
            usd: null,
        });

        onWillStart(async () => {
            await this.loadRates();
        });
    }

    async loadRates() {
        const rates = await this.orm.call("res.currency", "get_cl_systray_rates", []);
        const formatter = new Intl.NumberFormat("es-CL", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
        });
        this.state.uf = rates.UF ? formatter.format(rates.UF) : "--";
        this.state.usd = rates.USD ? formatter.format(rates.USD) : "--";
    }
}

registry.category("systray").add("CurrencySystray", {
    Component: CurrencySystray,
}, { sequence: 1 });
