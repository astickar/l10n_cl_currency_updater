# l10n_cl_currency_updater_cl

## Actualización Automática UF y Dólar (Chile)

## Para Odoo 17.0

Se debe cargar el módulo completo en el directorio de addons y otorgar los permisos correspondientes.

chown -R odoo-user:odoo-user l10n_cl_currency_updater_cl

Además se deben crear 2 variables qeu se usarán para las API de Banco central y de calculadora UF

En una configuración limpia en Odoo: Solo debes ir a Ajustes > Técnico > Parámetros > Parámetros del sistema y crear:

    - Clave: bcentral.api_token
    - Valor: token del Banco Central

    - Calve: calculadora_uf.api_key
    - Valor: " "  un espacio en blanco sin las comillas

Este valor podría cambiar, por ahora la URL de calculadora UF es sin token

Revisar: https://si3.bcentral.cl/siete/
Se debe crear un usuario, luego asignará un token para la API y se deberá activar (todo esto está explicado en esa página)

La aplicación además muestra en la parte superior el último valor del dolar y la UF en todo momento para referencia

Una vez agregado el módulo a los addons se debe:
Ajustes > Modo desarrollador
Aplicaciones > Actualizar Lista de Aplicaciones
Luego buscar currency y aplicar el módulo

La aplicación se verá en:

Ajustes > Técnico > Automatización > Acciones Planificadas

Alli aparecerá como: *Chile: Actualizar Dólar y UF diariamente*

Se podrá modificar la fecha y hora a la que se actualiza y también se puede desactivar
