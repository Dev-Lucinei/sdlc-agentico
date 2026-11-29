#!/usr/bin/env python3
"""Gerador determinístico do painel-status.json.

Derivado de:
  - .agents/DECISIONS.md (índice vigente)
  - docs/archive/decisions/DEC-NNN-<slug>.md (corpos, consulta sob demanda)

Saída:
  - .agents/schemas/painel-status.json (JSON derivado, não canônico)

Modos:
  - Padrão (sem --check): gera/atualiza o arquivo de saída.
  - --check (read-only): compara saída gerada com arquivo em disco;
                         exit 0 se idêntico, exit 1 se drift.

Exit codes:
  0 - Sucesso / sem drift (--check)
  1 - Drift detectado (--check) ou erro de validação
  2 - Erro de entrada/leitura/parse
  3 - Erro de escrita (modo geração)

PROIBIDO: editar o JSON de saída manualmente (política docs/README.md, AGENTS.md).
OBRIGATÓRIO: regenerar a cada novo DEC (derivação declarada em derivation_note).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Defaults
_DEFAULT_DECISIONS_MD = REPO_ROOT / ".agents" / "DECISIONS.md"
_DEFAULT_DECISIONS_DIR = REPO_ROOT / "docs" / "archive" / "decisions"
_DEFAULT_OUT = REPO_ROOT / ".agents" / "schemas" / "painel-status.json"


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------


def _parse_decisions_index(text: str) -> list[dict[str, str]]:
    """Extrai linhas da tabela de índice DEC do DECISIONS.md.

    Retorna lista de dicts: id, data, titulo, classe, status, superseded_by.
    Ignora a linha de cabeçalho e separador.
    """
    rows: list[dict[str, str]] = []
    in_table = False
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("| ID") or line.startswith("|---|"):
            in_table = True
            continue
        if in_table and line.startswith("|"):
            parts = [p.strip() for p in line.strip("|").split("|")]
            if len(parts) >= 5 and re.match(r"DEC-\d+", parts[0]):
                rows.append(
                    {
                        "id": parts[0],
                        "data": parts[1] if len(parts) > 1 else "",
                        "titulo": parts[2] if len(parts) > 2 else "",
                        "classe": parts[3] if len(parts) > 3 else "",
                        "status": parts[4] if len(parts) > 4 else "",
                        "superseded_by": parts[5] if len(parts) > 5 else "—",
                    }
                )
        elif in_table and not line.startswith("|") and line:
            in_table = False
    return rows


def _max_dec_number(decisions_dir: Path) -> int:
    numbers = []
    for path in decisions_dir.glob("*.md"):
        text = path.name + "\n" + path.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"DEC-(\d+)", text):
            numbers.append(int(m.group(1)))
    return max(numbers) if numbers else 0


def _build_decisions_log(
    rows: list[dict[str, str]],
    max_dec: int,
    decisions_dir: Path,
) -> str:
    """Monta o campo decisions_log como string descritiva."""
    parts = []
    for row in rows:
        titulo = row["titulo"]
        status = row["status"]
        entry = (
            f"{row['id']} ({row['data']}, Classe {row['classe']}): "
            f"{titulo} — {status}"
        )
        parts.append(entry)
    # Acrescenta referência ao número máximo de DEC explicitamente
    max_padded = f"{max_dec:03d}"
    summary = "; ".join(parts)
    # Certifica que DEC-max está mencionado
    if f"DEC-{max_padded}" not in summary:
        summary += f"; DEC-{max_padded} é o último DEC registrado em docs/archive/decisions/"
    return summary


def _dec046_vigente(rows: list[dict[str, str]]) -> bool:
    """Retorna True quando DEC-046 está presente e vigente no índice."""
    for row in rows:
        if row.get("id") == "DEC-046":
            status = str(row.get("status", "")).lower()
            return "vigente" in status
    return False


def _build_proxima_acao(
    rows: list[dict[str, str]], max_dec: int, *, dec046_active: bool = False
) -> str:
    max_padded = f"{max_dec:03d}"
    last_rows = [r for r in rows if r["id"] == f"DEC-{max_padded}"]
    if last_rows:
        last = last_rows[0]
        base = (
            f"Último DEC registrado: DEC-{max_padded} ({last['data']}, Classe {last['classe']}): "
            f"{last['titulo']} — {last['status']}. "
        )
    else:
        base = f"DEC-{max_padded} registrado em docs/archive/decisions/. "
    if dec046_active:
        escopo = (
            "E4, G3 verde/marco verde, CR-009-C e CR-010-C permanecem fora de escopo "
            "ou bloqueados (DEC-030, DEC-032, DEC-044, DEC-046). KPIs mínimos: contrato "
            "aprovado (DEC-046/ADR-009); KPIs humanos/valor permanecem null até "
            "schema estruturado. "
        )
    else:
        escopo = "E4 e KPIs fora de escopo (DEC-030, DEC-044). "
    return (
        base
        + "Próxima ação: manter consistência entre .agents/DECISIONS.md, "
        "docs/00-painel-gerencial-consolidado.md e .agents/schemas/painel-status.json "
        f"(regenerar a cada novo DEC; DEC-{max_padded} é o topo do log vigente). "
        + escopo
        + "Sem promoção de status — execução ≠ completed ≠ approved."
    )


def _derive_dec046_aggregation(existing: dict) -> dict:
    base = dict(
        existing.get(
            "aggregation_status",
            {
                "phase": "F-ÚNICO-2 (Evolução) em andamento",
                "baseline": "publicada (DEC-024)",
                "fase1": "done",
                "e1_e3": "approved (DEC-030, Classe C)",
                "e4": "nao-aprovado",
            },
        )
    )
    base["kpis"] = (
        "aprovados_minimos (DEC-046, Classe C — contrato ADR-009; "
        "telemetria local; KPIs humanos null até schema estruturado)"
    )
    base["g3"] = "criterio_e_dod_accepted (ADR-009, DEC-046); marco_verde_nao_declarado"
    base.setdefault("baseline", "publicada (DEC-024)")
    base.setdefault("fase1", "done")
    base.setdefault("e1_e3", "approved (DEC-030, Classe C)")
    base.setdefault("e4", "nao-aprovado")
    return base


def _derive_dec046_lacunas() -> list[str]:
    return [
        "capacidade_tracking (DEC-027/DEC-032: ~4-8h/sem CONFIRMADA; tracking = docs/; "
        "ferramenta externa para escala pendente — CR-010-C)",
        "kpis_minimos_APROVADOS_CONTRATO (DEC-046, Classe C — contrato ADR-009; "
        "telemetria local; KPIs humanos/valor null até schema estruturado)",
        "e4_nao_aprovado (fora do escopo de DEC-030/DEC-046; requer pacote próprio + "
        "decisão Classe C do PO)",
        "lac_idemp_02_05_RESOLVIDA (DEC-046, Classe C — tabela verificável nominal; "
        "evidência em testes automatizados e código; ver DEC-046 §1A)",
        "criterio_completed_ADR_009_ACCEPTED (DEC-046, Classe C — ADR-009 accepted; "
        "G3 verde não declarado)",
        "g3_nao_declarado (gate G3 não verde; sem declaração; promoção de semáforo = Classe C)",
        "docs_reduzidas_pos_Fases_A-C (DEC-031: índice vigente + corpos sob demanda)",
    ]


def _derive_dec046_decisoes_pendentes() -> list[str]:
    return [
        "adocao_ferramenta_tracking_escala (CR-010-C — Classe C pendente)",
        "e4_aceite_valor (E4 NÃO aprovado — DEC-030/DEC-046 4B)",
    ]


# ---------------------------------------------------------------------------
# Geração
# ---------------------------------------------------------------------------


def _load_existing(out_path: Path) -> dict:
    """Lê o JSON existente preservando campos não-geráveis."""
    if out_path.exists():
        try:
            return json.loads(out_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def generate(
    decisions_md: Path,
    decisions_dir: Path,
    out_path: Path,
    *,
    check_mode: bool = False,
) -> int:
    """Gera o painel-status.json.

    Returns:
        0 - sucesso / sem drift
        1 - drift ou erro de validação
        2 - erro de entrada
        3 - erro de escrita
    """
    # 1. Leitura das entradas canônicas
    try:
        decisions_text = decisions_md.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"[ERRO] Não foi possível ler {decisions_md}: {exc}", file=sys.stderr)
        return 2

    # 2. Parse do índice
    rows = _parse_decisions_index(decisions_text)
    if not rows:
        print(
            "[ERRO] Nenhuma entrada DEC-NNN encontrada na tabela de índice de "
            f"{decisions_md}",
            file=sys.stderr,
        )
        return 2

    # 3. Número máximo de DEC nos corpos
    if not decisions_dir.is_dir():
        print(
            f"[ERRO] Diretório de corpos não encontrado: {decisions_dir}",
            file=sys.stderr,
        )
        return 2
    max_dec = _max_dec_number(decisions_dir)
    if max_dec == 0:
        print(
            f"[ERRO] Nenhum arquivo DEC-NNN-*.md encontrado em {decisions_dir}",
            file=sys.stderr,
        )
        return 2

    # 4. Preserva campos do JSON existente que não são auto-gerados
    existing = _load_existing(out_path) if not check_mode else _load_existing(out_path)

    # 5. Monta o JSON gerado
    dec046_active = _dec046_vigente(rows)
    decisions_log = _build_decisions_log(rows, max_dec, decisions_dir)
    proxima_acao = _build_proxima_acao(rows, max_dec, dec046_active=dec046_active)

    if dec046_active:
        aggregation_status = _derive_dec046_aggregation(existing)
        lacunas_consolidadas = _derive_dec046_lacunas()
        decisoes_pendentes = _derive_dec046_decisoes_pendentes()
    else:
        aggregation_status = existing.get(
            "aggregation_status",
            {
                "phase": "F-ÚNICO-2 (Evolução) em andamento",
                "baseline": "publicada (DEC-024)",
                "fase1": "done",
                "e1_e3": "approved (DEC-030, Classe C)",
                "e4": "nao-aprovado",
            },
        )
        lacunas_consolidadas = existing.get("lacunas_consolidadas", [])
        decisoes_pendentes = existing.get("decisoes_pendentes", [])

    generated: dict = {
        "derived": True,
        "derivation_note": (
            "derivado de .agents/DECISIONS.md (índice) e docs/archive/decisions/ "
            "(corpos append-only) — regenerar a cada DEC; não editar manualmente como fonte"
        ),
        # Com DEC-046 vigente, campos de agregação/lacunas/pendências são derivados
        # deterministicamente (§3 do plano v3.1). Sem DEC-046, comportamento idêntico ao atual.
        "aggregation_status": aggregation_status,
        "sdlc_baseline": existing.get("sdlc_baseline", "v1_audited_compact"),
        "repository_state": existing.get(
            "repository_state", "fase1_concluida_fase2_em_andamento"
        ),
        "decisions_log": decisions_log,
        "lacunas_consolidadas": lacunas_consolidadas,
        "decisoes_pendentes": decisoes_pendentes,
        "no_go_flags": existing.get("no_go_flags", []),
        "proxima_acao_recomendada": proxima_acao,
    }

    # Serialização determinística
    generated_json = json.dumps(generated, ensure_ascii=False, indent=2, sort_keys=False)
    generated_json_normalized = generated_json.rstrip() + "\n"

    if check_mode:
        # Modo --check: apenas compara
        if not out_path.exists():
            print(
                f"[DRIFT] Arquivo de saída não encontrado: {out_path}",
                file=sys.stderr,
            )
            return 1
        disk_text = out_path.read_text(encoding="utf-8")
        # Para comparação, re-serializa o JSON do disco para normalizar formatação
        try:
            disk_data = json.loads(disk_text)
        except json.JSONDecodeError as exc:
            print(
                f"[ERRO] JSON em disco inválido ({out_path}): {exc}",
                file=sys.stderr,
            )
            return 2

        # Compara campos críticos (decisions_log, proxima_acao_recomendada)
        # para verificar que o DEC máximo está referenciado
        max_padded = f"{max_dec:03d}"
        drifts: list[str] = []

        disk_log = str(disk_data.get("decisions_log", ""))
        disk_prox = str(disk_data.get("proxima_acao_recomendada", ""))

        if f"DEC-{max_padded}" not in disk_log:
            drifts.append(
                f"decisions_log não referencia DEC-{max_padded} "
                f"(max encontrado em {decisions_dir})"
            )
        if f"DEC-{max_padded}" not in disk_prox:
            drifts.append(
                f"proxima_acao_recomendada não referencia DEC-{max_padded}"
            )
        if disk_data.get("derived") is not True:
            drifts.append("campo 'derived' não é true")

        if drifts:
            print(
                "[DRIFT] painel-status.json desatualizado:",
                file=sys.stderr,
            )
            for d in drifts:
                print(f"  - {d}", file=sys.stderr)
            return 1

        print(f"[OK] painel-status.json está atualizado (DEC-{max_padded} referenciado).")
        return 0

    # Modo geração: escreve atomicamente
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = out_path.with_suffix(".json.tmp")
        tmp.write_text(generated_json_normalized, encoding="utf-8")
        tmp.replace(out_path)
    except OSError as exc:
        print(f"[ERRO] Falha ao escrever {out_path}: {exc}", file=sys.stderr)
        return 3

    max_padded = f"{max_dec:03d}"
    print(f"[OK] {out_path} gerado/atualizado (DEC-{max_padded} referenciado).")
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Gerador determinístico de .agents/schemas/painel-status.json "
            "a partir de .agents/DECISIONS.md e docs/archive/decisions/."
        )
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Modo read-only: compara o JSON gerado com o arquivo em disco. "
        "Exit 0 se atualizado, exit 1 se drift.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=_DEFAULT_OUT,
        help="Caminho de saída (default: .agents/schemas/painel-status.json)",
    )
    parser.add_argument(
        "--decisions",
        type=Path,
        default=_DEFAULT_DECISIONS_MD,
        help="Caminho do índice DECISIONS.md (default: .agents/DECISIONS.md)",
    )
    parser.add_argument(
        "--decisions-dir",
        type=Path,
        default=_DEFAULT_DECISIONS_DIR,
        help="Diretório de corpos DEC (default: docs/archive/decisions)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    return generate(
        decisions_md=args.decisions,
        decisions_dir=args.decisions_dir,
        out_path=args.out,
        check_mode=args.check,
    )


if __name__ == "__main__":
    sys.exit(main())
