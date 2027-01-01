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

<!-- One card per top-level section or page. -->
:::{grid-item-card} {{CARD_EMOJI}} {{CARD_TITLE}}
:link: {{CARD_PAGE}}
:link-type: doc

{{CARD_SENTENCE}}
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

```{{SHELL}}
# {{SAFE_COMMAND_COMMENT}}
{{SAFE_COMMAND}}
# {{REAL_COMMAND_COMMENT}}
{{REAL_COMMAND}}
```

<!-- Module sections go in a captioned hidden toctree (":caption: Modules"), in navigation order. Furo keeps a caption over what follows, so give every later toctree its own caption. -->
:::{toctree}
:hidden:

{{TOP_LEVEL_PAGES}}
:::
