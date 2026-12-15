import logging
from datetime import timedelta
import requests
from odoo import models, fields, api

_logger = logging.getLogger(__name__)

class ResCurrency(models.Model):
    _inherit = 'res.currency'

    def _get_uf_value(self):
        """Obtiene el valor de la UF desde calculadora-uf.cl"""
        api_key = self.env['ir.config_parameter'].sudo().get_param('calculadora_uf.api_key')
        if not api_key:
            _logger.error("Falta configurar el parámetro del sistema 'calculadora_uf.api_key'")
            return None

        url = "https://www.calculadora-uf.cl/api/uf/hoy"
        headers = {"Authorization": f"Bearer {api_key}"}
        try:
            res = requests.get(url, timeout=10)
            res.raise_for_status()
            data = res.json()
            return float(data.get('valor', 0))
        except Exception as e:
            _logger.error("Error al obtener UF desde calculadora-uf.cl: %s", e)
            return None

    def _get_usd_value(self):
        """Obtiene el valor del Dólar Observado desde el Banco Central de Chile"""
        token = self.env['ir.config_parameter'].sudo().get_param('bcentral.api_token')
        if not token:
            _logger.error("Falta configurar el parámetro del sistema 'bcentral.api_token'")
            return None

        today = fields.Date.context_today(self)
        # Se consulta una ventana de 5 días para cubrir fines de semana y feriados
        first_date = (today - timedelta(days=5)).strftime('%Y-%m-%d')
        last_date = today.strftime('%Y-%m-%d')

        url = "https://si3.bcentral.cl/SieteRestWS/SieteRestWS.ashx"
        params = {
            'token': token.strip(),
            'function': 'GetSeries',
            'timeseries': 'F073.TCO.PRE.Z.D',
            'firstdate': first_date,
            'lastdate': last_date,
        }

        try:
            res = requests.get(url, params=params, timeout=15)
            res.raise_for_status()
            data = res.json()

            if data.get('Codigo') != 0:
                _logger.error("Error API Banco Central: %s", data.get('Descripcion'))
                return None

            obs_list = data.get('Series', {}).get('Obs', [])
            # Filtra valores nulos ('NaN') y obtiene el registro más reciente
            valid_obs = [obs for obs in obs_list if obs.get('value') and obs.get('value') != 'NaN']
            
            if not valid_obs:
                _logger.warning("No se encontraron observaciones válidas para el USD en el rango consultado.")
                return None

            latest_value = valid_obs[-1].get('value')
            return float(latest_value)

        except Exception as e:
            _logger.error("Error al obtener USD desde Banco Central: %s", e)
            return None

    @api.model
    def _cron_update_cl_currencies(self):
        """Actualiza USD y UF para la fecha actual."""
        _logger.info("Iniciando actualización de UF y Dólar...")

        currencies_to_update = {
            'UF': self._get_uf_value(),
            'USD': self._get_usd_value(),
        }

        today = fields.Date.context_today(self)
        companies = self.env['res.company'].search([('currency_id.name', '=', 'CLP')])

        if not companies:
            _logger.warning("No se encontraron compañías con moneda base CLP.")
            return

        Rate = self.env['res.currency.rate']

        for code, value in currencies_to_update.items():
            if not value or value <= 0:
                _logger.warning("No se obtuvo un valor válido para %s.", code)
                continue

            currency = self.search([('name', '=', code), ('active', 'in', [True, False])], limit=1)
            if not currency:
                _logger.warning("La moneda %s no existe en Odoo.", code)
                continue

            if not currency.active:
                currency.active = True

            # Odoo almacena la tasa inversa cuando la moneda base es CLP
            inverse_rate = 1.0 / value

            for company in companies:
                existing_rate = Rate.search([
                    ('currency_id', '=', currency.id),
                    ('name', '=', today),
                    ('company_id', '=', company.id)
                ], limit=1)

                if existing_rate:
                    existing_rate.write({'rate': inverse_rate})
                else:
                    Rate.create({
                        'currency_id': currency.id,
                        'name': today,
                        'rate': inverse_rate,
                        'company_id': company.id,
                    })

                _logger.info("Moneda %s actualizada para %s: Valor=%s (Tasa Odoo=%s)",
                             code, company.name, value, inverse_rate)


    @api.model
    def get_cl_systray_rates(self):
        """Devuelve el último valor registrado en CLP para UF y USD."""
        company_id = self.env.company.id
        Rate = self.env['res.currency.rate']
        result = {'UF': 0.0, 'USD': 0.0}

        for code in ['UF', 'USD']:
            currency = self.search([('name', '=', code), ('active', 'in', [True, False])], limit=1)
            if currency:
                last_rate = Rate.search([
                    ('currency_id', '=', currency.id),
                    ('company_id', 'in', [company_id, False]),
                ], order='name desc', limit=1)
                if last_rate and last_rate.rate:
                    # Convertimos la tasa inversa de Odoo a valor en CLP
                    result[code] = round(1.0 / last_rate.rate, 2)

        return result
