import json
import os
from typing import Any, Dict, List

import requests
import streamlit as st


st.set_page_config(
    page_title="Localization ML Console",
    page_icon="ID",
    layout="wide",
)


DOC_TYPES = [
    "omang",
    "passport",
    "utility_bill",
    "bank_statement",
    "contract",
    "other",
]

REVIEW_STATUS = ["pending", "approved", "rejected"]


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
            :root {
                --bg: #ecece8;
                --panel: #f8f8f5;
                --line: #d8d8d2;
                --ink: #171717;
                --muted: #686868;
                --pill: #f2f2ee;
                --ok: #0a0a0a;
            }

            .stApp {
                background: radial-gradient(circle at top left, #f0f0ec 0%, #e6e6e2 48%, #e2e2de 100%);
                color: var(--ink);
            }

            .block-container {
                padding-top: 1.2rem;
                padding-bottom: 2rem;
                max-width: 1280px;
            }

            .shell {
                background: var(--panel);
                border: 1px solid var(--line);
                border-radius: 22px;
                padding: 1rem 1.2rem;
                box-shadow: 0 8px 26px rgba(0, 0, 0, 0.06);
            }

            .topbar {
                display: flex;
                justify-content: space-between;
                align-items: center;
                border-bottom: 1px solid var(--line);
                padding-bottom: 0.8rem;
                margin-bottom: 1.1rem;
                gap: 1rem;
                flex-wrap: wrap;
            }

            .brand {
                display: inline-flex;
                align-items: center;
                gap: 0.5rem;
                font-weight: 650;
                letter-spacing: 0.02em;
            }

            .dot {
                width: 20px;
                height: 20px;
                border-radius: 999px;
                background: var(--ink);
                display: inline-block;
            }

            .pills {
                display: flex;
                gap: 0.5rem;
                flex-wrap: wrap;
            }

            .pill {
                border: 1px solid var(--line);
                border-radius: 999px;
                padding: 0.3rem 0.8rem;
                font-size: 0.78rem;
                color: var(--muted);
                background: var(--pill);
            }

            .pill.active {
                color: #fff;
                background: var(--ink);
                border-color: var(--ink);
            }

            .card {
                border: 1px solid var(--line);
                border-radius: 16px;
                padding: 0.8rem 0.95rem;
                background: #ffffff;
                margin-bottom: 0.9rem;
            }

            .kpi-label {
                font-size: 0.75rem;
                letter-spacing: 0.02em;
                color: var(--muted);
                margin-bottom: 0.2rem;
            }

            .kpi-value {
                font-size: 1.28rem;
                font-weight: 700;
                color: var(--ink);
            }

            .section-title {
                font-size: 1.5rem;
                font-weight: 720;
                margin-bottom: 0.15rem;
                color: var(--ink);
            }

            .section-sub {
                color: var(--muted);
                font-size: 0.9rem;
                margin-bottom: 1rem;
            }

            .status-dot {
                width: 8px;
                height: 8px;
                border-radius: 999px;
                background: var(--ok);
                display: inline-block;
                margin-right: 0.35rem;
            }

            .status-line {
                font-size: 0.82rem;
                color: var(--muted);
                margin-bottom: 1rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _init_state() -> None:
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "history" not in st.session_state:
        st.session_state.history = []
    if "runs" not in st.session_state:
        st.session_state.runs = []


def _extract_entities_rows(entities: Dict[str, List[str]]) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for entity_type, values in entities.items():
        for value in values:
            rows.append({"entity": entity_type, "value": value})
    return rows


def _build_review_rows(entities: Dict[str, List[str]]) -> List[Dict[str, str]]:
    rows = []
    for row in _extract_entities_rows(entities):
        rows.append(
            {
                "entity": row["entity"],
                "value": row["value"],
                "status": "pending",
                "note": "",
            }
        )
    return rows


def _call_extract_endpoint(
    api_url: str,
    file_name: str,
    file_bytes: bytes,
    mime_type: str,
    document_type: str,
) -> Dict[str, Any]:
    files = {"file": (file_name, file_bytes, mime_type or "application/octet-stream")}
    data = {}
    if document_type and document_type != "other":
        data["document_type"] = document_type

    response = requests.post(
        f"{api_url.rstrip('/')}/extract",
        files=files,
        data=data,
        timeout=90,
    )
    response.raise_for_status()
    return response.json()


def _append_history(result: Dict[str, Any], document_type: str, file_name: str) -> None:
    entities = result.get("entities", {})
    total_entities = sum(len(values) for values in entities.values()) if isinstance(entities, dict) else 0
    st.session_state.history.insert(
        0,
        {
            "document": file_name,
            "doc_type": document_type,
            "document_id": result.get("document_id", "n/a"),
            "entities": total_entities,
            "confidence": result.get("confidence", 0.0),
            "processing_ms": result.get("processing_time_ms", 0),
        },
    )
    st.session_state.history = st.session_state.history[:8]

    run_id = f"run_{len(st.session_state.runs) + 1:03d}"
    entities = result.get("entities", {}) if isinstance(result, dict) else {}
    st.session_state.runs.insert(
        0,
        {
            "run_id": run_id,
            "document": file_name,
            "doc_type": document_type,
            "result": result,
            "review_rows": _build_review_rows(entities if isinstance(entities, dict) else {}),
        },
    )
    st.session_state.runs = st.session_state.runs[:12]


def _render_header(active_page: str) -> None:
    doc_ops_class = "pill active" if active_page == "console" else "pill"
    review_class = "pill active" if active_page == "review" else "pill"
    st.markdown(
        f"""
        <div class="shell">
            <div class="topbar">
                <div class="brand"><span class="dot"></span> Localization ML</div>
                <div class="pills">
                    <span class="pill">Management</span>
                    <span class="{doc_ops_class}">Document Ops</span>
                    <span class="{review_class}">Entity Review</span>
                    <span class="pill">Audit Trail</span>
                </div>
            </div>
            <div class="section-title">Document extraction console</div>
            <div class="section-sub">Upload a scan, run extraction, and review entities in a single workspace.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_extraction_console() -> None:
    last_result = st.session_state.last_result or {}
    entities = last_result.get("entities", {}) if isinstance(last_result, dict) else {}
    total_entities = sum(len(values) for values in entities.values()) if isinstance(entities, dict) else 0
    avg_ms = 0
    if st.session_state.history:
        avg_ms = int(sum(item["processing_ms"] for item in st.session_state.history) / len(st.session_state.history))

    col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
    with col_kpi1:
        st.markdown(
            f"<div class='card'><div class='kpi-label'>LAST DOCUMENT</div><div class='kpi-value'>{last_result.get('document_id', '--')}</div></div>",
            unsafe_allow_html=True,
        )
    with col_kpi2:
        st.markdown(
            f"<div class='card'><div class='kpi-label'>TOTAL ENTITIES</div><div class='kpi-value'>{total_entities}</div></div>",
            unsafe_allow_html=True,
        )
    with col_kpi3:
        confidence = float(last_result.get("confidence", 0.0)) if last_result else 0.0
        st.markdown(
            f"<div class='card'><div class='kpi-label'>CONFIDENCE</div><div class='kpi-value'>{confidence:.2f}</div></div>",
            unsafe_allow_html=True,
        )
    with col_kpi4:
        st.markdown(
            f"<div class='card'><div class='kpi-label'>AVG PROCESSING</div><div class='kpi-value'>{avg_ms} ms</div></div>",
            unsafe_allow_html=True,
        )

    left, right = st.columns([0.37, 0.63], gap="large")

    with left:
        st.markdown("### Intake")
        api_url = st.text_input(
            "API base URL",
            value=os.getenv("LOCALIZATION_API_BASE_URL", "http://localhost:8000"),
            help="The Streamlit UI calls POST /extract on this API base URL.",
        )
        document_type = st.selectbox("Document type", DOC_TYPES, index=0)
        uploaded = st.file_uploader(
            "Upload image or PDF",
            type=["png", "jpg", "jpeg", "pdf", "tif", "tiff", "bmp"],
            accept_multiple_files=False,
        )

        submit = st.button("Run extraction", type="primary", use_container_width=True)

        if submit:
            if not uploaded:
                st.warning("Upload a document first.")
            else:
                try:
                    with st.spinner("Extracting entities..."):
                        result = _call_extract_endpoint(
                            api_url=api_url,
                            file_name=uploaded.name,
                            file_bytes=uploaded.getvalue(),
                            mime_type=uploaded.type or "application/octet-stream",
                            document_type=document_type,
                        )
                    st.session_state.last_result = result
                    _append_history(result, document_type, uploaded.name)
                    st.success("Extraction complete.")
                except requests.RequestException as err:
                    st.error(f"API request failed: {err}")
                except json.JSONDecodeError:
                    st.error("API response was not valid JSON.")

        st.markdown(
            "<div class='status-line'><span class='status-dot'></span>Ready for analyst review</div>",
            unsafe_allow_html=True,
        )

        if st.session_state.history:
            st.markdown("### Recent runs")
            st.dataframe(st.session_state.history, use_container_width=True, hide_index=True)

    with right:
        st.markdown("### Extraction output")
        if not st.session_state.last_result:
            st.info("Run an extraction to populate entities, layout, and raw response.")
        else:
            result = st.session_state.last_result
            entities = result.get("entities", {}) if isinstance(result, dict) else {}
            entity_rows = _extract_entities_rows(entities) if isinstance(entities, dict) else []
            entity_counts = [
                {"entity": name, "count": len(values)}
                for name, values in entities.items()
            ] if isinstance(entities, dict) else []

            tab_entities, tab_layout, tab_raw = st.tabs(["Entities", "Layout", "Raw JSON"])
            with tab_entities:
                c1, c2 = st.columns([0.58, 0.42], gap="medium")
                with c1:
                    st.markdown("#### Extracted values")
                    if entity_rows:
                        st.dataframe(entity_rows, use_container_width=True, hide_index=True)
                    else:
                        st.caption("No entities were extracted.")
                with c2:
                    st.markdown("#### Entity counts")
                    if entity_counts:
                        st.dataframe(entity_counts, use_container_width=True, hide_index=True)
                    else:
                        st.caption("No entity categories available.")

            with tab_layout:
                st.markdown("#### Layout artifacts")
                st.json(result.get("layout", {}))

            with tab_raw:
                st.markdown("#### Full API response")
                st.json(result)


def _render_review_page() -> None:
    st.markdown("### Entity review queue")
    st.caption("Manual validation workspace for approve/reject decisions.")

    if not st.session_state.runs:
        st.info("No extraction runs yet. Run an extraction first, then review entities here.")
        return

    options = [
        f"{run['run_id']} | {run['document']} | {run['doc_type']}"
        for run in st.session_state.runs
    ]
    selected_label = st.selectbox("Select extraction run", options, index=0)
    selected_index = options.index(selected_label)
    selected_run = st.session_state.runs[selected_index]
    review_rows = selected_run.get("review_rows", [])

    if not review_rows:
        st.warning("No extracted entities in this run.")
        return

    total = len(review_rows)
    approved = sum(1 for row in review_rows if row.get("status") == "approved")
    rejected = sum(1 for row in review_rows if row.get("status") == "rejected")
    pending = total - approved - rejected

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total", total)
    k2.metric("Approved", approved)
    k3.metric("Rejected", rejected)
    k4.metric("Pending", pending)

    a1, a2 = st.columns([1, 1])
    with a1:
        if st.button("Approve all pending", use_container_width=True):
            for row in review_rows:
                if row["status"] == "pending":
                    row["status"] = "approved"
            st.success("Pending entities were approved.")
            st.rerun()
    with a2:
        if st.button("Reject all pending", use_container_width=True):
            for row in review_rows:
                if row["status"] == "pending":
                    row["status"] = "rejected"
            st.success("Pending entities were rejected.")
            st.rerun()

    st.markdown("#### Review decisions")
    with st.form(f"review_form_{selected_run['run_id']}"):
        for idx, row in enumerate(review_rows):
            c1, c2, c3, c4 = st.columns([0.2, 0.35, 0.2, 0.25])
            with c1:
                st.text_input("Entity", value=row["entity"], key=f"entity_{selected_run['run_id']}_{idx}", disabled=True)
            with c2:
                st.text_input("Value", value=row["value"], key=f"value_{selected_run['run_id']}_{idx}", disabled=True)
            with c3:
                current_status = row.get("status", "pending")
                default_index = REVIEW_STATUS.index(current_status) if current_status in REVIEW_STATUS else 0
                row["status"] = st.selectbox(
                    "Decision",
                    REVIEW_STATUS,
                    index=default_index,
                    key=f"status_{selected_run['run_id']}_{idx}",
                )
            with c4:
                row["note"] = st.text_input(
                    "Note",
                    value=row.get("note", ""),
                    key=f"note_{selected_run['run_id']}_{idx}",
                    placeholder="Optional",
                )

        saved = st.form_submit_button("Save review decisions", use_container_width=True)
        if saved:
            st.success("Review decisions saved.")

    st.markdown("#### Review export")
    review_payload = {
        "run_id": selected_run["run_id"],
        "document": selected_run["document"],
        "doc_type": selected_run["doc_type"],
        "decisions": review_rows,
    }
    st.json(review_payload)
    st.download_button(
        "Download review JSON",
        data=json.dumps(review_payload, indent=2),
        file_name=f"{selected_run['run_id']}_review.json",
        mime="application/json",
    )


def main() -> None:
    _inject_styles()
    _init_state()

    page = st.sidebar.radio(
        "Workspace",
        options=["Document Ops", "Entity Review"],
        index=0,
    )

    if page == "Document Ops":
        _render_header("console")
        _render_extraction_console()
    else:
        _render_header("review")
        _render_review_page()


if __name__ == "__main__":
    main()
