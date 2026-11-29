"""Testes do gerador determinístico de painel-status.json.

Cobre:
- Determinismo: mesmas entradas => saída idêntica.
- Geração: produz JSON válido com campos obrigatórios.
- Modo --check: detecta drift corretamente.
- CLI: argumentos e exit codes.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "tools"))

import generate_painel_status as gps  # noqa: E402

DECISIONS_MD = REPO_ROOT / ".agents" / "DECISIONS.md"
DECISIONS_DIR = REPO_ROOT / "docs" / "archive" / "decisions"
PAINEL_JSON = REPO_ROOT / ".agents" / "schemas" / "painel-status.json"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def tmp_out(tmp_path: Path) -> Path:
    return tmp_path / "painel-status.json"


@pytest.fixture()
def valid_decisions_md(tmp_path: Path) -> Path:
    """Cria um DECISIONS.md mínimo e válido."""
    content = """\
---
title: "DECISIONS test"
---

## Índice (DEC-001…DEC-003)

| ID | Data | Título | Classe | Status | superseded_by |
|---|---|---|---|---|---|
| DEC-001 | 2026-01-01 | Decisão um | C | vigente | — |
| DEC-002 | 2026-01-02 | Decisão dois | C | vigente | — |
| DEC-003 | 2026-01-03 | Decisão três | C | vigente | — |
"""
    p = tmp_path / "DECISIONS.md"
    p.write_text(content, encoding="utf-8")
    return p


@pytest.fixture()
def valid_decisions_dir(tmp_path: Path) -> Path:
    """Cria diretório com 3 corpos DEC mínimos."""
    d = tmp_path / "decisions"
    d.mkdir()
    for i in range(1, 4):
        (d / f"DEC-{i:03d}-slug-{i}.md").write_text(
            f"# DEC-{i:03d}\n\nCorpo da decisão {i}.\n",
            encoding="utf-8",
        )
    return d


# ---------------------------------------------------------------------------
# _parse_decisions_index
# ---------------------------------------------------------------------------


def test_parse_decisions_index_extrai_linhas(valid_decisions_md: Path) -> None:
    text = valid_decisions_md.read_text(encoding="utf-8")
    rows = gps._parse_decisions_index(text)
    assert len(rows) == 3
    assert rows[0]["id"] == "DEC-001"
    assert rows[2]["id"] == "DEC-003"
    assert rows[0]["titulo"] == "Decisão um"


def test_parse_decisions_index_vazio() -> None:
    rows = gps._parse_decisions_index("# Sem tabela\n\nTexto qualquer.\n")
    assert rows == []


def test_parse_decisions_index_real() -> None:
    """Verifica que o DECISIONS.md real parseia corretamente."""
    if not DECISIONS_MD.exists():
        pytest.skip("DECISIONS.md não encontrado")
    text = DECISIONS_MD.read_text(encoding="utf-8")
    rows = gps._parse_decisions_index(text)
    assert len(rows) >= 1
    ids = [r["id"] for r in rows]
    assert any(re.match(r"DEC-\d+", id_) for id_ in ids)


# ---------------------------------------------------------------------------
# _max_dec_number
# ---------------------------------------------------------------------------


def test_max_dec_number_retorna_maximo(valid_decisions_dir: Path) -> None:
    assert gps._max_dec_number(valid_decisions_dir) == 3


def test_max_dec_number_diretorio_vazio(tmp_path: Path) -> None:
    d = tmp_path / "empty"
    d.mkdir()
    assert gps._max_dec_number(d) == 0


def test_max_dec_number_real() -> None:
    if not DECISIONS_DIR.exists():
        pytest.skip("Diretório docs/archive/decisions não encontrado")
    num = gps._max_dec_number(DECISIONS_DIR)
    assert num >= 1


# ---------------------------------------------------------------------------
# generate — modo escrita
# ---------------------------------------------------------------------------


def test_generate_cria_arquivo(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    rc = gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=False,
    )
    assert rc == 0
    assert tmp_out.exists()
    data = json.loads(tmp_out.read_text(encoding="utf-8"))
    assert data["derived"] is True


def test_generate_campos_obrigatorios(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=False,
    )
    data = json.loads(tmp_out.read_text(encoding="utf-8"))
    for campo in (
        "derived",
        "derivation_note",
        "aggregation_status",
        "decisions_log",
        "lacunas_consolidadas",
        "decisoes_pendentes",
        "no_go_flags",
        "proxima_acao_recomendada",
    ):
        assert campo in data, f"campo obrigatório ausente: {campo}"


def test_generate_referencia_dec_max(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=False,
    )
    data = json.loads(tmp_out.read_text(encoding="utf-8"))
    assert "DEC-003" in data["decisions_log"]
    assert "DEC-003" in data["proxima_acao_recomendada"]


def test_generate_determinismo(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
    tmp_path: Path,
) -> None:
    out2 = tmp_path / "painel2.json"
    gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=False,
    )
    gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=out2,
        check_mode=False,
    )
    assert tmp_out.read_text(encoding="utf-8") == out2.read_text(encoding="utf-8")


def test_generate_erro_entrada_ausente(tmp_out: Path, tmp_path: Path) -> None:
    rc = gps.generate(
        decisions_md=tmp_path / "nao-existe.md",
        decisions_dir=tmp_path / "nao-existe",
        out_path=tmp_out,
        check_mode=False,
    )
    assert rc == 2


def test_generate_erro_sem_entradas_dec(
    valid_decisions_dir: Path, tmp_out: Path, tmp_path: Path
) -> None:
    empty_md = tmp_path / "empty.md"
    empty_md.write_text("# Sem tabela\n", encoding="utf-8")
    rc = gps.generate(
        decisions_md=empty_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=False,
    )
    assert rc == 2


def test_generate_erro_diretorio_ausente(
    valid_decisions_md: Path, tmp_out: Path, tmp_path: Path
) -> None:
    rc = gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=tmp_path / "nao-existe-dir",
        out_path=tmp_out,
        check_mode=False,
    )
    assert rc == 2


# ---------------------------------------------------------------------------
# generate — modo --check
# ---------------------------------------------------------------------------


def test_check_sem_drift(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    # Gera primeiro
    gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=False,
    )
    # Check deve retornar 0
    rc = gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=True,
    )
    assert rc == 0


def test_check_detecta_drift_dec_max_ausente(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    # Coloca JSON sem referência ao DEC-003
    tmp_out.write_text(
        json.dumps(
            {
                "derived": True,
                "derivation_note": "teste",
                "decisions_log": "DEC-001; DEC-002",
                "proxima_acao_recomendada": "DEC-001 e DEC-002 somente",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    rc = gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=True,
    )
    assert rc == 1


def test_check_arquivo_ausente(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    # tmp_out não existe
    rc = gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=True,
    )
    assert rc == 1


def test_check_derived_false_detecta_drift(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    tmp_out.write_text(
        json.dumps(
            {
                "derived": False,
                "derivation_note": "manual",
                "decisions_log": "DEC-003",
                "proxima_acao_recomendada": "DEC-003 ok",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    rc = gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=True,
    )
    assert rc == 1


# ---------------------------------------------------------------------------
# CLI via main()
# ---------------------------------------------------------------------------


def test_main_gera_arquivo(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    rc = gps.main(
        [
            "--out", str(tmp_out),
            "--decisions", str(valid_decisions_md),
            "--decisions-dir", str(valid_decisions_dir),
        ]
    )
    assert rc == 0
    assert tmp_out.exists()


def test_main_check_sem_drift(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    gps.main(
        [
            "--out", str(tmp_out),
            "--decisions", str(valid_decisions_md),
            "--decisions-dir", str(valid_decisions_dir),
        ]
    )
    rc = gps.main(
        [
            "--check",
            "--out", str(tmp_out),
            "--decisions", str(valid_decisions_md),
            "--decisions-dir", str(valid_decisions_dir),
        ]
    )
    assert rc == 0


def test_main_check_com_drift(
    valid_decisions_md: Path,
    valid_decisions_dir: Path,
    tmp_out: Path,
) -> None:
    tmp_out.write_text(
        json.dumps({"derived": True, "decisions_log": "DEC-001", "proxima_acao_recomendada": ""}),
        encoding="utf-8",
    )
    rc = gps.main(
        [
            "--check",
            "--out", str(tmp_out),
            "--decisions", str(valid_decisions_md),
            "--decisions-dir", str(valid_decisions_dir),
        ]
    )
    assert rc == 1


# ---------------------------------------------------------------------------
# Integração com o repo real
# ---------------------------------------------------------------------------


def test_real_generate_check_passaria_apos_geracao(tmp_path: Path) -> None:
    """Gera o JSON para uma cópia temp do repo e verifica --check."""
    if not DECISIONS_MD.exists() or not DECISIONS_DIR.exists():
        pytest.skip("Repo real não acessível")
    out = tmp_path / "painel-status.json"
    # Pré-popula com o JSON real para preservar campos existentes
    if PAINEL_JSON.exists():
        shutil.copy(PAINEL_JSON, out)
    rc_gen = gps.generate(
        decisions_md=DECISIONS_MD,
        decisions_dir=DECISIONS_DIR,
        out_path=out,
        check_mode=False,
    )
    assert rc_gen == 0
    rc_check = gps.generate(
        decisions_md=DECISIONS_MD,
        decisions_dir=DECISIONS_DIR,
        out_path=out,
        check_mode=True,
    )
    assert rc_check == 0


# ---------------------------------------------------------------------------
# Import necessário para test_parse_decisions_index_real
# ---------------------------------------------------------------------------
import re  # noqa: E402

# ---------------------------------------------------------------------------
# DEC-046 derivação determinística (plano v3.1)
# ---------------------------------------------------------------------------


def _dec046_rows() -> list[dict[str, str]]:
    return [
        {
            "id": "DEC-001",
            "data": "2026-01-01",
            "titulo": "Decisão um",
            "classe": "C",
            "status": "vigente",
            "superseded_by": "—",
        },
        {
            "id": "DEC-046",
            "data": "2026-11-29",
            "titulo": "Desbloqueio Trilha C",
            "classe": "C",
            "status": "vigente (Classe C)",
            "superseded_by": "—",
        },
    ]


def _write_dec046_fixture(tmp_path: Path) -> tuple[Path, Path]:
    md = tmp_path / "DECISIONS.md"
    md.write_text(
        """---
title: DECISIONS test
---
## Índice (DEC-001…DEC-046)

| ID | Data | Título | Classe | Status | superseded_by |
|---|---|---|---|---|---|
| DEC-001 | 2026-01-01 | Decisão um | C | vigente | — |
| DEC-046 | 2026-11-29 | Desbloqueio Trilha C | C | vigente (Classe C) | — |
""",
        encoding="utf-8",
    )
    d = tmp_path / "decisions"
    d.mkdir()
    for i in (1, 46):
        (d / f"DEC-{i:03d}-slug.md").write_text(f"# DEC-{i:03d}\n", encoding="utf-8")
    return md, d


def test_sem_dec046_comportamento_atual(
    valid_decisions_md: Path, valid_decisions_dir: Path, tmp_out: Path
) -> None:
    """Caso 138: sem DEC-046, aggregation_status/lacunas/decisoes_pendentes idênticos ao atual."""
    rc = gps.generate(
        decisions_md=valid_decisions_md,
        decisions_dir=valid_decisions_dir,
        out_path=tmp_out,
        check_mode=False,
    )
    assert rc == 0
    data = json.loads(tmp_out.read_text(encoding="utf-8"))
    assert data["aggregation_status"] == {
        "phase": "F-ÚNICO-2 (Evolução) em andamento",
        "baseline": "publicada (DEC-024)",
        "fase1": "done",
        "e1_e3": "approved (DEC-030, Classe C)",
        "e4": "nao-aprovado",
    }
    assert data["lacunas_consolidadas"] == []
    assert data["decisoes_pendentes"] == []


def test_com_dec046_derivacao_deterministica(tmp_path: Path) -> None:
    """Caso 139: com DEC-046 vigente, deriva campos conforme plano §3."""
    md, d = _write_dec046_fixture(tmp_path)
    out = tmp_path / "painel-status.json"
    rc = gps.generate(decisions_md=md, decisions_dir=d, out_path=out, check_mode=False)
    assert rc == 0
    data = json.loads(out.read_text(encoding="utf-8"))

    assert data["aggregation_status"]["kpis"] == (
        "aprovados_minimos (DEC-046, Classe C — contrato ADR-009; "
        "telemetria local; KPIs humanos null até schema estruturado)"
    )
    assert data["aggregation_status"]["g3"] == (
        "criterio_e_dod_accepted (ADR-009, DEC-046); marco_verde_nao_declarado"
    )
    lacunas = data["lacunas_consolidadas"]
    assert any("lac_idemp_02_05_RESOLVIDA (DEC-046" in x for x in lacunas)
    assert any("kpis_minimos_APROVADOS_CONTRATO (DEC-046" in x for x in lacunas)
    assert any("criterio_completed_ADR_009_ACCEPTED (DEC-046" in x for x in lacunas)
    assert any("e4_nao_aprovado" in x for x in lacunas)
    assert any("g3_nao_declarado" in x for x in lacunas)
    assert any("capacidade_tracking" in x and "CR-010-C" in x for x in lacunas)

    pendentes = data["decisoes_pendentes"]
    assert "adocao_ferramenta_tracking_escala (CR-010-C — Classe C pendente)" in pendentes
    assert "e4_aceite_valor (E4 NÃO aprovado — DEC-030/DEC-046 4B)" in pendentes
    assert not any("kpis_instrumentaveis" in x for x in pendentes)
    assert not any("lac_idemp_02_05" in x and "RESOLVIDA" not in x for x in pendentes)
    assert not any("promocao_criterio_completed_draft" in x for x in pendentes)


def test_com_dec046_retrocompat_json_existente(tmp_path: Path) -> None:
    """Caso 140: JSON existente sem campos novos não quebra; --check após regeneração."""
    md, d = _write_dec046_fixture(tmp_path)
    out = tmp_path / "painel-status.json"
    # JSON legado sem campos novos de DEC-046
    out.write_text(
        json.dumps(
            {
                "derived": True,
                "derivation_note": "old",
                "aggregation_status": {"phase": "old"},
                "decisions_log": "DEC-046",
                "lacunas_consolidadas": ["old"],
                "decisoes_pendentes": ["old"],
                "no_go_flags": [],
                "proxima_acao_recomendada": "DEC-046",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    rc = gps.generate(decisions_md=md, decisions_dir=d, out_path=out, check_mode=False)
    assert rc == 0
    rc_check = gps.generate(decisions_md=md, decisions_dir=d, out_path=out, check_mode=True)
    assert rc_check == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["aggregation_status"]["kpis"].startswith("aprovados_minimos (DEC-046")
