---
title: "{{PROJECT_NAME}}"
description: "{{DESCRIPTION}}"
---

<!-- Without a logo, delete the image block below. -->
:::{image} assets/logo.png
:alt: {{PROJECT_NAME}} logo
:width: 240px
:align: center
:::

{{INTRODUCTION}}

::::{grid} 1 2 3 3
:gutter: 3

:::{grid-item-card} 🚀 Getting Started
:link: getting-started
:link-type: doc

{{GETTING_STARTED_SUMMARY}}
:::

:::{grid-item-card} 🩺 Troubleshooting
:link: troubleshooting
:link-type: doc

{{TROUBLESHOOTING_SUMMARY}}
:::

:::{grid-item-card} 🧰 Contributing
:link: contributing
:link-type: doc

{{CONTRIBUTING_SUMMARY}}
:::

::::

## What {{PROJECT_NAME}} does

::::{grid} 1 2 3 3
:gutter: 3

:::{grid-item-card} {{FEATURE_TITLE}}
{{FEATURE_SENTENCE}}
:::

::::

## {{FIRST_HABIT_HEADING}}

{{FIRST_HABIT_SENTENCE}}

```powershell
# {{SAFE_COMMAND_COMMENT}}
{{SAFE_COMMAND}}
# {{REAL_COMMAND_COMMENT}}
{{REAL_COMMAND}}
```

:::{toctree}
:hidden:

getting-started
troubleshooting
contributing
:::
