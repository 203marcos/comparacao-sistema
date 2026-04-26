import time
import uuid

from fastapi import FastAPI, Request

from logger import log_event

app = FastAPI(title="Tracing de Requisicoes")


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    log_event(request_id, "REQUEST_START", request.url.path)
    response = await call_next(request)
    log_event(request_id, "REQUEST_END", request.url.path)

    return response


@app.get("/pedido")
def pedido(request: Request):
    request_id = request.state.request_id

    log_event(request_id, "PEDIDO", "Iniciando pedido")
    time.sleep(1)

    return pagamento(request_id)


def pagamento(request_id: str):
    log_event(request_id, "PAGAMENTO", "Processando pagamento")
    time.sleep(1)

    return notificacao(request_id)


def notificacao(request_id: str):
    log_event(request_id, "NOTIFICACAO", "Enviando notificacao")

    return {
        "status": "ok",
        "request_id": request_id,
        "message": "Fluxo completo executado",
    }
