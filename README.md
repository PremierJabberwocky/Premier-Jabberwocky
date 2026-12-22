# Analítica Premier

- `actualizar.py`: descarga los datos y escribe `sitio/datos.json`.
- `sitio/index.html`: el sitio. El modelo se calcula en el navegador.
- `.github/workflows/actualizar.yml`: actualiza y publica martes y viernes.

Probar en tu computador: `python actualizar.py` y luego `python -m http.server -d sitio`. Abre http://localhost:8000

Datos: football-data.co.uk y openfootball. Confirma los permisos antes de darle uso comercial.
