"""HTTP API and static web app.

Sessions live in memory only and expire after 30 minutes. Nothing the worker says or uploads
is written to disk."""
from __future__ import annotations
import os, time, uuid
from collections import OrderedDict
from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from . import casefile, dialog, llm, pack, speech
from .texts import t, LANGS

MAX_UPLOAD = 8 * 1024 * 1024
TTL = 30 * 60
MAX_SESSIONS = 500
WEB = Path(os.getenv("KAAMSETU_WEB", Path(__file__).resolve().parent.parent / "web"))

class _Store:
    def __init__(self):
        self.d: OrderedDict[str, tuple[float, dialog.Session]] = OrderedDict()

    def new(self, lang: str) -> tuple[str, dialog.Session]:
        self._expire()
        sid = uuid.uuid4().hex
        s = dialog.Session(lang=lang if lang in LANGS else "mr")
        self.d[sid] = (time.time(), s)
        while len(self.d) > MAX_SESSIONS:
            self.d.popitem(last=False)
        return sid, s

    def get(self, sid: str) -> dialog.Session:
        self._expire()
        if sid not in self.d:
            raise HTTPException(404, "session expired")
        _, s = self.d.pop(sid)
        self.d[sid] = (time.time(), s)
        return s

    def drop(self, sid: str):
        self.d.pop(sid, None)

    def _expire(self):
        now = time.time()
        for k in [k for k, (ts, _) in self.d.items() if now - ts > TTL]:
            self.d.pop(k, None)

class NewSession(BaseModel):
    lang: str = "mr"

class Say(BaseModel):
    id: str
    text: str

class Docs(BaseModel):
    id: str
    have: dict[str, bool]

class TTS(BaseModel):
    text: str
    lang: str = "mr"

def create_app() -> FastAPI:
    app = FastAPI(title="Kaam Setu")
    store = _Store()

    @app.get("/api/status")
    def status():
        p = pack.load()
        return {"speech": "sarvam" if speech.enabled() else "browser", "llm": "on" if llm.enabled() else "off",
                "pack": p["pack"], "pack_retrieved": p["retrieved"], "sources": len(p["sources"])}

    @app.get("/api/pack")
    def get_pack():
        return pack.load()

    @app.get("/api/docs-list")
    def docs_list(lang: str = "mr"):
        lang = lang if lang in LANGS else "mr"
        return {k: v[lang] for k, v in casefile.DOCS.items()}

    @app.post("/api/session")
    def new_session(body: NewSession):
        sid, s = store.new(body.lang)
        return {"id": sid, "lang": s.lang, "text": t("greet", s.lang)}

    @app.delete("/api/session/{sid}")
    def end_session(sid: str):
        store.drop(sid)
        return {"ok": True}

    @app.post("/api/say")
    def say(body: Say):
        if not body.text.strip():
            raise HTTPException(400, "empty")
        return dialog.say(store.get(body.id), body.text[:1000])

    @app.post("/api/slip")
    async def slip(id: str = Form(...), file: UploadFile = File(...)):
        s = store.get(id)
        data = await file.read(MAX_UPLOAD + 1)
        if len(data) > MAX_UPLOAD:
            raise HTTPException(413, "file too large")
        try:
            return dialog.read_slip(s, data, file.filename or "slip")
        except ValueError:
            return dialog._resp(s, t("slip_unreadable", s.lang), "slip_unreadable")

    @app.post("/api/documents")
    def documents(body: Docs):
        s = store.get(body.id)
        r = dialog.set_docs(s, body.have)
        return r or {"text": "", "casefile": None, "sources": [], "intent": "docs", "lang": s.lang, "ask": None}

    @app.get("/api/log/{sid}")
    def log(sid: str):
        return store.get(sid).log

    @app.post("/api/stt")
    async def stt(file: UploadFile = File(...), lang: str = Form("")):
        if not speech.enabled():
            raise HTTPException(503, "server speech is off; the browser handles speech")
        data = await file.read(MAX_UPLOAD + 1)
        if len(data) > MAX_UPLOAD:
            raise HTTPException(413, "file too large")
        return speech.transcribe(data, file.filename or "audio.wav", lang or None)

    @app.post("/api/tts")
    def tts(body: TTS):
        if not speech.enabled():
            raise HTTPException(503, "server speech is off; the browser handles speech")
        return Response(speech.synthesize(body.text, body.lang), media_type="audio/wav")

    if WEB.exists():
        app.mount("/static", StaticFiles(directory=WEB), name="static")

        @app.get("/")
        def index():
            return FileResponse(WEB / "index.html")

    return app

app = create_app()
