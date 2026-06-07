import json
import os
from typing import Any, Dict, List

import requests
import streamlit as st


st.set_page_config(
    page_title="Localization ML Console",
    page_icon="ID",
    layout="wide",
    initial_sidebar_state="collapsed",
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
                padding-top: 2.4rem;
                padding-bottom: 1.2rem;
                max-width: 1100px;
            }

            .shell {
                background: var(--panel);
                border: 1px solid var(--line);
                border-radius: 12px;
                padding: 0.6rem 0.9rem;
                box-shadow: 0 6px 18px rgba(0, 0, 0, 0.045);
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

            /* Reference-style top nav: dark bar with small rounded chips */
            .topbar {
                background: #0f1720;
                color: #e6eef6;
                padding: 0.6rem 0.9rem;
                border-radius: 14px;
                align-items: center;
                gap: 0.75rem;
            }

            .brand { color: #f8fafc; font-weight: 700; }

            .pills .pill {
                background: rgba(255,255,255,0.06);
                color: #e6eef6;
                border: none;
                padding: 0.25rem 0.6rem;
                font-size: 0.78rem;
                border-radius: 999px;
            }

            .pills .pill.active {
                background: #e6eef6;
                color: #0f1720;
                font-weight: 600;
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
                border-radius: 12px;
                padding: 0.6rem 0.8rem;
                background: #ffffff;
                margin-bottom: 0.6rem;
            }

            /* Table / list visual to match reference */
            .stDataFrame table {
                border-collapse: separate !important;
                border-spacing: 0 10px !important;
            }

            .stDataFrame td, .stDataFrame th {
                background: transparent !important;
                padding: 0.6rem 0.8rem !important;
            }

            .stDataFrame tbody tr {
                background: #fff !important;
                border: 1px solid var(--line) !important;
                border-radius: 10px !important;
                box-shadow: 0 6px 14px rgba(15,23,32,0.04) !important;
            }

            /* Search / filter style on right */
            .searchbar {
                display: flex; gap: 0.5rem; align-items: center; justify-content: flex-end;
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
                font-size: 1.35rem;
                font-weight: 700;
                margin-bottom: 0.1rem;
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
            
            /* Inputs and controls -- make them match the card palette */
            .stTextInput>div>div>input,
            .stTextArea>div>div>textarea,
            .stSelectbox>div>div,
            .stFileUploader>div {
                background: #ffffff !important;
                border-radius: 8px !important;
                border: 1px solid var(--line) !important;
                color: var(--ink) !important;
                padding: 0.5rem 0.6rem !important;
            }

            /* Muted primary button */
            .stButton>button {
                background: #ff6b6b !important;
                color: #fff !important;
                border: none !important;
                border-radius: 10px !important;
                padding: 0.6rem 1rem !important;
                box-shadow: none !important;
            }

            .extraction-panel {
                background: rgba(255,255,255,0.85);
                border: 1px solid var(--line);
                border-radius: 10px;
                padding: 0.8rem;
            }

            /* Responsive: stack columns earlier */
            @media (max-width: 1000px) {
                .block-container { padding-left: 1rem; padding-right: 1rem; }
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
    # Active pill highlights based on active_page
    doc_ops_class = "pill active" if active_page == "console" else "pill"
    review_class = "pill active" if active_page == "review" else "pill"
    st.markdown(
        f"""
        <div class="shell">
            <div class="topbar">
                <div class="brand"><span class="dot"></span> Localization ML</div>
                <div class="pills">
                    <span class="pill">Management</span>
                    <a class="{doc_ops_class}" href="?page=document_ops">Document Ops</a>
                    <a class="{review_class}" href="?page=entity_review">Entity Review</a>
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
        st.markdown("<div style='color:#0a0a0a;font-weight:600;margin-bottom:0.25rem'>API base URL</div>", unsafe_allow_html=True)
        api_url = st.text_input(
            "",
            value=os.getenv("LOCALIZATION_API_BASE_URL", "http://localhost:8000"),
            help="The Streamlit UI calls POST /extract on this API base URL.",
            key="api_url",
        )

        st.markdown("<div style='color:#0a0a0a;font-weight:600;margin-bottom:0.25rem'>Document type</div>", unsafe_allow_html=True)
        document_type = st.selectbox("", DOC_TYPES, index=0, key="document_type_select")

        st.markdown("<div style='color:#0a0a0a;font-weight:600;margin-bottom:0.25rem'>Upload image or PDF</div>", unsafe_allow_html=True)
        uploaded = st.file_uploader(
            "",
            type=["png", "jpg", "jpeg", "pdf", "tif", "tiff", "bmp"],
            accept_multiple_files=False,
            key="file_uploader",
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
        st.markdown("<div class='extraction-panel'>", unsafe_allow_html=True)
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
        st.markdown("</div>", unsafe_allow_html=True)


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
    # Use session state for active page (no sidebar or URL query reliance)
    if "active_page" not in st.session_state:
        st.session_state.active_page = "Document Ops"

    header_mode = "console" if st.session_state.active_page == "Document Ops" else "review"
    _render_header(header_mode)

    # Render clickable pills beneath header as Streamlit buttons
    # Layout columns approximate the visual position of the pills in the header
    spacer, pill_a, pill_b, _ = st.columns([0.55, 0.12, 0.12, 0.21])
    with pill_a:
        if st.button("Document Ops", key="pill_doc_ops", use_container_width=True):
            st.session_state.active_page = "Document Ops"
            st.experimental_rerun()
    with pill_b:
        if st.button("Entity Review", key="pill_entity_review", use_container_width=True):
            st.session_state.active_page = "Entity Review"
            st.experimental_rerun()

    # Render the chosen page
    if st.session_state.active_page == "Document Ops":
        _render_extraction_console()
    else:
        _render_review_page()


if __name__ == "__main__":
    main()
