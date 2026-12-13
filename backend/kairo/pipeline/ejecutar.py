"""Punto de entrada del pipeline: ``python -m kairo.pipeline.ejecutar``.

Por defecto consume las APIs simuladas en proceso (mismas rutas y formatos HTTP,
sin abrir puertos). Con ``KAIRO_MOCK_BASE_URL=http://localhost:8000/mock`` las
consume por la red, como lo haría contra los sistemas reales.
"""

from __future__ import annotations

import logging
import sys

from kairo import config
from kairo.pipeline.pasos import ContextoPipeline, Pipeline, pasos_estandar


def crear_cliente():
    if config.MOCK_BASE_URL:
        import httpx

        return httpx.Client(base_url=config.MOCK_BASE_URL, timeout=30)
    from fastapi.testclient import TestClient

    sys.path.insert(0, str(config.ROOT / "mock-apis"))
    from kairo_mock.app import create_mock_app, reset_cache

    reset_cache()
    return TestClient(create_mock_app())


def ejecutar_pipeline(exportar: bool = True) -> ContextoPipeline:
    ctx = ContextoPipeline(cliente=crear_cliente(), ruta_almacen=config.WAREHOUSE_PATH)
    Pipeline(pasos_estandar()).ejecutar(ctx)
    if exportar:
        from kairo.export.exportar import exportar_todo

        exportar_todo(config.WAREHOUSE_PATH)
    return ctx


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    ctx = ejecutar_pipeline()
    print("\nReporte de calidad por fuente:")
    for fila in ctx.reporte.resumen():
        print(f"  {fila['fuente']:<24} leídos={fila['leidos']:<5} cargados={fila['cargados']:<5} corregidos={fila['corregidos']:<4} "
              f"imputados={fila['imputados']:<4} descartados={fila['descartados']:<4} no_mapeados={fila['no_mapeados']}")
    print(f"\nAlmacén: {config.WAREHOUSE_PATH}")


if __name__ == "__main__":
    main()
