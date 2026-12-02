# Design reference

OpenScholar uses a directory-style layout. The search form and result list share the first view on desktop. The home and catalog routes share the same component. Use a light neutral field with muted green accents, section rules and modest corner radii.

| Token | Value | Use |
| --- | --- | --- |
| Background | `#f7f8f4` | App background |
| Foreground | `#192820` | Primary text |
| Card | `#ffffff` | Cards and controls |
| Primary | `#244b3b` | Brand, buttons and emphasis |
| Muted | `#eaf0e9` | Category icon surfaces and hover |
| Muted foreground | `#4f6257` | Supporting text |
| Border | `#d7e0d7` | Structural dividers |
| Focus | `#347955` | Visible keyboard outlines |
| Radius | `0.625rem` | Panels and buttons |

Use Georgia for large page titles and Segoe UI or the system sans-serif for interface text. Keep content in the shared 72-rem shell with equal outer margins. Base gaps are roughly 8, 12, 16, 24 and 32 pixels. Catalog uses a sidebar and two result columns on desktop, stacked controls on tablets and one result column on narrow screens. Details use a reading column and a fact panel, then stack.

Reuse `AppLayout`, the shadcn-style `Button`, `StatusPanel`, opportunity cards and badge mapping. Keep native controls labeled, the skip link and focus outlines visible, icons decorative when adjacent text conveys meaning, and visual status colors paired with text. Dates are displayed in UTC. Demo entries use a text badge and an explanatory detail notice. Use light hover transitions with reduced-motion support.
