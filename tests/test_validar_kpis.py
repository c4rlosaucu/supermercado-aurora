"""El script de validación manual de KPI debe coincidir con el servicio en distintos filtros."""
import pytest

from scripts.validar_kpis import validar


def test_los_7_kpi_coinciden_en_el_periodo_de_demostracion(base, capsys):
    assert validar() is True
    salida = capsys.readouterr().out
    assert salida.count("COINCIDE") == 7 and "DIFERENTE" not in salida


@pytest.mark.parametrize("sucursal", [1, 2, 3])
def test_coinciden_por_sucursal(base, sucursal):
    assert validar(sucursal=sucursal) is True


def test_coinciden_en_un_periodo_corto(base):
    assert validar("2026-10-01", "2026-10-15") is True
