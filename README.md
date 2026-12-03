# SuperMercado Aurora

ERP ligero con inteligencia artificial para una cadena de supermercados ficticia. Prototipo desarrollado como trabajo final de la asignatura Fundamentos de Sistemas de Información.

El sistema permite gestionar productos, inventario, ventas y pedidos a proveedores; calcula KPI en un dashboard; y ofrece un chatbot y dos agentes de IA que consultan los mismos datos del sistema. Todos los datos son ficticios.

## Integrantes

| Integrante | Responsabilidad principal |
| --- | --- |
| (nombre) | Datos, lógica de negocio y pruebas |
| (nombre) | Interfaz, flujo de negocio y dashboard |
| (nombre) | Chatbot y agentes de IA |

## Requisitos

- Python 3.10 o superior
- Git

## Instalación

```bash
git clone https://github.com/c4rlosaucu/supermercado-aurora
cd supermercado-aurora

python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -r requirements.txt
```

## Variables de entorno

Copia el archivo de ejemplo y completa los valores que necesites. El archivo `.env` nunca se sube al repositorio.

```bash
cp .env.example .env
```

| Variable | Para qué sirve |
| --- | --- |
| `LLM_API_KEY` | Clave de la API del modelo de lenguaje. Si queda vacía, el chatbot y los agentes funcionan en modo sin API. |
| `LLM_MODEL` | Nombre del modelo a usar. Si queda vacío, se usa `gemini-3.5-flash-lite`. |
| `DB_PATH` | Ruta del archivo de la base de datos SQLite. |

## Base de datos

La base de datos se crea desde cero con datos de demostración ficticios (semilla fija, así todos obtienen los mismos números):

```bash
python db/seed.py
```

## Ejecutar la aplicación

```bash
streamlit run app.py
```

Si Windows bloquea `streamlit.exe` (por ejemplo, con el Control de aplicaciones), usa esta alternativa, que ejecuta Streamlit con Python:

```bash
python -m streamlit run app.py
```

Se abre en el navegador, normalmente en `http://localhost:8501`.

## Ejecutar las pruebas

```bash
pytest
```

Alternativa, si el comando `pytest` está bloqueado o no se encuentra:

```bash
python -m pytest
```

## Estructura del proyecto

```text
app.py                  Entrada de la aplicación y navegación
pages/                  Pantallas de la interfaz (una por archivo)
services/               Lógica de negocio: la única capa que accede a la base de datos
ai/                     Chatbot, agentes de IA y registro de sus respuestas
db/                     Esquema de la base de datos y datos de demostración
tests/                  Pruebas automáticas
docs/                   Documentación (definición de los KPI)
prompts/                Historial de prompts de cada integrante
evidencias/             Capturas de pantalla y registro del proceso
```

Regla de arquitectura: la interfaz (`pages/`) y la IA (`ai/`) solo llaman funciones de `services/`; nunca leen la base de datos directamente.

## Estado del proyecto

- [ ] Base de datos y datos de demostración
- [ ] Servicios de negocio y KPI
- [ ] Gestión de productos, proveedores y clientes
- [ ] Flujo de venta y reposición
- [ ] Dashboard con KPI y gráficos
- [ ] Chatbot
- [ ] Agente de inventario y agente comercial
- [ ] Pruebas
- [ ] Informe y evidencias

## Seguridad y privacidad

- No se publican claves, contraseñas ni datos personales reales.
