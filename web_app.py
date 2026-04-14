import os
import sys
import tempfile
import zipfile
from io import BytesIO

import streamlit as st

from main import devops_crew


APP_ROOT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(APP_ROOT, "task_outputs")


def validate_api_keys() -> tuple[bool, list[str]]:
    issues: list[str] = []

    openrouter_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    exa_key = os.getenv("EXA_API_KEY", "").strip()

    if not openrouter_key:
        issues.append("Missing `OPENROUTER_API_KEY` in `.env`.")
    elif not openrouter_key.startswith("sk-or-v1-"):
        issues.append("`OPENROUTER_API_KEY` format looks invalid (expected prefix `sk-or-v1-`).")

    if not exa_key:
        issues.append("Missing `EXA_API_KEY` in `.env`.")

    return (len(issues) == 0, issues)


def ensure_dirs() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def create_temp_log_file(log_text: str) -> str:
    temp_file = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        suffix=".log",
        prefix="runtime_log_",
        dir=APP_ROOT,
        delete=False,
    )
    with temp_file:
        temp_file.write(log_text)
    return temp_file.name


def read_output_file(filename: str) -> str:
    file_path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(file_path):
        return f"`{filename}` not generated yet."
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read().strip() or f"`{filename}` is empty."


def load_output_content(filename: str) -> str:
    file_path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def run_analysis(log_path: str) -> None:
    with st.spinner("Running analysis. This can take a few minutes..."):
        devops_crew.kickoff(inputs={"log_file_path": log_path})


def build_reports_zip() -> bytes:
    report_files = [
        "log_analysis.md",
        "investigation_report.md",
        "solution_plan.md",
    ]
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for report_name in report_files:
            report_path = os.path.join(OUTPUT_DIR, report_name)
            if os.path.exists(report_path):
                zip_file.write(report_path, arcname=report_name)
    buffer.seek(0)
    return buffer.getvalue()


def main() -> None:
    os.environ["PYTHONUTF8"] = "1"
    os.environ["PYTHONIOENCODING"] = "utf-8"
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    st.set_page_config(page_title="ErroLogDemo Web", layout="wide")
    st.title("ErroLogDemo - Log Analyzer")
    st.write("Paste error logs or upload a log file, then run analysis.")

    ensure_dirs()
    keys_ok, key_issues = validate_api_keys()

    if not keys_ok:
        st.warning("API key check failed. Update `.env` before running analysis.")
        for issue in key_issues:
            st.write(f"- {issue}")

    pasted_logs = st.text_area(
        "Paste Error Logs",
        height=220,
        placeholder="Paste application/server error logs here...",
    )
    uploaded_file = st.file_uploader("Or Upload Log File", type=["log", "txt"])

    analyze_clicked = st.button("Analyze and Suggest Fix", type="primary")

    if analyze_clicked:
        if not keys_ok:
            st.error("Cannot start analysis until API keys are fixed.")
            return

        final_log_text = ""
        if uploaded_file is not None:
            final_log_text = uploaded_file.getvalue().decode("utf-8", errors="replace")
        elif pasted_logs.strip():
            final_log_text = pasted_logs.strip()

        if not final_log_text:
            st.error("Please paste logs or upload a file first.")
            return

        temp_log_path = create_temp_log_file(final_log_text)
        relative_log_path = os.path.relpath(temp_log_path, APP_ROOT).replace("\\", "/")

        try:
            run_analysis(relative_log_path)
            st.success("Analysis complete.")
        except Exception as exc:
            st.error(f"Analysis failed: {exc}")
            return
        finally:
            if os.path.exists(temp_log_path):
                os.remove(temp_log_path)

        st.subheader("Log Analysis")
        st.markdown(read_output_file("log_analysis.md"))
        st.download_button(
            "Download Log Analysis",
            data=load_output_content("log_analysis.md"),
            file_name="log_analysis.md",
            mime="text/markdown",
        )

        st.subheader("Investigation Report")
        st.markdown(read_output_file("investigation_report.md"))
        st.download_button(
            "Download Investigation Report",
            data=load_output_content("investigation_report.md"),
            file_name="investigation_report.md",
            mime="text/markdown",
        )

        st.subheader("Suggested Fix / Solution Plan")
        st.markdown(read_output_file("solution_plan.md"))
        st.download_button(
            "Download Solution Plan",
            data=load_output_content("solution_plan.md"),
            file_name="solution_plan.md",
            mime="text/markdown",
        )

        st.download_button(
            "Download All Reports (ZIP)",
            data=build_reports_zip(),
            file_name="analysis_reports.zip",
            mime="application/zip",
        )


if __name__ == "__main__":
    main()
