PIPELINE_MODULES = [
    {
        "name": "html_parser",
        "entrypoint": "aivs_engine.src.data_collectors.html_parser.run_html_parser",
        "callable": "run",
    },
    {
        "name": "pdf_parser",
        "entrypoint": "aivs_engine.src.data_collectors.pdf_parser.run_pdf_parser",
        "callable": "run",
    },
    {
        "name": "ai_audit_before",
        "entrypoint": "aivs_engine.src.ai_audit_before.run",
        "callable": "run",
    },
    {
        "name": "profile_builder",
        "entrypoint": "aivs_engine.src.profile_builder.run",
        "callable": "run",
    },
    {
        "name": "structured_data",
        "entrypoint": "aivs_engine.src.structured_data.run",
        "callable": "run",
    },
    {
        "name": "ai_optimization",
        "entrypoint": "aivs_engine.src.ai_optimization.run",
        "callable": "run",
    },
    {
        "name": "reporting",
        "entrypoint": "aivs_engine.src.reporting.run",
        "callable": "run",
    },
    {
        "name": "ai_audit_after",
        "entrypoint": "aivs_engine.src.ai_audit_after.run",
        "callable": "run",
    },
]
