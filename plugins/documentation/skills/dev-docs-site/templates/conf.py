project = "{{PROJECT_NAME}}"
author = "{{AUTHOR}}"
copyright = "{{AUTHOR}}"
language = "{{LANG}}"

extensions = [
    "myst_parser",
    "sphinx_copybutton",
    "sphinx_design",
]

source_suffix = {
    ".md": "markdown",
}

exclude_patterns = ["_build", "_i18n"]
# Public Pages site: the first language is `language` above and is served at the root.
# Single-language site: delete these two lines and the "announcement" option.
templates_path = ["_templates"]
html_context = {"languages": [("{{LANG}}", "{{LANG_NAME}}"), ("{{OTHER_LANG}}", "{{OTHER_LANG_NAME}}")]}
myst_title_to_header = True
myst_heading_anchors = 3
myst_enable_extensions = ["colon_fence"]

html_theme = "furo"
html_title = "{{PROJECT_NAME}}"
# Without a logo, delete these two lines.
html_logo = "assets/logo.png"
html_favicon = "assets/logo.png"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_theme_options = {
    "navigation_with_keys": True,
    "sidebar_hide_name": False,
    # Replaced by _templates/page.html with the language switcher.
    "announcement": "language-switcher",
    # Edit links: delete the three source_* lines unless the repository is an
    # https:// GitHub, GitLab or Bitbucket URL.
    "source_repository": "{{REPO_URL}}",
    "source_branch": "{{DEFAULT_BRANCH}}",
    "source_directory": "{{SOURCE_DIR}}/",
    "light_css_variables": {
        "color-brand-primary": "#a95508",
        "color-brand-content": "#864107",
    },
    "dark_css_variables": {
        "color-brand-primary": "#f2a94f",
        "color-brand-content": "#ffc06e",
    },
}

copybutton_prompt_text = r">>> |\.\.\. |\$ |PS> "
copybutton_prompt_is_regexp = True
