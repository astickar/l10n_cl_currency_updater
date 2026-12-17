{
    'name': 'Actualización Automática UF y Dólar (Chile)',
    'version': '17.0.1.0.0',
    'category': 'Accounting/Localizations',
    'summary': 'Actualiza diariamente el valor de la UF y el Dólar',
    'author': 'Andrés Stickar / Compass Consulting',
    'depends': ['base', 'account', 'web'],
    'data': [
        'data/ir_cron_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'l10n_cl_currency_updater_cl/static/src/js/currency_systray.js',
            'l10n_cl_currency_updater_cl/static/src/xml/currency_systray.xml',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}

