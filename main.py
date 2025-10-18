from fastapi import FastAPI

from routes import asistentes, comentarios, eventos

app = FastAPI(
    title="EventHub API",
    version="1.0",
    description="API RESTful para la gestion de eventos con HATEOAS",
)

app.include_router(eventos.router, prefix="/v1/eventos", tags=["Eventos"])
app.include_router(asistentes.router, prefix="/v1/eventos", tags=["Asistentes"])
app.include_router(comentarios.router, prefix="/v1/eventos", tags=["Comentarios"])
