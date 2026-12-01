# Backend Lagjja (v1.004)
`pip install fastapi uvicorn httpx` · `uvicorn backend.app:app` · testet: `python3 -m pytest backend/test_api.py`
Endpoint-et: `/health`, `/hoods/{id}/summary`, `/projects`, `/top-contractors`, `/reports` (GET/POST), `/reports/{id}/status` (PATCH, kërkon `LAGJJA_ADMIN_TOKEN`), `/outages`.
`collectors.py`: KEDS (parser i pa testuar me punime reale). KRU nuk ka burim të lexueshëm automatikisht (faqja e ndërprerjeve nuk jep të dhëna në HTML).
