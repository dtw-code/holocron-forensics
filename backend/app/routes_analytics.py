from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException

from . import analytics, schemas

CacheLoader = Callable[[str], tuple[list[dict], list[dict], dict]]


def create_router(load_chains_and_meta: CacheLoader) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["analytics"])

    def load_handle(handle: str):
        try:
            return load_chains_and_meta(handle)
        except KeyError:
            raise HTTPException(status_code=404, detail="not ingested") from None

    @router.get("/recurring/{handle}", response_model=schemas.RecurringResponse)
    def recurring(data=Depends(load_handle)):
        return analytics.build_recurring(*data)

    @router.get("/contests/{handle}", response_model=schemas.ContestsResponse)
    def contests(data=Depends(load_handle)):
        return analytics.build_contests(*data)

    @router.get("/difficulty/{handle}", response_model=schemas.DifficultyResponse)
    def difficulty(data=Depends(load_handle)):
        return analytics.build_difficulty(*data)

    @router.get("/timepressure/{handle}", response_model=schemas.TimePressureResponse)
    def timepressure(data=Depends(load_handle)):
        return analytics.build_timepressure(*data)

    @router.get("/longitudinal/{handle}", response_model=schemas.LongitudinalResponse)
    def longitudinal(data=Depends(load_handle)):
        return analytics.build_longitudinal(*data)

    @router.get("/report/{handle}", response_model=schemas.ReportResponse)
    def report(data=Depends(load_handle)):
        return analytics.build_report(*data)

    return router


def __getattr__(name: str):
    if name != "router":
        raise AttributeError(name)
    # main.py catches ImportError and keeps the C0 stubs until P1's store lands.
    from .store import load_chains_and_meta

    return create_router(load_chains_and_meta)
