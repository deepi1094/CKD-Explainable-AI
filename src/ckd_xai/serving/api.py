"""HTTP API. Also serves the built dashboard at the root path."""

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any, Literal

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, create_model, model_validator

from ckd_xai import __version__
from ckd_xai.config import MODEL_PATH, REPORT_PATH, STATIC_DIR
from ckd_xai.data.features import CLINIC_FEATURES, FEATURES
from ckd_xai.serving.service import ModelUnavailableError, RiskService

REQUIRED = {"age", "sex"}
# The dashboard is one file with its script, styles and fonts inside, and loads nothing else.
PAGE_POLICY = (
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
    "font-src data:; img-src data:; base-uri 'none'; form-action 'none'; frame-ancestors 'self'"
)


class _PersonBase(BaseModel):
    # Strict: true is not the number 1, and "74" is not 74.
    model_config = ConfigDict(extra="forbid", strict=True)

    @model_validator(mode="after")
    def _pressures_are_ordered(self) -> "_PersonBase":
        systolic, diastolic = getattr(self, "systolic", None), getattr(self, "diastolic", None)
        if systolic is not None and diastolic is not None and systolic <= diastolic:
            raise ValueError("systolic pressure must be higher than diastolic pressure")
        return self


def _person_fields() -> dict[str, Any]:
    """One validated field per model input, generated from the feature registry."""
    fields: dict[str, Any] = {}
    for name in CLINIC_FEATURES:
        spec = FEATURES[name]
        kind: Any
        if spec.limits:
            low, high = spec.limits
            description = f"{spec.label}, {spec.unit}"
            kind = Annotated[float, Field(ge=low, le=high, allow_inf_nan=False)]
        else:
            description = spec.label
            kind = Literal[spec.levels]
        required = name in REQUIRED
        fields[name] = (
            kind if required else kind | None,
            Field(... if required else None, description=description),
        )
    return fields


Person = create_model("Person", __base__=_PersonBase, **_person_fields())


class Contribution(BaseModel):
    feature: str
    label: str
    log_odds: float
    odds_ratio: float
    answered: bool


class Assessment(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    risk: float
    threshold: float
    flagged: bool
    average_risk: float
    contributions: list[Contribution]
    notes: list[str]
    model_version: str


def _service(request: Request) -> RiskService:
    service = request.app.state.service
    if service is None:
        raise HTTPException(503, request.app.state.problem)
    return service


def create_app(
    model_path: Path = MODEL_PATH, report_path: Path = REPORT_PATH, static_dir: Path = STATIC_DIR
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.service, app.state.problem = None, ""
        try:
            app.state.service = RiskService.load(model_path)
        except ModelUnavailableError as error:
            app.state.problem = str(error)
        yield

    app = FastAPI(
        title="CKD Explainable AI",
        version=__version__,
        description="Research model. Not a diagnostic tool.",
        lifespan=lifespan,
    )

    app.add_middleware(GZipMiddleware, minimum_size=1024)

    @app.middleware("http")
    async def headers(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        # Answers about a person must not be kept. The page is checked for a newer build.
        private = request.method == "POST"
        response.headers["Cache-Control"] = "no-store" if private else "no-cache"
        if request.url.path in ("/", "/index.html"):
            response.headers["Content-Security-Policy"] = PAGE_POLICY
        return response

    @app.exception_handler(RequestValidationError)
    async def refuse(_: Request, error: RequestValidationError) -> JSONResponse:
        """Say what is wrong without echoing the answers. NaN could not be echoed at all."""
        problems = [{key: e[key] for key in ("type", "loc", "msg")} for e in error.errors()]
        return JSONResponse({"detail": problems}, status_code=422)

    @app.get("/api/v1/health")
    def health(request: Request, response: Response) -> dict[str, Any]:
        ready = request.app.state.service is not None
        if not ready:  # load balancers look at the code, not the body
            response.status_code = 503
        return {"status": "ok" if ready else "degraded", "detail": request.app.state.problem}

    @app.get("/api/v1/report", response_class=FileResponse)
    def report() -> FileResponse:
        if not report_path.exists():
            raise HTTPException(503, "No report found. Run `ckd-xai train`.")
        return FileResponse(report_path, media_type="application/json")

    @app.post("/api/v1/assess", response_model=Assessment)
    def assess(
        person: Person,  # type: ignore[valid-type]
        service: Annotated[RiskService, Depends(_service)],
    ) -> dict[str, Any]:
        return service.assess(person.model_dump())  # type: ignore[attr-defined]

    if (static_dir / "index.html").exists():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="dashboard")
    return app
