"""
src/nlp/pipeline_web_html.py - Module 5 Script
(NO EDITS REQUIRED IN THIS FILE)

Purpose

  Orchestrate a standard EVTL pipeline for web document data.
  Illustrate how to fetch an HTML page, validate its structure,
  transform it into usable structured data, and load it into a sink.
  Illustrate how to parse HTML using BeautifulSoup to extract
  metadata from a web document.


Analytical Questions

- How can we fetch an HTML page from the web and save it to a file?
- How can we validate the structure and content of an HTML document?
- How can we transform HTML into clean, structured data?
- How can we load the transformed data into a sink (like a CSV file)?

Notes

- This file should not require modification.
- This is the main pipeline script that orchestrates the entire EVTL process.
- It assumes a standard ETL pipeline enhanced with a VALIDATE stage,
  making it an EVTL pipeline.
- The stages are modularized into separate files for clarity and
  maintainability.
- Each stage has its own source and sink, which are clearly indicated
  in the stage files.
- The configuration values (like the page URL and file paths) are stored
  in a separate config file.

Run from root project folder with:

  uv run python -m nlp.pipeline_web_html
"""

# ============================================================
# Section 1. Setup and Imports
# ============================================================

import logging

from datafun_toolkit.logger import get_logger, log_header, log_path
import matplotlib.pyplot as plt  # ✅ ADD FOR VISUALIZATION
import pandas as pd

from nlp.config_foster import (
    DATA_PATH,
    HTTP_REQUEST_HEADERS,
    PAGE_URL,
    PAGE_URL_1,
    PAGE_URL_2,
    PROCESSED_CSV_PATH,
    PROCESSED_PATH,
    RAW_HTML_PATH,
    RAW_PATH,
    ROOT_PATH,
)
from nlp.stage01_extract import run_extract
from nlp.stage02_validate_foster import run_validate
from nlp.stage03_transform_foster import run_transform
from nlp.stage04_load import run_load

# ============================================================
# Section 2. Configure Logging
# ============================================================

LOG: logging.Logger = get_logger("CI", level="DEBUG")


# ============================================================
# Reusable pipeline function
# ============================================================


def run_pipeline(url):
    """Runs full EVTL pipeline for a single URL."""

    html_content = run_extract(
        source_url=url,
        http_request_headers=HTTP_REQUEST_HEADERS,
        raw_html_path=RAW_HTML_PATH,
        LOG=LOG,
    )

    validated_soup = run_validate(
        html_content=html_content,
        LOG=LOG,
    )

    df = run_transform(
        soup=validated_soup,
        LOG=LOG,
    )

    return df


# ============================================================
# Section 3. Main Pipeline
# ============================================================


def main() -> None:
    log_header(LOG, "Module 5: EVTL PIPELINE - WEB DOCUMENTS (HTML)")
    LOG.info("START PIPELINE")

    RAW_PATH.mkdir(parents=True, exist_ok=True)
    PROCESSED_PATH.mkdir(parents=True, exist_ok=True)

    log_path(LOG, "ROOT_PATH", ROOT_PATH)
    log_path(LOG, "DATA_PATH", DATA_PATH)
    log_path(LOG, "RAW_PATH", RAW_PATH)
    log_path(LOG, "PROCESSED_PATH", PROCESSED_PATH)

    # ========================================================
    # ORIGINAL SINGLE PIPELINE RUN
    # ========================================================

    html_content = run_extract(
        source_url=PAGE_URL,
        http_request_headers=HTTP_REQUEST_HEADERS,
        raw_html_path=RAW_HTML_PATH,
        LOG=LOG,
    )

    validated_soup = run_validate(
        html_content=html_content,
        LOG=LOG,
    )

    df = run_transform(
        soup=validated_soup,
        LOG=LOG,
    )

    run_load(
        df=df,
        processed_csv_path=PROCESSED_CSV_PATH,
        LOG=LOG,
    )

    # ========================================================
    # NEW: COMPARISON PIPELINE
    # ========================================================

    df1 = run_pipeline(PAGE_URL_1)
    df2 = run_pipeline(PAGE_URL_2)

    comparison_df = pd.concat([df1, df2], ignore_index=True)

    LOG.info("Comparison dataset created:")
    LOG.info(comparison_df)

    # ========================================================
    # VISUALIZATION (THIS IS YOUR UPGRADE)
    # ========================================================

    plt.figure()

    plt.bar(comparison_df["title"], comparison_df["abstract_word_count"])

    plt.title("Abstract Word Count Comparison")
    plt.xticks(rotation=45, ha="right")
    plt.ylabel("Word Count")

    plt.tight_layout()
    plt.show()

    LOG.info("========================")
    LOG.info("Pipeline executed successfully!")
    LOG.info("========================")


# ============================================================
# Run Main
# ============================================================

if __name__ == "__main__":
    main()
