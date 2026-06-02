# Main Streamlit Application — Entry point for the entire system
# HR/Pharmacist uploads invoice here and triggers the pipeline
# Shows real-time agent progress, extraction results, validation
# results, vendor suggestions, order summary and voice status
# All agent outputs displayed in clean organized sections

import streamlit as st
import os
import sys
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrators.langgraph_orchestrator import run_pipeline
from utils.logger import get_logger

logger = get_logger(__name__)

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────

st.set_page_config(
    page_title="Medical Invoice Agent",
    page_icon="💊",
    layout="wide"
)

# ─────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────

st.title("💊 Medical Invoice Intelligence Agent")
st.markdown("**AI-Powered Multi-Agent System** | LangGraph + LangChain + Ollama + MCP")
st.divider()

# ─────────────────────────────────────────
# SIDEBAR — PIPELINE INFO
# ─────────────────────────────────────────

with st.sidebar:
    st.header("🤖 Agent Pipeline")
    st.markdown("""
    **1. Supervisor Agent** — Orchestrates flow  
    **2. Extraction Agent** — Reads invoice via MCP  
    **3. Validation Agent** — Checks warehouse DB  
    **4. Web Research Agent** — Finds vendors (Tavily)  
    **5. Order Agent** — Places order via MCP  
    **6. Voice Agent** — Speaks order summary  
    """)
    st.divider()
    st.markdown("**Execution Patterns**")
    st.markdown("""
    - 🔵 Hierarchical: Supervisor controls all
    - 🟢 Sequential: Extract → Validate → Order → Voice  
    - 🟡 Parallel: Validation + Web Research  
    """)
    st.divider()
    st.markdown("**MCP Tools**")
    st.markdown("""
    - 📁 MCP Tool 1: Read invoice from filesystem  
    - 📁 MCP Tool 2: Write order to filesystem  
    """)

# ─────────────────────────────────────────
# FILE UPLOAD SECTION
# ─────────────────────────────────────────

st.subheader("📤 Upload Medical Invoice")
col1, col2 = st.columns([2, 1])

with col1:
    uploaded_file = st.file_uploader(
        "Upload invoice (PDF, PNG, JPG)",
        type=["pdf", "png", "jpg", "jpeg"]
    )

with col2:
    st.markdown("**Or select sample invoice:**")
    sample_invoices = ["None"] + [
        f for f in os.listdir("data/invoices")
        if f.endswith(".pdf")
    ] if os.path.exists("data/invoices") else ["None"]

    selected_sample = st.selectbox("Sample invoices", sample_invoices)

# ─────────────────────────────────────────
# HANDLE FILE — UPLOAD OR SAMPLE
# ─────────────────────────────────────────

invoice_filename = None

if uploaded_file:
    # Save uploaded file to invoices folder
    save_path = os.path.join("data/invoices", uploaded_file.name)
    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    invoice_filename = uploaded_file.name
    st.success(f"Invoice uploaded: {uploaded_file.name}")

elif selected_sample and selected_sample != "None":
    invoice_filename = selected_sample
    st.info(f"Using sample invoice: {selected_sample}")

# ─────────────────────────────────────────
# RUN PIPELINE BUTTON
# ─────────────────────────────────────────

st.divider()


if invoice_filename:
    if st.button("🚀 Run Agent Pipeline", type="primary", use_container_width=True):

        from orchestrators.langgraph_orchestrator import stream_pipeline

        # Agent status columns
        st.subheader("⚙️ Agent Pipeline Progress")
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            ext_box = st.empty()
            ext_box.info("📄 Extraction\nWaiting...")
        with col2:
            val_box = st.empty()
            val_box.info("✅ Validation\nWaiting...")
        with col3:
            web_box = st.empty()
            web_box.info("🌐 Web Research\nWaiting...")
        with col4:
            ord_box = st.empty()
            ord_box.info("📦 Order\nWaiting...")
        with col5:
            voc_box = st.empty()
            voc_box.info("🔊 Voice\nWaiting...")

        progress_bar = st.progress(0)

        # Use st.status for live updates inside pipeline
        with st.status("Running pipeline...", expanded=True) as status_container:

            final_state = {}

            try:
                st.write("📄 Extraction Agent running...")
                ext_box.warning("📄 Extraction\nRunning...")
                progress_bar.progress(10)

                for chunk in stream_pipeline(invoice_filename):
                    for node_name, state_update in chunk.items():
                        final_state.update(state_update)

                        if final_state.get("extraction_status") == "success":
                            ext_box.success("📄 Extraction\nDone ✓")
                            progress_bar.progress(25)
                            st.write("✅ Validation Agent running...")
                            val_box.warning("✅ Validation\nRunning...")

                            # Show extracted medicines live
                            st.markdown("**💊 Extracted Medicines:**")
                            st.table(final_state.get("extracted_medicines", []))

                        if final_state.get("validation_status") == "success":
                            val_box.success("✅ Validation\nDone ✓")
                            progress_bar.progress(50)

                            in_stock = final_state.get("in_stock_medicines", [])
                            out_of_stock = final_state.get("out_of_stock_medicines", [])

                            st.markdown(f"**✅ In Stock: {len(in_stock)} | ❌ Out of Stock: {len(out_of_stock)}**")

                            if final_state.get("requires_web_search"):
                                web_box.warning("🌐 Web Research\nRunning...")
                                st.write("🌐 Web Research Agent running...")
                            else:
                                web_box.info("🌐 Web Research\nSkipped")
                                ord_box.warning("📦 Order\nRunning...")
                                st.write("📦 Order Agent running...")

                        if final_state.get("web_research_status") == "success":
                            web_box.success("🌐 Web Research\nDone ✓")
                            progress_bar.progress(65)
                            ord_box.warning("📦 Order\nRunning...")
                            st.write("📦 Order Agent running...")

                            # Show vendors live
                            for result in final_state.get("vendor_results", []):
                                st.markdown(f"**🔍 Vendor found for: {result['medicine_name']}**")

                        if final_state.get("order_status") == "success":
                            ord_box.success("📦 Order\nDone ✓")
                            progress_bar.progress(80)
                            voc_box.warning("🔊 Voice\nSpeaking...")
                            st.write("🔊 Voice Agent speaking...")

                            # Show order summary BEFORE voice speaks
                            order = final_state.get("order_record", {})
                            st.markdown(f"**📦 Order ID: {order.get('order_id')}**")
                            st.markdown(f"Warehouse Orders: {order.get('total_in_stock')} | Vendor Orders: {order.get('total_out_of_stock')}")

                        if final_state.get("voice_status") == "success":
                            voc_box.success("🔊 Voice\nDone ✓")
                            progress_bar.progress(100)
                            st.write("✅ All agents completed!")

                            # Show voice summary
                            st.markdown("**🔊 Voice Summary:**")
                            st.info(final_state.get("voice_summary", ""))

                status_container.update(label="✅ Pipeline completed!", state="complete")

            except Exception as e:
                status_container.update(label="❌ Pipeline failed!", state="error")
                st.error(f"Error: {str(e)}")

        # ── FINAL RESULTS TABS ──
        if final_state.get("pipeline_status") == "completed":
            st.divider()
            st.subheader("📊 Full Results")

            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "💊 Medicines",
                "✅ Validation",
                "🌐 Vendors",
                "📦 Order",
                "🔍 Observability"
            ])

            with tab1:
                st.table(final_state.get("extracted_medicines", []))

            with tab2:
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("### In Stock")
                    for med in final_state.get("in_stock_medicines", []):
                        st.success(f"**{med['medicine_name']}** | Qty: {med['quantity']} | Rs {med['price']}")
                with c2:
                    st.markdown("### Out of Stock")
                    for med in final_state.get("out_of_stock_medicines", []):
                        st.error(f"**{med['medicine_name']}** | {med['status']}")

            with tab3:
                vendor_results = final_state.get("vendor_results", [])
                if vendor_results:
                    for result in vendor_results:
                        with st.expander(f"🔍 {result['medicine_name']}"):
                            for vendor in result.get("vendors", []):
                                st.markdown(f"**{vendor['vendor_name']}**")
                                st.markdown(f"🔗 {vendor['vendor_url']}")
                                st.markdown(f"📝 {vendor['description']}")
                else:
                    st.info("All medicines in stock — no vendor search needed")

            with tab4:
                order = final_state.get("order_record", {})
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.metric("Order ID", order.get("order_id", ""))
                with c2:
                    st.metric("Warehouse Orders", order.get("total_in_stock", 0))
                with c3:
                    st.metric("Vendor Orders", order.get("total_out_of_stock", 0))
                st.markdown("### 🔊 Voice Summary")
                st.info(final_state.get("voice_summary", ""))
                st.markdown("### 📁 Order File")
                st.code(final_state.get("order_file", ""))

            with tab5:
                st.markdown("### A2A Communication Log")
                for msg in final_state.get("a2a_message_history", []):
                    st.markdown(
                        f"**{msg['from_agent']}** → **{msg['to_agent']}** "
                        f"| {msg['timestamp']} | Status: {msg['status']}"
                    )
                st.markdown("### Pipeline State")
                st.json({
                    "pipeline_status": final_state.get("pipeline_status"),
                    "extraction_status": final_state.get("extraction_status"),
                    "validation_status": final_state.get("validation_status"),
                    "web_research_status": final_state.get("web_research_status"),
                    "order_status": final_state.get("order_status"),
                    "voice_status": final_state.get("voice_status"),
                })

else:
    st.info("👆 Please upload an invoice or select a sample invoice to begin")